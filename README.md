# AI & Data Quality Engineering Portfolio

A practical Python portfolio focused on reliable AI evaluation workflows, annotation data quality, and transparent reporting.

## Featured projects

| Project | What it demonstrates |
|---|---|
| [AI Response Evaluation Dashboard](projects/ai-evaluation-dashboard/README.md) | Human-led rubric scoring, validation, weighted analytics, and CSV/JSON reporting with Streamlit. |
| [AI Response Evaluator](projects/ai-response-evaluator/README.md) | Validating structured evaluation records and generating reproducible weighted reports from JSONL. |
| [Dataset Validator](projects/dataset-validator/README.md) | Checking CSV schemas, required values, duplicate IDs, ISO-8601 timestamps, and allowed labels without modifying source data. |

## Engineering practices

- Explicit input validation and actionable error messages.
- Original annotation and evaluation data are not silently changed.
- Unit tests cover valid inputs, invalid values, and edge cases.
- GitHub Actions runs each project's test suite on pushes and pull requests to `main`.
- Each project documents its scope, setup, sample data, and limitations.

## Quick start

Each project is self-contained. Open its README for installation and usage instructions. The first two tools use the Python standard library; the dashboard uses Streamlit and pandas.

## Scope and responsible evaluation

The evaluation tools calculate and report scores supplied by human reviewers. They do not independently establish factual correctness or claim to be autonomous AI judges. Use anonymized, non-confidential sample data when demonstrating the projects.

## Maintainer

**Daniel M. Odinga**  
[GitHub profile](https://github.com/danteodinga958-collab) · [LinkedIn](https://linkedin.com/in/daniel-odinga-6820b9362)
