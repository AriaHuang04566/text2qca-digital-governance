# Text2QCA: Prototype-Based Text Calibration for QCA

**Text2QCA** is an interactive Streamlit research tool that converts raw governance-related texts into QCA-ready conditions and produces transparent configurational analysis outputs.

The tool is designed for digital governance research contexts such as citizen messages, public consultation comments, policy feedback, service complaints, and government response texts. It supports a full workflow from raw text to QCA outputs: prototype-based text scoring, crisp-set or fuzzy-set calibration, QCA-ready dataset generation, truth table construction, consistency and coverage reporting, solution configuration identification, visual interpretation, and exportable result files.

## Live Demo

A public web demo is available here:

[Text2QCA Streamlit App](https://text2qca-digital-governance-by6mnlarsoicrq6rauj9bn.streamlit.app/)

## GitHub Repository

[Text2QCA Digital Governance Repository](https://github.com/AriaHuang04566/text2qca-digital-governance)

## Key Features

- Upload raw text datasets in CSV, XLSX, or XLS format.
- Upload conceptual prototype files defining conditions and outcomes.
- Use bundled demo data for immediate testing.
- Select case ID, text, and outcome columns through the web interface.
- Score each text against researcher-defined conceptual prototypes.
- Generate transparent raw text-to-prototype score tables.
- Calibrate scores into crisp-set or fuzzy-set QCA membership values.
- Produce a QCA-ready dataset with one row per case and one column per condition.
- Generate a truth table with case counts, outcome values, consistency, coverage, and configuration type.
- Report candidate solution configurations associated with the positive outcome.
- Identify weak or contradictory configurations when they appear.
- Visualize calibrated membership patterns and solution performance.
- Export main results as CSV and Excel files.

## Repository Structure

```text
text2qca-digital-governance/
├── app.py
├── README.md
├── technical_note.md
├── TASK2_COMPLETION_CHECKLIST.md
├── requirements.txt
├── requirements-embeddings.txt
├── LICENSE
├── data/
│   ├── demo_text_data.csv
│   └── demo_prototypes.csv
├── outputs/
│   ├── score_table.csv
│   ├── calibrated_membership_table.csv
│   ├── qca_ready_dataset.csv
│   ├── truth_table.csv
│   ├── solution_configurations.csv
│   ├── membership_heatmap.png
│   ├── consistency_coverage_plot_clean.png
│   └── configuration_key.png
└── src/
    ├── scoring.py
    ├── calibration.py
    ├── qca.py
    ├── visualization.py
    └── utils.py
```

## Quick Start

Clone or download this repository, then run:

```bash
cd text2qca-digital-governance
python3.11 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Then open the local URL shown in the terminal, usually:

```text
http://localhost:8501
```

or:

```text
http://127.0.0.1:8501
```

## How to Use the Web Interface

The app has two input modes.

### Demo Mode

Switch on **Use bundled demo data** in the sidebar. The app will load the included demo text dataset and prototype file automatically. This mode allows users to test the full workflow without preparing any files.

Recommended first test:

1. Open the public demo link.
2. Turn on **Use bundled demo data** in the sidebar.
3. Keep the default scoring method: **Keyword-assisted fallback**.
4. Keep the default calibration mode: **crisp**.
5. Click **Run Text2QCA workflow**.
6. Inspect the score table, calibrated membership table, QCA-ready dataset, truth table, solution configurations, and figures.

### Upload Mode

Switch off **Use bundled demo data**. Then upload:

1. a raw text dataset;
2. a conceptual prototype file.

After uploading the files, select the case ID column, text column, and outcome source. Then click **Run Text2QCA workflow** to generate scores, calibrated memberships, QCA outputs, figures, and downloadable results.

## Input Files

### Raw Text Dataset

The raw text dataset should include at least:

```csv
case_id,text,outcome
1,我已经多次反映小区垃圾分类设施不足，希望政府尽快处理。,1
2,这个政策解释不清楚，居民不知道应该如何申请补贴。,0
3,我们愿意配合街道办开展社区宣传活动。,1
```

Required elements:

- a case ID column;
- a text column;
- either an existing outcome column or an outcome prototype in the prototype file.

The outcome column may be binary, such as `0` and `1`, or prepared as calibrated outcome membership values depending on the research design.

### Prototype File

The prototype file defines the conceptual categories used for text-to-condition scoring.

Example:

```csv
condition_name,prototype,type
dissatisfaction,The citizen expresses dissatisfaction, frustration, disappointment, complaint, or negative evaluation about a public service or government response.,condition
policy_demand,The citizen asks for policy clarification, adjustment, implementation, application guidance, eligibility criteria, or contact channels.,condition
coproduction_request,The citizen shows willingness to cooperate with government, participate in community work, provide information, or support implementation.,condition
responsiveness,The government provides a clear, concrete, respectful response with responsibilities, timelines, contact channels, or next steps.,outcome
```

The `type` column should be either:

- `condition`
- `outcome`

Conditions are used to construct QCA configurations. Outcome prototypes may be used when the researcher wants the tool to score an outcome concept from text rather than using an existing outcome column.

## Scoring Methods

### Keyword-Assisted Fallback

The default scoring method is **Keyword-assisted fallback**. It is deterministic, transparent, fast, and suitable for reproducible testing. It combines keyword evidence with character-level TF-IDF similarity.

This mode is recommended for environments where external model downloads are slow, restricted, or unavailable.

### Multilingual Embeddings

The app also includes an optional **Multilingual embeddings** mode for richer semantic similarity scoring. This mode compares raw texts and conceptual prototypes using multilingual sentence embeddings.

To enable embedding scoring locally, install the optional dependencies:

```bash
python -m pip install -r requirements-embeddings.txt
```

If the embedding model cannot be loaded, the app can fall back to the deterministic scoring mode. This improves reliability in restricted or slow-network environments.

## Calibration

The tool supports both crisp-set and fuzzy-set calibration.

### Crisp-Set Calibration

In crisp-set mode, each condition score is converted into `0` or `1` using a user-defined threshold.

Example:

```text
score >= 0.50 -> 1
score < 0.50  -> 0
```

This mode is simple, transparent, and easy to interpret.

### Fuzzy-Set Calibration

In fuzzy-set mode, scores are converted into degrees of membership between `0` and `1` using three anchors:

- full-out anchor;
- crossover anchor;
- full-in anchor.

This preserves more information about the strength of textual evidence, but it requires more careful interpretation.

## Outputs

The app produces the following outputs:

- `score_table.csv`: raw text-to-prototype score table;
- `calibrated_membership_table.csv`: calibrated condition membership values;
- `qca_ready_dataset.csv`: case-level QCA-ready dataset;
- `truth_table.csv`: configurations, case counts, outcome values, consistency, coverage, and configuration type;
- `solution_configurations.csv`: candidate configurations associated with the positive outcome;
- `membership_heatmap.png`: calibrated membership heatmap;
- `consistency_coverage_plot_clean.png`: readable consistency-coverage plot that omits long configuration labels to avoid overlap;
- `configuration_key.png`: mapping between short configuration IDs and full logical expressions.

The app also provides download buttons for the main tables in CSV and Excel formats.

## How to Interpret Key Outputs

### Score Table

The score table shows how each raw text is compared with each conceptual prototype. Higher scores indicate that the text is more closely associated with the prototype-defined concept.

### Calibrated Membership Table

The calibrated membership table converts raw scores into QCA membership values. In crisp-set mode, values are `0` or `1`. In fuzzy-set mode, values range from `0` to `1`.

### QCA-Ready Dataset

The QCA-ready dataset has one row per case, one column per condition, and a clearly identified outcome. This dataset is used to construct the truth table.

### Truth Table

The truth table groups cases by condition configurations. It reports configuration values, number of cases, positive outcomes, negative outcomes, consistency, coverage, and configuration type.

**Consistency** measures how reliably a configuration is associated with the positive outcome.

**Coverage** measures how much of the positive outcome cases are explained by that configuration.

### Solution Configurations

Solution configurations are observed condition combinations that meet the selected consistency and minimum-case thresholds. They should be interpreted as exploratory configurational associations under the current scoring and calibration rules, not as definitive causal proof.

### Figures

The membership heatmap visualizes calibrated condition membership across cases. In crisp-set mode, darker cells indicate absence and lighter cells indicate presence. In fuzzy-set mode, the heatmap shows degrees of membership.

The consistency-coverage plot visualizes the performance of candidate solution configurations. Long configuration labels are intentionally omitted from the scatter plot to avoid overlap. Full logical expressions are preserved in the solution table and configuration key.

## Reproducibility

The repository includes source code, bundled demo data, a prototype file, sample output files, installation instructions, a technical note, and a task completion checklist.

Users can reproduce the workflow by running the app with bundled demo data and clicking **Run Text2QCA workflow**.

## Methodological Notes

Text2QCA is designed as a transparent research workflow tool rather than a black-box classifier. It allows researchers to inspect intermediate outputs, including raw scores, calibrated memberships, QCA-ready conditions, truth table rows, and solution configurations.

The tool supports research judgment by allowing users to adjust calibration thresholds and fuzzy-set anchors. This makes it possible to examine how calibration choices affect QCA outputs.

## Limitations

The tool is designed for transparent exploratory analysis. Results depend on prototype quality, scoring method, calibration thresholds or fuzzy-set anchors, sample size, ambiguity of the source texts, and quality of the outcome definition.

The app addresses these limitations by displaying intermediate score tables, allowing threshold adjustment, supporting both crisp-set and fuzzy-set logic, reporting weak or contradictory configurations, and avoiding claims that solution configurations are definitive causal proof.

## Possible Future Improvements

Future versions could include stronger multilingual embedding support, sensitivity analysis across multiple thresholds, manual validation and correction of condition scores, more advanced QCA minimization options, improved reporting templates for academic papers, support for larger multilingual datasets, and side-by-side comparison of scoring methods.

## License

This project is released under the license included in the repository.
