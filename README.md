# Text2QCA: Prototype-Based Text Calibration for QCA

**Text2QCA** is an interactive Streamlit research tool for the take-home assessment task: **Text Classification to QCA Analysis Tool**. It converts raw governance-related text into QCA-ready conditions and produces basic QCA outputs including a score table, calibrated membership table, QCA-ready dataset, truth table, consistency/coverage metrics, solution configurations, figures, and downloadable result files.

The app is designed for digital governance research contexts such as citizen messages, public consultation comments, policy feedback, and government response texts.

---

## Key workflow

1. Upload or use bundled demo text data.
2. Upload or use bundled conceptual prototypes.
3. Select the case ID, text column, and outcome source.
4. Score each text against each prototype.
5. Calibrate scores into crisp-set or fuzzy-set membership values.
6. Produce a QCA-ready dataset.
7. Generate a truth table with consistency and coverage.
8. Report candidate solution configurations.
9. Visualize calibrated membership patterns and solution performance.
10. Export the main results.

---

## Quick start

```bash
cd text2qca_project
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

---

## Optional embedding mode

The stable default is **Keyword-assisted fallback**, which is deterministic, transparent, and fast. The app also includes a **Multilingual embeddings** option for richer semantic similarity scoring.

To enable embedding scoring locally, install the optional dependencies:

```bash
python -m pip install -r requirements-embeddings.txt
```

The app will automatically fall back to the deterministic scoring mode if the embedding model cannot be loaded. This makes the demo more reliable in restricted or slow-network environments.

---

## Input files

### Raw text dataset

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

### Prototype file

The prototype file should include:

```csv
condition_name,prototype,type
dissatisfaction,The citizen expresses dissatisfaction, frustration, disappointment, complaint, or negative evaluation about a public service or government response.,condition
policy_demand,The citizen asks for policy clarification, adjustment, implementation, application guidance, eligibility criteria, or contact channels.,condition
coproduction_request,The citizen shows willingness to cooperate with government, participate in community work, provide information, or support implementation.,condition
responsiveness,The government provides a clear, concrete, respectful response with responsibilities, timelines, contact channels, or next steps.,outcome
```

`type` should be either `condition` or `outcome`.

---

## Outputs

The app produces:

- `score_table.csv`: raw text to prototype score table;
- `calibrated_membership_table.csv`: calibrated condition membership values;
- `qca_ready_dataset.csv`: case-level QCA-ready dataset;
- `truth_table.csv`: configurations, case counts, outcome values, consistency, and coverage;
- `solution_configurations.csv`: candidate configurations associated with the positive outcome;
- `membership_heatmap.png`: calibrated membership heatmap;
- `consistency_coverage_plot_clean.png`: readable consistency-coverage plot using short IDs such as C1 and C2;
- `configuration_key.png`: mapping between short configuration IDs and full logical expressions.

The app also provides download buttons for the main tables in CSV and Excel formats.

---

## How to interpret key outputs

### Score table

Each text is compared with each conceptual prototype. Higher scores mean the text is more closely associated with the prototype-defined concept.

### Calibrated membership table

Raw scores are converted into QCA membership values. In crisp-set mode, scores at or above the threshold are coded as 1; lower scores are coded as 0. In fuzzy-set mode, scores are converted into degrees of membership between 0 and 1 using full-out, crossover, and full-in anchors.

### Truth table

The truth table groups cases by condition configurations. It reports the number of cases, positive and negative outcomes, consistency, coverage, and configuration type.

### Solution configurations

Solution configurations are observed condition combinations that meet the selected consistency and minimum-case thresholds. They should be interpreted as exploratory configurational associations rather than direct causal proof.

---

## Reproducibility

The repository includes:

- source code;
- bundled demo data;
- prototype file;
- sample outputs;
- installation instructions;
- a technical note;
- a Task 2 completion checklist.

The reviewer can reproduce the workflow by running the app with the bundled demo data and clicking **Run Text2QCA workflow**.

---

## Limitations

The tool is designed for transparent exploratory analysis. Results depend on prototype quality, scoring method, calibration thresholds, sample size, and text ambiguity. The tool therefore displays intermediate score tables, allows threshold adjustment, reports weak or contradictory configurations, and avoids presenting solution configurations as definitive causal claims.
