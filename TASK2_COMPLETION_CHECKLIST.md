# Task 2 Completion Checklist

This document explains how the Text2QCA project addresses the Task 2 requirements: **Text Classification to QCA Analysis Tool**.

## Overall task objective

**Requirement:** Build a research tool that converts raw text into QCA-ready conditions and produces basic QCA results.

**Implemented:** The Streamlit app takes raw governance-related text and conceptual prototypes as inputs, scores texts against prototypes, calibrates the scores into set-membership values, produces a QCA-ready dataset, generates a truth table, reports consistency and coverage, identifies candidate solution configurations, visualizes results, and exports the main tables.

---

## Minimum expected functions

| Task 2 requirement | Implementation in Text2QCA |
|---|---|
| Upload a raw text dataset | Upload mode accepts CSV/XLSX/XLS files; demo mode uses bundled `data/demo_text_data.csv`. |
| Select the text column | The app provides a text-column selector after loading data. |
| Input or upload conceptual prototypes | Upload mode accepts a prototype file; demo mode uses bundled `data/demo_prototypes.csv`. |
| Score each text against each prototype | The scoring module creates a raw text → prototype score table for all condition and outcome prototypes. |
| Generate condition scores | Output columns such as `dissatisfaction_score`, `policy_demand_score`, and `coproduction_request_score` are generated. |
| Convert scores into fuzzy-set or crisp-set membership values | The sidebar supports crisp-set threshold calibration and fuzzy-set calibration with full-out, crossover, and full-in anchors. |
| Produce a QCA-ready dataset | The app produces a case-level table with one row per case, one column per condition, and a clearly identified outcome column. |
| Generate a truth table | The QCA module groups cases by configurations and reports observed truth-table rows. |
| Report consistency and coverage | Truth table and solution configuration outputs include consistency and coverage metrics. |
| Produce at least one configuration result | The app reports candidate solution configurations meeting consistency and minimum-case thresholds. |
| Generate at least one useful table or figure | The app generates membership heatmaps, clean consistency-coverage plots, and a configuration key. |
| Export the main results | The app provides download buttons for CSV and Excel exports. |

---

## Expected outputs

| Expected output | Included file or app output |
|---|---|
| Working tool | `app.py` Streamlit app |
| Demo text dataset | `data/demo_text_data.csv` |
| Prototype file | `data/demo_prototypes.csv` |
| Similarity/classification score table | app output + `outputs/score_table.csv` |
| Calibrated membership table | app output + `outputs/calibrated_membership_table.csv` |
| QCA-ready dataset | app output + `outputs/qca_ready_dataset.csv` |
| Truth table | app output + `outputs/truth_table.csv` |
| Consistency and coverage results | included in truth table and solution configuration outputs |
| At least one solution configuration | app output + `outputs/solution_configurations.csv` |
| At least one sample figure | `outputs/membership_heatmap.png`, `outputs/consistency_coverage_plot_clean.png`, `outputs/configuration_key.png` |
| Short explanation of calibration choices | `technical_note.md` and in-app method notes |

---

## Acceptance standards

| Acceptance standard | How the project addresses it |
|---|---|
| Runs successfully with demo data | Reviewer can use bundled demo mode and click **Run Text2QCA workflow**. |
| Shows how raw text becomes condition scores | The app displays the raw text → prototype score table. |
| Meaningful prototype-based scoring | Scores are tied to researcher-defined prototypes and transparent keyword/TF-IDF evidence; optional embeddings are available. |
| Transparent calibration | Sidebar states crisp threshold and fuzzy anchors; calibrated table is displayed. |
| Defensible calibration logic | Crisp-set threshold and fuzzy anchors are adjustable and documented. |
| Intermediate results inspectable | Score table, calibrated table, QCA-ready dataset, truth table, and solutions are all visible. |
| Correct QCA-ready structure | Each row is a case, each condition has its own column, outcome is clearly labelled. |
| Readable truth table | Truth table includes configurations, case counts, positive/negative outcomes, consistency, coverage, and configuration type. |
| Correct QCA metrics | Consistency is calculated as positive outcomes divided by cases in a configuration; coverage is positive outcomes in a configuration divided by total positive outcomes. |
| Reports at least one solution configuration | Configurations meeting selected cutoffs are reported. |
| Identifies weak or contradictory configurations | A separate expander lists mixed or contradictory configurations when present. |
| Useful figures | Heatmap shows membership patterns; consistency-coverage plot shows reliability and explanatory reach; configuration key resolves long labels. |
| Usable by researcher | Main workflow is completed through the web interface without editing code. |
| Explains limitations | Technical note and in-app notes discuss prototype quality, calibration choices, sample size, text ambiguity, and causal interpretation. |

---

## Higher-level evaluation standards

| Higher-level standard | Implementation |
|---|---|
| Shows research judgment | The app separates scoring, calibration, QCA outputs, and interpretation; limitations are explicit. |
| Explains prototype scoring | Score table and method notes show how prototypes are translated into condition scores. |
| Adjustable calibration thresholds | Sidebar allows threshold and anchor adjustment. |
| Supports crisp-set and fuzzy-set logic | Both modes are implemented. |
| Handles Chinese text | Demo data are Chinese; fallback scoring includes Chinese governance-related cues and character-level TF-IDF. Optional multilingual embeddings can be enabled. |
| Produces report-ready outputs | Tables are exportable; figures use readable labels and configuration keys. |

---

## General submission package

The repository includes:

- `app.py` — Streamlit web interface;
- `src/` — scoring, calibration, QCA, visualization, and utility modules;
- `data/` — demo text dataset and prototype file;
- `outputs/` — sample output tables and figures;
- `README.md` — installation and use instructions;
- `technical_note.md` — 500–1000 word technical note;
- `TASK2_COMPLETION_CHECKLIST.md` — mapping from requirements to implementation;
- `requirements.txt` — core dependencies;
- `requirements-embeddings.txt` — optional embedding dependency.
