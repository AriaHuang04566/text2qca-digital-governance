"""Basic QCA calculations for Text2QCA.

This module intentionally implements transparent, inspectable QCA-style outputs
instead of hiding the logic in a black-box package.
"""
from __future__ import annotations

from itertools import product

import numpy as np
import pandas as pd


def binarize_memberships(df: pd.DataFrame, columns: list[str], cutoff: float = 0.5) -> pd.DataFrame:
    """Return binary presence/absence columns based on a membership cutoff."""
    out = pd.DataFrame(index=df.index)
    for col in columns:
        out[col] = (pd.to_numeric(df[col], errors="coerce") >= cutoff).astype(int)
    return out


def build_truth_table(
    qca_df: pd.DataFrame,
    condition_cols: list[str],
    outcome_col: str = "outcome",
    presence_cutoff: float = 0.5,
) -> pd.DataFrame:
    """Build a crisp truth table from calibrated memberships.

    Fuzzy memberships are thresholded at presence_cutoff for truth-table rows,
    while consistency and coverage are reported in an interpretable row-level way.
    """
    if not condition_cols:
        raise ValueError("At least one condition column is required.")
    missing = [c for c in condition_cols + [outcome_col] if c not in qca_df.columns]
    if missing:
        raise ValueError(f"QCA data is missing columns: {missing}")

    binary = binarize_memberships(qca_df, condition_cols + [outcome_col], presence_cutoff)
    total_positive = int(binary[outcome_col].sum())

    grouped = (
        binary.groupby(condition_cols, dropna=False)[outcome_col]
        .agg(n_cases="count", positive_outcomes="sum")
        .reset_index()
    )
    grouped["negative_outcomes"] = grouped["n_cases"] - grouped["positive_outcomes"]
    grouped["consistency"] = (grouped["positive_outcomes"] / grouped["n_cases"]).round(3)
    grouped["coverage"] = np.where(
        total_positive > 0,
        grouped["positive_outcomes"] / total_positive,
        np.nan,
    )
    grouped["coverage"] = grouped["coverage"].round(3)
    grouped["outcome_value"] = np.where(grouped["consistency"] >= 0.5, 1, 0)
    grouped["configuration_type"] = np.select(
        [grouped["consistency"].eq(1), grouped["consistency"].eq(0)],
        ["fully_consistent_positive", "fully_consistent_negative"],
        default="mixed_or_contradictory",
    )
    return grouped.sort_values(["consistency", "coverage", "n_cases"], ascending=[False, False, False]).reset_index(drop=True)


def configuration_label(row: pd.Series, condition_cols: list[str], include_absence: bool = True) -> str:
    """Convert a binary configuration row into QCA notation."""
    parts = []
    for col in condition_cols:
        value = int(row[col])
        if value == 1:
            parts.append(col)
        elif include_absence:
            parts.append(f"~{col}")
    return " * ".join(parts) if parts else "[no listed condition]"


def generate_solution_configurations(
    qca_df: pd.DataFrame,
    condition_cols: list[str],
    outcome_col: str = "outcome",
    consistency_cutoff: float = 0.75,
    min_cases: int = 1,
    presence_cutoff: float = 0.5,
    include_absence: bool = True,
) -> pd.DataFrame:
    """Identify observed configurations meeting consistency and case thresholds."""
    truth = build_truth_table(qca_df, condition_cols, outcome_col, presence_cutoff)
    candidates = truth[(truth["consistency"] >= consistency_cutoff) & (truth["n_cases"] >= min_cases)].copy()
    if candidates.empty:
        return pd.DataFrame(
            columns=["configuration", "n_cases", "consistency", "coverage", "interpretation"]
        )
    candidates["configuration"] = candidates.apply(
        lambda r: configuration_label(r, condition_cols, include_absence=include_absence), axis=1
    )
    candidates["interpretation"] = candidates["configuration"].apply(
        lambda x: f"{x} → {outcome_col}"
    )
    cols = ["configuration", "n_cases", "positive_outcomes", "consistency", "coverage", "configuration_type", "interpretation"]
    return candidates[cols].reset_index(drop=True)


def list_weak_or_contradictory_configurations(
    truth_table: pd.DataFrame,
    low: float = 0.40,
    high: float = 0.75,
) -> pd.DataFrame:
    """Return configurations whose consistency is neither clearly positive nor negative."""
    return truth_table[(truth_table["consistency"] > low) & (truth_table["consistency"] < high)].copy()
