"""Text-to-prototype scoring utilities for Text2QCA.

The main workflow uses prototype-based similarity: each raw text is compared
with each conceptual prototype and receives a score between 0 and 1.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable, Optional

import numpy as np
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


DEFAULT_MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"

KEYWORD_BANK = {
    "dissatisfaction": ["不满", "抱怨", "生气", "失望", "投诉", "敷衍", "差", "没有解决", "没有实际行动", "反复", "多次反映"],
    "policy_demand": ["政策", "解释", "说明", "流程", "标准", "申请", "公开", "部门", "条件", "补贴", "材料", "入口", "资格", "依据"],
    "coproduction_request": ["愿意", "配合", "参与", "协助", "志愿", "共同", "帮助", "协商", "问卷", "培训", "联系", "收集意见"],
    "trust": ["感谢", "相信", "认可", "很好", "耐心", "清楚", "及时", "具体", "积极", "承诺"],
    "urgency": ["尽快", "马上", "立即", "安全", "危险", "隐患", "严重", "故障", "坏", "堵塞", "雨季", "必须", "影响"],
    "responsiveness": ["回复", "解释", "承诺", "时间表", "联系人", "编号", "负责", "安排", "清楚", "具体", "三天", "本周", "渠道", "处理"],
}


@dataclass
class ScoringResult:
    score_table: pd.DataFrame
    method_used: str
    note: str


def _clean_texts(values: Iterable[object]) -> list[str]:
    return ["" if pd.isna(v) else str(v).strip() for v in values]


def _normalize_cosine(scores: np.ndarray) -> np.ndarray:
    """Clip cosine similarities into [0, 1]."""
    return np.clip(scores, 0.0, 1.0)


def score_with_tfidf(
    texts: list[str],
    prototypes: list[str],
    condition_names: list[str],
) -> pd.DataFrame:
    """Deterministic scoring using character-level TF-IDF cosine similarity."""
    corpus = texts + prototypes
    vectorizer = TfidfVectorizer(analyzer="char", ngram_range=(1, 4), min_df=1)
    matrix = vectorizer.fit_transform(corpus)
    text_vecs = matrix[: len(texts)]
    proto_vecs = matrix[len(texts) :]
    sims = cosine_similarity(text_vecs, proto_vecs)
    sims = _normalize_cosine(sims)
    return pd.DataFrame(sims, columns=[f"{c}_score" for c in condition_names])


def _keyword_score(text: str, condition_name: str, prototype: str) -> float:
    """Transparent keyword-assisted score for fallback and demo reproducibility."""
    name = condition_name.strip().lower()
    keywords = KEYWORD_BANK.get(name, [])

    # Add a few prototype tokens to keep the fallback connected to user-supplied prototypes.
    # Chinese phrases remain as character overlap via TF-IDF; here we only use explicit known terms.
    if not keywords:
        return 0.0

    matched = [kw for kw in keywords if kw in text]
    if not matched:
        return 0.0
    # Cap denominator at 4 so one or two strong cues can meaningfully influence calibration.
    return min(1.0, len(matched) / min(4, len(keywords)))


def score_with_keyword_assist(
    texts: list[str],
    prototypes: list[str],
    condition_names: list[str],
) -> pd.DataFrame:
    """Hybrid fallback: keyword evidence plus normalized TF-IDF similarity.

    This is not as semantically rich as multilingual embeddings, but it is fully
    reproducible and transparent. It works well for the bundled Chinese demo data
    because the prototypes include explicit governance concepts.
    """
    tfidf_df = score_with_tfidf(texts, prototypes, condition_names)
    tfidf = tfidf_df.to_numpy(dtype=float)
    tfidf_scaled = tfidf / (tfidf.max(axis=0, keepdims=True) + 1e-9)

    keyword = np.zeros_like(tfidf_scaled)
    for i, text in enumerate(texts):
        for j, (name, proto) in enumerate(zip(condition_names, prototypes)):
            keyword[i, j] = _keyword_score(text, name, proto)

    scores = np.maximum(keyword, 0.55 * tfidf_scaled)
    scores = np.clip(scores, 0, 1)
    return pd.DataFrame(scores, columns=[f"{c}_score" for c in condition_names])


def score_with_embeddings(
    texts: list[str],
    prototypes: list[str],
    condition_names: list[str],
    model_name: str = DEFAULT_MODEL_NAME,
) -> pd.DataFrame:
    """Score text-prototype similarity with multilingual sentence embeddings."""
    from sentence_transformers import SentenceTransformer

    model = SentenceTransformer(model_name)
    text_embeddings = model.encode(texts, normalize_embeddings=True, show_progress_bar=False)
    prototype_embeddings = model.encode(prototypes, normalize_embeddings=True, show_progress_bar=False)
    sims = cosine_similarity(text_embeddings, prototype_embeddings)
    sims = _normalize_cosine(sims)
    return pd.DataFrame(sims, columns=[f"{c}_score" for c in condition_names])


def score_texts_against_prototypes(
    text_df: pd.DataFrame,
    prototypes_df: pd.DataFrame,
    text_col: str,
    case_id_col: Optional[str] = None,
    method: str = "embeddings",
    model_name: str = DEFAULT_MODEL_NAME,
) -> ScoringResult:
    """Return a case-level table of text-prototype scores."""
    required = {"condition_name", "prototype"}
    missing = required - set(prototypes_df.columns)
    if missing:
        raise ValueError(f"Prototype file is missing required columns: {sorted(missing)}")
    if text_col not in text_df.columns:
        raise ValueError(f"Text column '{text_col}' not found in uploaded data.")

    texts = _clean_texts(text_df[text_col])
    condition_names = _clean_texts(prototypes_df["condition_name"])
    prototype_texts = _clean_texts(prototypes_df["prototype"])

    if not all(condition_names):
        raise ValueError("All prototype rows must have a non-empty condition_name.")
    if not all(prototype_texts):
        raise ValueError("All prototype rows must have a non-empty prototype description.")

    method = method.lower().strip()
    note = ""
    try:
        if method == "embeddings":
            scores = score_with_embeddings(texts, prototype_texts, condition_names, model_name)
            method_used = f"Multilingual sentence embeddings ({model_name})"
            note = "Scores are cosine similarities between text embeddings and prototype embeddings, clipped to the 0-1 range."
        elif method == "tfidf":
            scores = score_with_tfidf(texts, prototype_texts, condition_names)
            method_used = "Character-level TF-IDF cosine similarity"
            note = "Deterministic lexical baseline. It is useful for reproducibility checks but less semantic."
        elif method == "keyword":
            scores = score_with_keyword_assist(texts, prototype_texts, condition_names)
            method_used = "Keyword-assisted prototype scoring + TF-IDF fallback"
            note = "Transparent deterministic fallback combining keyword evidence and normalized character-level TF-IDF."
        else:
            raise ValueError("method must be 'embeddings', 'tfidf', or 'keyword'.")
    except Exception as exc:
        if method == "embeddings":
            scores = score_with_keyword_assist(texts, prototype_texts, condition_names)
            method_used = "Keyword-assisted prototype scoring + TF-IDF fallback"
            note = (
                "Embedding model could not be loaded, so the app used the transparent deterministic fallback. "
                f"Original error: {exc}"
            )
        else:
            raise

    out = pd.DataFrame()
    if case_id_col and case_id_col in text_df.columns:
        out[case_id_col] = text_df[case_id_col].values
    else:
        out["case_id"] = np.arange(1, len(text_df) + 1)
    out[text_col] = text_df[text_col].values
    out = pd.concat([out, scores], axis=1)
    return ScoringResult(score_table=out, method_used=method_used, note=note)


def add_score_interpretation(
    scores_df: pd.DataFrame,
    score_columns: list[str],
) -> pd.DataFrame:
    """Add simple dominant-condition interpretation columns for inspection."""
    if not score_columns:
        return scores_df
    out = scores_df.copy()
    score_values = out[score_columns].astype(float)
    out["highest_scoring_condition"] = score_values.idxmax(axis=1).str.replace("_score", "", regex=False)
    out["highest_score"] = score_values.max(axis=1).round(3)
    return out
