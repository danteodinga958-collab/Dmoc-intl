# AI Evaluation & Data Quality Portfolio

A focused Python portfolio demonstrating practical skills in LLM response evaluation, annotation quality assurance, dataset validation, and reproducible reporting.

## Selected projects

### 1. [AI Response Evaluation Dashboard](projects/ai-evaluation-dashboard/README.md)
A Streamlit application for human-led rubric scoring, input validation, weighted analysis, and downloadable evaluation reports.

### 2. [Dataset Validator](projects/dataset-validator/README.md)
A Python validation tool for checking CSV schemas, required values, duplicate identifiers, ISO-8601 timestamps, and allowed labels without modifying source data.

## Engineering standards

- Validate inputs and return actionable error messages.
- Preserve original annotation and evaluation data.
- Test normal cases, invalid inputs, and edge cases.
- Run automated tests with GitHub Actions on pushes and pull requests.
- Document setup, usage, assumptions, and limitations.

## Scope

The evaluation dashboard calculates and reports scores supplied by human reviewers. It is not an autonomous AI judge. The dataset validator checks data quality without silently changing source records. Sample datasets are provided for demonstration; use anonymized, non-confidential data.

## Maintainer

**Daniel M. Odinga**  
[GitHub profile](https://github.com/danteodinga958-collab) · [LinkedIn](https://linkedin.com/in/daniel-odinga-6820b9362)
