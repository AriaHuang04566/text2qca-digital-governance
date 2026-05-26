from __future__ import annotations

import os
from pathlib import Path

import pandas as pd
import streamlit as st

from src.calibration import calibrate_score_table, prepare_existing_outcome
from src.qca import build_truth_table, generate_solution_configurations, list_weak_or_contradictory_configurations
from src.scoring import DEFAULT_MODEL_NAME, add_score_interpretation, score_texts_against_prototypes
from src.utils import df_to_csv_bytes, df_to_excel_bytes, read_table
from src.visualization import add_configuration_ids, plot_configuration_key, plot_consistency_coverage, plot_membership_heatmap

APP_DIR = Path(__file__).parent
DEMO_DATA = APP_DIR / "data" / "demo_text_data.csv"
DEMO_PROTOTYPES = APP_DIR / "data" / "demo_prototypes.csv"

st.set_page_config(
    page_title="Text2QCA",
    page_icon="🔎",
    layout="wide",
)

st.title("Text2QCA: Prototype-Based Text Calibration for QCA")
st.caption(
    "Convert raw governance-related texts into calibrated QCA conditions, truth tables, "
    "and interpretable solution configurations."
)

with st.sidebar:
    st.header("Workflow settings")
    use_demo = st.toggle("Use bundled demo data", value=True)
    method_label = st.selectbox(
        "Text scoring method",
        options=["Multilingual embeddings", "Keyword-assisted fallback", "TF-IDF lexical baseline"],
        index=1,
        help="Keyword-assisted fallback is the stable default for reproducibility. Multilingual embeddings can be selected for richer semantic scoring when the optional model dependencies are available. TF-IDF is a lexical baseline.",
    )
    if method_label == "Multilingual embeddings":
        model_name = st.text_input("Embedding model", value=DEFAULT_MODEL_NAME)
        st.caption("First-time embedding scoring may download a model. If unavailable, the app falls back to the deterministic scoring mode.")
    else:
        model_name = DEFAULT_MODEL_NAME
    st.divider()
    calibration_mode = st.radio("Calibration mode", ["crisp", "fuzzy"], horizontal=True)
    threshold = st.slider("Crisp-set threshold", 0.05, 0.95, 0.50, 0.05)
    st.caption("Crisp rule: score ≥ threshold → 1; otherwise → 0.")
    full_out = st.slider("Fuzzy full-out anchor", 0.00, 0.45, 0.25, 0.05)
    crossover = st.slider("Fuzzy crossover anchor", 0.10, 0.90, 0.50, 0.05)
    full_in = st.slider("Fuzzy full-in anchor", 0.55, 1.00, 0.75, 0.05)
    st.caption("Fuzzy rule: piecewise direct calibration using full-out, crossover, and full-in anchors.")
    st.divider()
    consistency_cutoff = st.slider("Solution consistency cutoff", 0.50, 1.00, 0.75, 0.05)
    min_cases = st.slider("Minimum cases per configuration", 1, 10, 1, 1)
    presence_cutoff = st.slider("Presence cutoff for truth table", 0.10, 0.90, 0.50, 0.05)


def load_demo_or_uploads():
    if use_demo:
        text_df = pd.read_csv(DEMO_DATA)
        prototypes_df = pd.read_csv(DEMO_PROTOTYPES)
        return text_df, prototypes_df
    st.subheader("1. Upload data")
    st.caption("Required raw data columns: a case ID column, a text column, and either an outcome column or an outcome prototype. Required prototype columns: condition_name, prototype, type.")
    data_file = st.file_uploader("Upload raw text dataset (.csv, .xlsx)", type=["csv", "xlsx", "xls"])
    prototype_file = st.file_uploader("Upload prototype file (.csv, .xlsx)", type=["csv", "xlsx", "xls"])
    c1, c2 = st.columns(2)
    with c1:
        st.download_button("Download demo raw text template", DEMO_DATA.read_bytes(), "demo_text_data.csv")
    with c2:
        st.download_button("Download prototype template", DEMO_PROTOTYPES.read_bytes(), "demo_prototypes.csv")
    if data_file is None or prototype_file is None:
        st.info("Upload both a raw text dataset and a prototype file, or switch on demo data in the sidebar.")
        st.stop()
    return read_table(data_file), read_table(prototype_file)


try:
    text_df, prototypes_df = load_demo_or_uploads()
except Exception as exc:
    st.error(f"Could not load input files: {exc}")
    st.stop()

# Normalize prototype type column.
if "type" not in prototypes_df.columns:
    prototypes_df["type"] = "condition"
prototypes_df["type"] = prototypes_df["type"].astype(str).str.lower().str.strip()

required_proto = {"condition_name", "prototype", "type"}
missing_proto = required_proto - set(prototypes_df.columns)
if missing_proto:
    st.error(f"Prototype file must contain columns: {sorted(required_proto)}. Missing: {sorted(missing_proto)}")
    st.stop()

st.subheader("1. Inspect inputs")
col1, col2 = st.columns(2)
with col1:
    st.markdown("**Raw text data**")
    st.dataframe(text_df.head(10), width="stretch")
with col2:
    st.markdown("**Conceptual prototypes**")
    st.dataframe(prototypes_df, width="stretch")

st.subheader("2. Select columns")
columns = text_df.columns.tolist()
default_case = "case_id" if "case_id" in columns else columns[0]
default_text = "text" if "text" in columns else columns[0]
default_outcome = "outcome" if "outcome" in columns else None

case_id_col = st.selectbox("Case ID column", columns, index=columns.index(default_case))
text_col = st.selectbox("Text column", columns, index=columns.index(default_text))

outcome_options = ["Use existing outcome column", "Derive outcome from outcome prototype"]
outcome_mode = st.radio("Outcome source", outcome_options, horizontal=True)
outcome_col = None
if outcome_mode == "Use existing outcome column":
    if default_outcome is None:
        outcome_col = st.selectbox("Outcome column", columns)
    else:
        outcome_col = st.selectbox("Outcome column", columns, index=columns.index(default_outcome))
else:
    if not (prototypes_df["type"] == "outcome").any():
        st.warning("No prototype row with type='outcome' was found. Switch to existing outcome column or add an outcome prototype.")

st.subheader("3. Score texts against prototypes")
method = "embeddings" if method_label == "Multilingual embeddings" else ("keyword" if method_label == "Keyword-assisted fallback" else "tfidf")

if st.button("Run Text2QCA workflow", type="primary"):
    try:
        scoring_result = score_texts_against_prototypes(
            text_df=text_df,
            prototypes_df=prototypes_df,
            text_col=text_col,
            case_id_col=case_id_col,
            method=method,
            model_name=model_name,
        )
    except Exception as exc:
        st.error(f"Scoring failed: {exc}")
        st.stop()

    score_df = scoring_result.score_table
    score_cols = [c for c in score_df.columns if c.endswith("_score")]
    score_df = add_score_interpretation(score_df, score_cols)

    st.success(f"Scoring completed using: {scoring_result.method_used}")
    if scoring_result.note:
        st.caption(scoring_result.note)

    with st.expander("Raw text → prototype score table", expanded=True):
        st.dataframe(score_df, width="stretch")

    try:
        condition_memberships = calibrate_score_table(
            score_df=score_df,
            prototype_df=prototypes_df,
            mode=calibration_mode,
            threshold=threshold,
            full_out=full_out,
            crossover=crossover,
            full_in=full_in,
            include_types=("condition",),
        )
    except Exception as exc:
        st.error(f"Calibration failed: {exc}")
        st.stop()

    condition_cols = condition_memberships.columns.tolist()
    if not condition_cols:
        st.error("No condition prototypes were found. At least one prototype row must have type='condition'.")
        st.stop()

    qca_ready = pd.DataFrame({case_id_col: text_df[case_id_col].values})
    qca_ready = pd.concat([qca_ready, condition_memberships], axis=1)

    if outcome_mode == "Use existing outcome column":
        qca_ready["outcome"] = prepare_existing_outcome(text_df[outcome_col], threshold=presence_cutoff)
    else:
        outcome_memberships = calibrate_score_table(
            score_df=score_df,
            prototype_df=prototypes_df,
            mode=calibration_mode,
            threshold=threshold,
            full_out=full_out,
            crossover=crossover,
            full_in=full_in,
            include_types=("outcome",),
        )
        if outcome_memberships.empty:
            st.error("Outcome could not be derived because no type='outcome' prototype is available.")
            st.stop()
        first_outcome = outcome_memberships.columns[0]
        qca_ready["outcome"] = outcome_memberships[first_outcome]

    st.subheader("4. Calibrated QCA-ready dataset")
    st.dataframe(qca_ready, width="stretch")

    try:
        truth_table = build_truth_table(qca_ready, condition_cols, outcome_col="outcome", presence_cutoff=presence_cutoff)
        solutions = generate_solution_configurations(
            qca_ready,
            condition_cols,
            outcome_col="outcome",
            consistency_cutoff=consistency_cutoff,
            min_cases=min_cases,
            presence_cutoff=presence_cutoff,
            include_absence=True,
        )
        weak_configs = list_weak_or_contradictory_configurations(truth_table)
    except Exception as exc:
        st.error(f"QCA calculation failed: {exc}")
        st.stop()

    st.subheader("5. Truth table")
    st.dataframe(truth_table, width="stretch")

    st.subheader("6. Solution configurations")
    if solutions.empty:
        st.warning("No configuration meets the current consistency and case thresholds. Try lowering the cutoff or reviewing calibration.")
        solutions_display = solutions
    else:
        solutions_display = add_configuration_ids(solutions)
        st.dataframe(solutions_display, width="stretch")
        st.caption("Short IDs such as C1 and C2 are used in the plots below to keep labels readable. The full configuration is preserved in this table.")

    if not weak_configs.empty:
        with st.expander("Weak or contradictory configurations"):
            st.dataframe(weak_configs, width="stretch")

    st.subheader("7. Figures")
    heatmap_cols = condition_cols + (["outcome"] if "outcome" in qca_ready.columns else [])
    fig1 = plot_membership_heatmap(qca_ready, heatmap_cols, case_id_col=case_id_col)
    st.pyplot(fig1, clear_figure=False)
    st.markdown("**Figure 2A. Clean consistency-coverage plot**")
    st.caption("The scatter plot intentionally omits long configuration labels to avoid overlap. Use Figure 2B and the solution table to match C1/C2/... to full configurations.")
    fig2 = plot_consistency_coverage(solutions, label_mode="none")
    st.pyplot(fig2, clear_figure=False)

    st.markdown("**Figure 2B. Full configuration key**")
    fig3 = plot_configuration_key(solutions)
    st.pyplot(fig3, clear_figure=False)

    st.subheader("8. Export results")
    export_sheets = {
        "score_table": score_df,
        "qca_ready_dataset": qca_ready,
        "truth_table": truth_table,
        "solutions": solutions,
    }
    st.download_button("Download all tables as Excel", df_to_excel_bytes(export_sheets), "text2qca_results.xlsx")
    st.download_button("Download score table CSV", df_to_csv_bytes(score_df), "score_table.csv")
    st.download_button("Download QCA-ready dataset CSV", df_to_csv_bytes(qca_ready), "qca_ready_dataset.csv")
    st.download_button("Download truth table CSV", df_to_csv_bytes(truth_table), "truth_table.csv")

else:
    st.info("Review the inputs and settings, then click **Run Text2QCA workflow**.")

with st.expander("Task 2 completion checklist"):
    st.markdown(
        """
        This app is designed to meet the Task 2 workflow: upload or use demo text data; upload conceptual prototypes; score each text against each prototype; calibrate scores into crisp-set or fuzzy-set membership values; generate a QCA-ready dataset; produce a truth table; report consistency and coverage; identify candidate solution configurations; visualize membership patterns and consistency-coverage results; and export the main tables.

        The bundled demo data allow the reviewer to reproduce the sample outputs immediately. Upload mode allows a researcher to test the same workflow with their own dataset and prototype file.
        """
    )

with st.expander("Method notes and limitations"):
    st.markdown(
        """
        **Scoring.** Each text is compared with each conceptual prototype. The stable default is keyword-assisted prototype scoring plus character-level TF-IDF, which is transparent and reproducible for the demo. Multilingual embeddings can be selected for richer semantic scoring when optional model dependencies are available.

        **Calibration.** Crisp-set calibration converts scores to 0/1 with a user-defined threshold. Fuzzy-set calibration uses three anchors: full-out, crossover, and full-in. Threshold and anchor choices are visible and adjustable.

        **QCA interpretation.** Consistency indicates how reliably a configuration is associated with the outcome. Coverage indicates how much of the positive outcome cases the configuration accounts for. The solution table reports observed configurations that meet the selected consistency and minimum-case thresholds.

        **Limitations and mitigation.** Results depend on prototype quality, threshold choices, sample size, and text ambiguity. The app mitigates these issues by showing intermediate score tables, allowing threshold adjustment, reporting weak/contradictory configurations, and using readable figures with short configuration IDs. The outputs should be interpreted as exploratory configurational associations unless supported by stronger research design and substantive case knowledge.
        """
    )
