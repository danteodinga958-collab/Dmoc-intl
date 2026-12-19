# AI Response Evaluation Dashboard

![AI Response Evaluation Dashboard sample output](../../docs/screenshots/ai-evaluation-dashboard.png)

**Short walkthrough:** [Watch the MP4 demonstration](../../docs/demos/ai-evaluation-dashboard.mp4) · [View poster](../../docs/demos/ai-evaluation-dashboard-poster.png)


![AI Response Evaluation Dashboard](../../docs/screenshots/ai-evaluation-dashboard.png)

A Streamlit application for reviewing AI-generated responses with a transparent, configurable human-scoring rubric.

## Features

- Upload CSV evaluation datasets or load the included sample.
- Score each response across accuracy, relevance, clarity, and instruction following (1–5).
- Configure dimension weights; weighted scores are normalized to a 1–5 scale.
- View score distributions, dimension averages, and response-level results.
- Filter records and download evaluated CSV and JSON reports.
- Validate required columns, empty values, duplicate IDs, and score ranges.

## Workflow

```mermaid
flowchart TD
    A[CSV upload or sample data] --> B[Schema and value validation]
    B -->|Valid| C[Reviewer-provided rubric scores]
    B -->|Invalid| D[Actionable validation feedback]
    C --> E[Normalize weights and calculate scores]
    E --> F[Metrics and visual summaries]
    F --> G[CSV and JSON reports]
```

## Important scope

This dashboard calculates and visualizes scores entered by a human reviewer. It does not independently determine factual accuracy or generate model judgments. Keep evaluation data anonymized and do not upload confidential information.

## Run locally

Python 3.10+ is recommended. From the repository root:

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
python -m pip install -r projects/ai-evaluation-dashboard/requirements.txt
streamlit run projects/ai-evaluation-dashboard/app.py
```

The sample CSV is resolved relative to the app file, so the same command works locally and in hosted deployment environments. Use **Load sample data** to explore the dashboard without preparing a file.

## Deploy with Streamlit Community Cloud

Deployment is prepared but must be completed from your Streamlit Community Cloud account:

1. Create a new app and connect the GitHub repository `danteodinga958-collab/Dmoc-intl`.
2. Select branch `main`.
3. Set the app file path to `projects/ai-evaluation-dashboard/app.py`.
4. Deploy. The project dependencies are listed in `projects/ai-evaluation-dashboard/requirements.txt`.

The app does not require credentials or API secrets in its current configuration. Do not add private evaluation data to the public repository.

## CSV format

Required columns: `id`, `prompt`, `response`, `accuracy`, `relevance`, `clarity`, `instruction_following`. Scores must be whole numbers from 1 to 5.

See `sample_evaluations.csv` for an example.

## Tests

From this directory run:

```bash
python -m unittest discover -s tests -v
```

## Project structure

- `app.py` — Streamlit user interface and reporting.
- `evaluation.py` — validation, weighted scoring, and report generation logic.
- `sample_evaluations.csv` — small fictional demonstration dataset.
- `tests/` — automated unit tests.
