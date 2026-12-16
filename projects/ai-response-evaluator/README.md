# AI Response Evaluator

A dependency-free Python command-line tool for aggregating structured AI response evaluations.

## Purpose

AI response review often uses a rubric covering accuracy, relevance, clarity, and instruction following. This tool validates those ratings, applies configurable weights, and generates record-level and aggregate reports.

**Important:** It does not generate judgments or independently establish whether an answer is true. It calculates results from scores supplied in the input.

## Input format

JSON Lines (one JSON object per line):

```json
{"id":"eval-001","prompt":"Explain photosynthesis.","response":"Plants convert light energy into chemical energy.","scores":{"accuracy":5,"relevance":5,"clarity":4,"instruction_following":5},"notes":"Clear and on topic."}
```

All four score dimensions are required and must be integers from 1 through 5. IDs must be unique. Prompt and response must be non-empty strings.

## Run

```bash
python evaluator.py sample_evaluations.jsonl --output report.json
```

Optional weights can be changed in the module's `DEFAULT_WEIGHTS`. Weights must be positive and are normalized during calculation.

## Report

The JSON report contains each record's weighted score, record count, mean score, dimension averages, and rating distribution.

## Test

```bash
python -m unittest discover -s tests -v
```
