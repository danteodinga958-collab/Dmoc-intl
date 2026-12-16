# AI Response Evaluation Dashboard

A Streamlit application for reviewing AI-generated responses with a transparent, configurable human-scoring rubric.

## Features
- Upload CSV evaluation datasets or load the included sample.
- Score each response across accuracy, relevance, clarity, and instruction following (1–5).
- Configure dimension weights; weighted scores are normalized to a 1–5 scale.
- View score distributions, dimension averages, and response-level results.
- Filter records and download evaluated CSV and JSON reports.
- Validate required columns, empty values, duplicate IDs, and score ranges.

## Important scope
This dashboard calculates and visualizes scores entered by a human reviewer. It does not independently determine factual accuracy or generate model judgments. Keep evaluation data anonymized and do not upload confidential information.

## Setup
Python 3.10+ is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
streamlit run app.py
```

Open the local URL printed by Streamlit. Use Load sample data to explore the dashboard without preparing a file.

## CSV format
Required columns: id, prompt, response, accuracy, relevance, clarity, instruction_following. Scores must be whole numbers from 1 to 5.

See sample_evaluations.csv for an example.

## Tests
From this directory run:

```bash
python -m unittest discover -s tests -v
```

## Project structure
- app.py — Streamlit user interface and reporting.
- evaluation.py — validation, weighted scoring, and report generation logic.
- sample_evaluations.csv — small fictional demonstration dataset.
- tests/ — automated unit tests.
