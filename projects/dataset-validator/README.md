# Dataset Validator

A standard-library-only CSV validation tool designed for annotation and machine-learning datasets.

## Checks performed

- Required columns and non-empty required values
- Duplicate identifiers (all occurrences after the first are reported)
- Timestamp parsing using ISO-8601, including timezone offsets
- Allowed label values configured per column
- CSV read errors and malformed configuration

## Configure

Copy `config.example.json` and adjust the column names and label sets for your dataset.

## Run

```bash
python validator.py sample_dataset.csv --config config.example.json --report validation-report.json
```

Exit codes:
- `0`: no validation issues
- `1`: validation completed with one or more data issues
- `2`: input, configuration, or execution error

## Data integrity

The input CSV is opened read-only. The validator never fixes, deletes, reorders, or rewrites source records. Reports are written to a separate path.

## Test

```bash
python -m unittest discover -s tests -v
```
