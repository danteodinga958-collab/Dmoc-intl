# AI Evaluation, Agent Reliability & Data Quality Portfolio

![Python project tests](https://github.com/danteodinga958-collab/Dmoc-intl/actions/workflows/python-tests.yml/badge.svg)

A practical Python portfolio covering three connected areas: AI response evaluation, agent reliability analysis, and dataset quality validation.

## Professional focus

| Area | Demonstrated work |
|---|---|
| **AI Evaluation** | Rubric-based response scoring, quality analysis, and human-review workflows |
| **Agent Reliability** | Trace integrity, tool-call analysis, policy checks, and guardrail outcome reporting |
| **AI Engineering & Data Quality** | Python validation tools, input handling, automated tests, and reproducible reporting |

## Featured projects

### 1. [AI Response Evaluation Dashboard](projects/ai-evaluation-dashboard/README.md)
A Streamlit application for human-led rubric scoring, input validation, weighted analysis, and downloadable evaluation reports.

### 2. [Dataset Validator](projects/dataset-validator/README.md)
A Python utility for validating CSV schemas, required values, unique identifiers, timezone-aware ISO-8601 timestamps, and allowed labels. It preserves the original source data.

### 3. [AI Agent Trace Analyzer](projects/ai-agent-trace-analyzer/README.md)
A standard-library Python tool for inspecting JSONL agent traces, checking tool-call/result relationships, identifying tools outside an allowlist, and summarizing guardrail denials and failed tool outcomes.

## Portfolio website

The responsive static portfolio website is prepared in [`docs/`](docs/README.md). Its publishing workflow is available in [`.github/workflows/pages.yml`](.github/workflows/pages.yml).

**Publishing status:** GitHub Pages is not enabled yet. After selecting **Settings → Pages → Build and deployment → Source: GitHub Actions**, run the **Deploy portfolio website** workflow. The intended site address is [https://danteodinga958-collab.github.io/Dmoc-intl/](https://danteodinga958-collab.github.io/Dmoc-intl/); it should be treated as unavailable until deployment succeeds.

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

To generate a local report from any project directory:

```bash
python -m pip install -r requirements-dev.txt
python -m coverage run --branch --source=. -m unittest discover -s tests -v
python -m coverage report --show-missing
python -m coverage html -d htmlcov
```

## Test coverage

The latest successful coverage run measured combined line/branch coverage with `coverage.py` and uploaded separate HTML/XML reports for each project:

| Project | Coverage |
|---|---:|
| AI Response Evaluation Dashboard | 64% |
| AI Agent Trace Analyzer | 80% |
| Dataset Validator | 77% |

[Open the latest successful workflow run](https://github.com/danteodinga958-collab/Dmoc-intl/actions/runs/50106837238): [Dashboard report](https://github.com/danteodinga958-collab/Dmoc-intl/actions/runs/50106837238/artifacts/17141422438) · [Agent trace report](https://github.com/danteodinga958-collab/Dmoc-intl/actions/runs/50106837238/artifacts/17140986511) · [Dataset validator report](https://github.com/danteodinga958-collab/Dmoc-intl/actions/runs/50106837238/artifacts/17139274442). Artifacts are retained for 14 days.

## License

This repository is released under the [MIT License](LICENSE).

## Scope and responsible use

The evaluation dashboard reports scores entered by human reviewers; it is not an autonomous AI judge. The trace analyzer inspects recorded events and does not execute or replay agent actions. An allowlist does not prove that a tool action was safe. The dataset validator checks data quality without silently changing source records. Sample data is fictional and intended for demonstration.

## Maintainer

**Daniel M. Odinga**  
[GitHub profile](https://github.com/danteodinga958-collab) · [LinkedIn](https://linkedin.com/in/daniel-odinga-6820b9362) · [Download CV (PDF)](docs/Daniel_M_Odinga_CV.pdf)
