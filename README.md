# AI Evaluation, Agent Reliability & Data Quality Portfolio

![Python project tests](https://github.com/danteodinga958-collab/Dmoc-intl/actions/workflows/python-tests.yml/badge.svg)

A focused Python portfolio demonstrating practical work across three connected areas: evaluating AI outputs, inspecting agent execution reliability, and validating the data used to train and assess AI systems.

## Professional focus

| Pillar | What it demonstrates |
|---|---|
| **AI Evaluation** | Rubric-based LLM response scoring, quality analysis, and reviewer-led evaluation workflows |
| **Agent Reliability** | Trace integrity, tool-call analysis, policy checks, and guardrail outcome reporting |
| **AI Engineering & Data Quality** | Python validation tools, input handling, automated tests, and reproducible reporting |

## Selected projects

### 1. [AI Response Evaluation Dashboard](projects/ai-evaluation-dashboard/README.md)
A Streamlit application for human-led rubric scoring, input validation, weighted analysis, and downloadable evaluation reports.

### 2. [Dataset Validator](projects/dataset-validator/README.md)
A Python validation tool for CSV schemas, required values, non-empty and unique identifiers, timezone-aware ISO-8601 timestamps, and allowed labels. It never modifies source data.

### 3. [AI Agent Trace Analyzer](projects/ai-agent-trace-analyzer/README.md)
A standard-library Python tool for inspecting JSONL agent traces, checking tool-call/result relationships, identifying tools outside an allowlist, and summarizing guardrail denials and failed tool outcomes.

## Portfolio website

A responsive static portfolio site is prepared in [`docs/`](docs/README.md). Follow the GitHub Pages publishing steps in that folder to make it public; the site is not live until Pages is enabled in repository settings.

## Engineering standards

- Validate inputs and return actionable, line- or row-specific findings.
- Preserve original annotation, evaluation, and trace data.
- Test normal inputs, invalid inputs, and edge cases.
- Run automated tests with GitHub Actions on pushes and pull requests.
- Keep dependencies minimal and document setup, usage, assumptions, and limitations.

## Test coverage

Each project has a `requirements-dev.txt` file for reproducible coverage reporting. GitHub Actions runs the unit tests with branch coverage and uploads separate HTML/XML reports for each project as downloadable workflow artifacts (14-day retention).

To generate a local report in any project folder:

```bash
python -m pip install -r requirements-dev.txt
python -m coverage run --branch --source=. -m unittest discover -s tests -v
python -m coverage report --show-missing
python -m coverage html -d htmlcov
```

## License

This repository is released under the [MIT License](LICENSE).

## Test coverage

Each project has a `requirements-dev.txt` file for reproducible coverage reporting. GitHub Actions runs the unit tests with branch coverage and uploads separate HTML/XML reports for each project as downloadable workflow artifacts (14-day retention).

To generate a local report in any project folder:

```bash
python -m pip install -r requirements-dev.txt
python -m coverage run --branch --source=. -m unittest discover -s tests -v
python -m coverage report --show-missing
python -m coverage html -d htmlcov
```

## License

This repository is released under the [MIT License](LICENSE).

## Scope and responsible use

The evaluation dashboard reports scores supplied by human reviewers; it is not an autonomous AI judge. The trace analyzer inspects recorded events; it does not execute or replay agent actions, and an allowlist does not prove a tool action was safe. The dataset validator checks data quality without silently changing source records. Sample data is fictional and intended for demonstration.

## Maintainer

**Daniel M. Odinga**  
[GitHub profile](https://github.com/danteodinga958-collab) · [LinkedIn](https://linkedin.com/in/daniel-odinga-6820b9362)
