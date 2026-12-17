# AI Evaluation, Agent Reliability & Data Quality Portfolio

![Python project tests](https://github.com/danteodinga958-collab/Dmoc-intl/actions/workflows/python-tests.yml/badge.svg)

A practical Python portfolio covering three connected areas: AI response evaluation, agent reliability analysis, and dataset quality validation.

## Professional focus

| Area | Demonstrated work |
|---|---|
| **AI Evaluation** | Rubric-based response scoring, quality analysis, and human-review workflows |
| **Agent Reliability** | Trace integrity, tool-call analysis, policy checks, and guardrail outcome reporting |
| **AI Engineering & Data Quality** | Python validation tools, input handling, automated tests, and reproducible reporting |

## Project screenshots

These images are captured from the running application and real sample-data command-line runs by the [project screenshot workflow](.github/workflows/project-screenshots.yml).

### AI Response Evaluation Dashboard

![AI Response Evaluation Dashboard](docs/screenshots/ai-evaluation-dashboard.png)

### Dataset Validator

![Dataset Validator command-line output](docs/screenshots/dataset-validator-cli.png)

### AI Agent Trace Analyzer

![AI Agent Trace Analyzer command-line output](docs/screenshots/ai-agent-trace-analyzer-cli.png)

## Featured projects

### 1. [AI Response Evaluation Dashboard](projects/ai-evaluation-dashboard/README.md)
A Streamlit application for human-led rubric scoring, input validation, weighted analysis, and downloadable evaluation reports.

### 2. [Dataset Validator](projects/dataset-validator/README.md)
A Python utility for validating CSV schemas, required values, non-empty and unique identifiers, timezone-aware ISO-8601 timestamps, and allowed labels. It preserves the original source data.

### 3. [AI Agent Trace Analyzer](projects/ai-agent-trace-analyzer/README.md)
A standard-library Python tool for inspecting JSONL agent traces, checking tool-call/result relationships, identifying tools outside an allowlist, and summarizing guardrail denials and failed tool outcomes.

## Portfolio website

A responsive static portfolio website is prepared in [docs/](docs/README.md). To publish it, enable GitHub Pages using **Settings → Pages → Build and deployment → Source: Deploy from a branch → Branch: main → Folder: /docs → Save**.

The expected website address is [https://danteodinga958-collab.github.io/Dmoc-intl/](https://danteodinga958-collab.github.io/Dmoc-intl/). It is not live until Pages is enabled and GitHub publishes the site.

## CV

[Download Daniel M. Odinga's CV (PDF)](docs/Daniel_M_Odinga_CV.pdf)

## Engineering standards

- Validate inputs and return actionable, row- or line-specific findings.
- Preserve original annotation, evaluation, and trace data.
- Test normal inputs, invalid inputs, and edge cases.
- Run automated tests with GitHub Actions on pushes and pull requests.
- Keep dependencies minimal and document setup, usage, assumptions, and limitations.

## Automated tests and coverage

The GitHub Actions workflow tests all three projects and generates branch-coverage reports. XML and HTML reports are uploaded as downloadable workflow artifacts with 14-day retention.

The latest successful test run is [run #50108085900](https://github.com/danteodinga958-collab/Dmoc-intl/actions/runs/50108085900):

| Project | Coverage |
|---|---:|
| AI Response Evaluation Dashboard | 64% |
| AI Agent Trace Analyzer | 80% |
| Dataset Validator | 77% |

Download the reports: [Dashboard coverage](https://github.com/danteodinga958-collab/Dmoc-intl/actions/runs/50108085900/artifacts/17141672501) · [Agent trace coverage](https://github.com/danteodinga958-collab/Dmoc-intl/actions/runs/50108085900/artifacts/17139194648) · [Dataset validator coverage](https://github.com/danteodinga958-collab/Dmoc-intl/actions/runs/50108085900/artifacts/17139319670).

To generate a local report from any project directory:

```bash
python -m pip install -r requirements-dev.txt
python -m coverage run --branch --source=. -m unittest discover -s tests -v
python -m coverage report --show-missing
python -m coverage html -d htmlcov
```

## License

This repository is released under the [MIT License](LICENSE).

## Scope and responsible use

The evaluation dashboard reports scores entered by human reviewers; it is not an autonomous AI judge. The trace analyzer inspects recorded events and does not execute or replay agent actions. An allowlist does not prove that a tool action was safe. The dataset validator checks data quality without silently changing source records. Sample data is fictional and intended for demonstration.

## Maintainer

**Daniel M. Odinga**  
[GitHub profile](https://github.com/danteodinga958-collab) · [LinkedIn](https://linkedin.com/in/daniel-odinga-6820b9362) · [Download CV (PDF)](docs/Daniel_M_Odinga_CV.pdf)
