# Technical Note: Text2QCA

## Purpose of the tool

Text2QCA is an interactive research tool that translates raw governance-related texts into QCA-ready conditions and produces basic configurational analysis outputs. It is designed for researchers working with citizen messages, public consultation comments, policy feedback, government replies, or similar text-based materials. The main goal is not simply to classify text, but to support a transparent text-to-QCA workflow: raw text is scored against researcher-defined conceptual prototypes, the scores are calibrated into set-membership values, and the calibrated data are used to generate truth tables, consistency and coverage metrics, and candidate solution configurations.

## Required data

The tool requires two inputs. The first input is a raw text dataset with a case identifier, a text column, and either an existing outcome column or enough information to derive an outcome from an outcome prototype. The bundled demo dataset uses Chinese governance-related messages and an illustrative binary outcome. The second input is a prototype file with three required columns: `condition_name`, `prototype`, and `type`. Prototype rows with `type = condition` define QCA conditions such as dissatisfaction, policy demand, co-production request, trust, and urgency. A row with `type = outcome` may be used when the user wants the outcome to be derived from text as well.

## Text-to-condition scoring

Each text is compared with each conceptual prototype. The stable default mode uses keyword-assisted prototype scoring combined with character-level TF-IDF similarity. This mode is deterministic, fast, transparent, and suitable for reproducing the demo workflow without downloading large language or embedding models. The app also includes an optional multilingual embedding mode, which can be selected when the optional sentence-transformer dependency and model are available. If the embedding model cannot be loaded, the app falls back to the deterministic scoring method and reports this to the user. The resulting score table allows the reviewer to inspect how each raw text has been converted into condition scores.

## Calibration choices

The app supports both crisp-set and fuzzy-set calibration. In crisp-set mode, the user sets a threshold, such as 0.50. Scores at or above the threshold are coded as 1, and scores below the threshold are coded as 0. This produces a simple and readable QCA-ready dataset. In fuzzy-set mode, the user sets three anchors: full-out, crossover, and full-in. Scores are then converted into membership values between 0 and 1. Fuzzy-set calibration preserves more information about the strength of textual evidence, while crisp-set calibration is easier to interpret in a demonstration workflow. All threshold and anchor choices are visible and adjustable in the sidebar.

## QCA outputs

After calibration, the tool produces a QCA-ready dataset in which each row is a case, each condition is a separate column, and the outcome is clearly identified. The truth table groups cases by calibrated condition configurations and reports the number of cases, positive outcomes, negative outcomes, consistency, coverage, outcome value, and configuration type. Consistency measures how reliably a configuration is associated with the positive outcome. Coverage measures how much of the positive outcome cases the configuration accounts for. Candidate solution configurations are selected from observed configurations that meet the user-defined consistency cutoff and minimum-case threshold. Weak or contradictory configurations are also reported when they appear.

## Figures and readability

The tool generates figures that support interpretation rather than decoration. The calibrated membership heatmap visualizes the QCA-ready dataset, showing which cases belong to which condition sets. The consistency-coverage plot displays candidate solution configurations by reliability and explanatory reach. To avoid label overcrowding, the plot uses short IDs such as C1 and C2. A separate configuration key preserves the full logical expressions and links them to their metrics. This design keeps the figure readable while maintaining transparency.

## Assumptions and limitations

The analysis depends on the quality of the conceptual prototypes, the selected scoring method, calibration thresholds, text ambiguity, and sample size. The bundled demo dataset is illustrative and is meant to demonstrate the workflow rather than support substantive causal claims. A configuration with high consistency but low coverage should be interpreted cautiously, especially if it contains only one or two cases. The tool reports exploratory configurational associations, not definitive causal proof. In future work, the tool could be extended with stronger semantic models, human-in-the-loop validation, threshold sensitivity summaries, formal QCA minimization, and larger domain-specific demo datasets.
