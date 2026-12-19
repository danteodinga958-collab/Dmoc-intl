# Inter-Annotator Agreement Analyzer

![Inter-Annotator Agreement Analyzer sample output](../../docs/screenshots/inter-annotator-agreement-cli.png)

**Short walkthrough:** [Watch the MP4 demonstration](../../docs/demos/inter-annotator-agreement-analyzer.mp4) · [View poster](../../docs/demos/inter-annotator-agreement-analyzer-poster.png)

A lightweight Python CLI for comparing two annotators' categorical labels. It reports raw agreement, Cohen's kappa, a confusion matrix, and the items reviewers labeled differently.

## What it checks

- Requires exactly two annotators and complete item pairs.
- Rejects empty item IDs, annotator names, and labels.
- Detects duplicate annotations for the same item and annotator.
- Calculates observed agreement and chance-adjusted agreement (Cohen's kappa).
- Produces a confusion matrix and an item-level disagreement list.
- Leaves the source CSV unchanged and writes results to a separate JSON report.

## Run

From this directory:

```bash
python analyzer.py sample_annotations.csv --report agreement-report.json
```

The sample data is fictional and includes both matching and differing labels.

## Input format

The CSV must contain three columns:

| Column | Meaning |
|---|---|
| `item_id` | Stable identifier for the item being labeled |
| `annotator` | Reviewer identifier |
| `label` | Categorical label assigned by that reviewer |

Each item must have exactly one label from each of the two annotators. The analyzer does not infer missing labels or harmonize categories.

## Interpreting the output

- **Percent agreement** is the proportion of items with matching labels.
- **Cohen's kappa** adjusts observed agreement for the agreement expected from the reviewers' label distributions.
- **Confusion matrix** shows how often each reviewer-label pair occurred.
- **Disagreements** identifies the item IDs that need review.

Kappa is reported as `null` when it is mathematically undefined for a degenerate label distribution. Interpret the statistic alongside the label distribution, sample size, and annotation guidelines; it is not a substitute for adjudication.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Scope

This implementation supports two annotators and categorical labels. It does not support multiple-rater Fleiss' kappa, ordinal weighting, or automatic adjudication.
