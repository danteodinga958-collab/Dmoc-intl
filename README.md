# AI Evaluation & Data Quality Engineering Portfolio

[![Python project tests](https://github.com/danteodinga958-collab/Dmoc-intl/actions/workflows/python-tests.yml/badge.svg)](https://github.com/danteodinga958-collab/Dmoc-intl/actions/workflows/python-tests.yml) [![Deploy portfolio website](https://github.com/danteodinga958-collab/Dmoc-intl/actions/workflows/deploy-pages.yml/badge.svg)](https://danteodinga958-collab.github.io/Dmoc-intl/) [![Project walkthroughs](https://github.com/danteodinga958-collab/Dmoc-intl/actions/workflows/project-demos.yml/badge.svg)](https://github.com/danteodinga958-collab/Dmoc-intl/actions/workflows/project-demos.yml)

A focused set of Python tools for reviewing AI responses, validating annotation data, inspecting agent executions, and measuring consistency between human reviewers. Each project includes sample inputs, reproducible commands, automated tests, and clearly documented limitations.

## Education

**B.Sc. in Electrical and Electronics Engineering**  
Colgate University

## Graphic design & visual communication

Alongside the engineering projects, this portfolio is being expanded to include a creative-work section covering:

- Church and ministry posters, conference flyers, and fundraising announcements.
- Promotional banners and event graphics.
- Social media visuals and digital announcements.
- Photo editing and visual presentation enhancements.

The [portfolio website](https://danteodinga958-collab.github.io/Dmoc-intl/#design) includes a dedicated section for this work. Selected design examples will be added as gallery assets.

## How the projects fit together

![Architecture of the portfolio projects](docs/media/project-architecture.svg)

The tools cover four related quality questions: are model responses reviewed consistently, is the source data structurally sound, can recorded agent behaviour be inspected, and are two annotators applying labels consistently?

## Project walkthroughs

Short, silent walkthrough videos are generated from the running dashboard and the projects' real sample-data workflows. Each explains the purpose, input, checks, and output.

| Project | Demonstration | Source and documentation |
|---|---|---|
| AI Response Evaluation Dashboard | [Watch MP4](docs/demos/ai-evaluation-dashboard.mp4) · [Poster](docs/demos/ai-evaluation-dashboard-poster.png) | [Open project](projects/ai-evaluation-dashboard/README.md) |
| Dataset Validator | [Watch MP4](docs/demos/dataset-validator.mp4) · [Poster](docs/demos/dataset-validator-poster.png) | [Open project](projects/dataset-validator/README.md) |
| AI Agent Trace Analyzer | [Watch MP4](docs/demos/ai-agent-trace-analyzer.mp4) · [Poster](docs/demos/ai-agent-trace-analyzer-poster.png) | [Open project](projects/ai-agent-trace-analyzer/README.md) |
| Inter-Annotator Agreement Analyzer | [Watch MP4](docs/demos/inter-annotator-agreement-analyzer.mp4) · [Poster](docs/demos/inter-annotator-agreement-analyzer-poster.png) | [Open project](projects/inter-annotator-agreement-analyzer/README.md) |

## Project screenshots

### AI Response Evaluation Dashboard
![AI Response Evaluation Dashboard](docs/screenshots/ai-evaluation-dashboard.png)

### Dataset Validator
![Dataset Validator sample output](docs/screenshots/dataset-validator-cli.png)

### AI Agent Trace Analyzer
![AI Agent Trace Analyzer sample output](docs/screenshots/ai-agent-trace-analyzer-cli.png)

### Inter-Annotator Agreement Analyzer
![Inter-Annotator Agreement sample output](docs/screenshots/inter-annotator-agreement-cli.png)

## The projects

### 1. [AI Response Evaluation Dashboard](projects/ai-evaluation-dashboard/README.md)
A Streamlit application for human-led rubric scoring, dataset checks, normalized weighted analysis, and downloadable CSV and JSON reports. Scores are entered by reviewers; the dashboard is not an autonomous AI judge.

### 2. [Dataset Validator](projects/dataset-validator/README.md)
A standard-library Python utility for checking CSV schemas, required values, identifiers, timezone-aware ISO-8601 timestamps, allowed labels, malformed rows, and duplicate headers. It never silently edits the source file.

### 3. [AI Agent Trace Analyzer](projects/ai-agent-trace-analyzer/README.md)
A standard-library Python tool for inspecting JSONL traces, event relationships, tool-call/result integrity, configured tool allowlists, guardrail outcomes, and failed tool results. It analyzes recorded events; it does not execute agent actions.

### 4. [Inter-Annotator Agreement Analyzer](projects/inter-annotator-agreement-analyzer/README.md)
A lightweight Python CLI for paired categorical labels. It calculates percent agreement and Cohen's kappa, produces a confusion matrix, and lists disputed items for human review.

## Run a project

```bash
git clone https://github.com/danteodinga958-collab/Dmoc-intl.git
cd Dmoc-intl
```

Each project has its own README with setup and run instructions. The sample datasets are fictional and can be used without private information.

## Automated testing and coverage

GitHub Actions runs the unit tests for all four projects on pushes and pull requests. Branch-coverage reports are uploaded as downloadable workflow artifacts.

- [Python test workflow](https://github.com/danteodinga958-collab/Dmoc-intl/actions/workflows/python-tests.yml)
- [Project walkthrough build](https://github.com/danteodinga958-collab/Dmoc-intl/actions/workflows/project-demos.yml)
- [Screenshot capture workflow](https://github.com/danteodinga958-collab/Dmoc-intl/actions/workflows/project-screenshots.yml)
- [All workflow runs](https://github.com/danteodinga958-collab/Dmoc-intl/actions)

## Engineering standards

- Validate input structure and values before analysis.
- Preserve original annotation, evaluation, and trace data.
- Return actionable, row- or line-specific findings.
- Test normal cases, malformed input, and edge cases.
- Keep dependencies small and document assumptions and limitations.
- Separate measured results from interpretations requiring human judgment.

## Repository structure

```text
projects/
  ai-evaluation-dashboard/
  dataset-validator/
  ai-agent-trace-analyzer/
  inter-annotator-agreement-analyzer/
docs/
  media/
  screenshots/
  demos/
.github/workflows/
scripts/
```

## License

Released under the [MIT License](LICENSE).
