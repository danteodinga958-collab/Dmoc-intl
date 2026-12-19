# Dataset Validator

![Dataset Validator sample output](../../docs/screenshots/dataset-validator-cli.png)

**Short walkthrough:** [Watch the MP4 demonstration](../../docs/demos/dataset-validator.mp4) · [View poster](../../docs/demos/dataset-validator-poster.png)


![Dataset Validator command-line report](../../docs/screenshots/dataset-validator-cli.png)

A standard-library-only CSV validation tool designed for annotation and machine-learning datasets.

## Checks performed

- Required columns and non-empty required values
- Non-empty identifiers whenever `id_column` is configured, even when it is not repeated in `required_columns`
- Duplicate identifiers (all occurrences after the first are reported)
- Timezone-aware ISO-8601 timestamps, including timezone offsets and UTC (`Z`)
- Allowed label values configured per column
- Duplicate column headers, malformed rows, CSV read errors, and invalid configuration

## Configure

Copy `config.example.json` and adjust the column names and label sets for your dataset. When you set `id_column`, that column must exist and every record must contain a non-empty identifier. If `timestamp_column` is configured, every timestamp must include a timezone.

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

Example output: [sample_validation_report.json](sample_validation_report.json).

## Test

```bash
python -m unittest discover -s tests -v
```
