"""Validate CSV datasets without changing source data."""
from __future__ import annotations

import argparse
import csv
import json
from datetime import datetime
from pathlib import Path
from typing import Any


class ValidationInputError(ValueError):
    """Raised when input or configuration cannot be processed."""


def load_config(path: Path) -> dict[str, Any]:
    try:
        config = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise ValidationInputError(f"Cannot read config '{path}': {exc}") from exc
    except json.JSONDecodeError as exc:
        raise ValidationInputError(f"Invalid JSON config: {exc.msg}.") from exc

    if not isinstance(config, dict):
        raise ValidationInputError("Configuration must be a JSON object.")
    required = config.get("required_columns", [])
    id_column = config.get("id_column")
    timestamp_column = config.get("timestamp_column")
    allowed_labels = config.get("allowed_labels", {})

    if not isinstance(required, list) or any(not isinstance(x, str) for x in required):
        raise ValidationInputError("'required_columns' must be a list of strings.")
    if id_column is not None and not isinstance(id_column, str):
        raise ValidationInputError("'id_column' must be a string or null.")
    if timestamp_column is not None and not isinstance(timestamp_column, str):
        raise ValidationInputError("'timestamp_column' must be a string or null.")
    if not isinstance(allowed_labels, dict) or any(
        not isinstance(k, str) or not isinstance(v, list)
        or any(not isinstance(label, str) for label in v)
        for k, v in allowed_labels.items()
    ):
        raise ValidationInputError("'allowed_labels' must map column names to string lists.")

    columns = required + [x for x in (id_column, timestamp_column) if x]
    columns += list(allowed_labels)
    if len(columns) != len(set(columns)):
        # Repeated columns are harmless, so normalize rather than reject.
        required = list(dict.fromkeys(required))
    config["required_columns"] = required
    return config


def validate_timestamp(value: str) -> bool:
    """Return whether value is a valid ISO-8601 date or datetime."""
    if not value or not value.strip():
        return False
    try:
        datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        return True
    except ValueError:
        return False


def validate_csv(path: Path, config: dict[str, Any]) -> dict[str, Any]:
    """Validate CSV rows and return a report; never write to the input path."""
    issues: list[dict[str, Any]] = []
    required = config.get("required_columns", [])
    id_column = config.get("id_column")
    timestamp_column = config.get("timestamp_column")
    allowed_labels = config.get("allowed_labels", {})

    try:
        with path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source)
            headers = reader.fieldnames
            if headers is None:
                raise ValidationInputError("CSV is empty or has no header row.")
            if len(headers) != len(set(headers)):
                issues.append({"row": 1, "column": None,
                               "message": "Duplicate column names found in CSV header."})

            expected = set(required)
            expected.update(x for x in (id_column, timestamp_column) if x)
            expected.update(allowed_labels)
            for missing in sorted(expected - set(headers)):
                issues.append({"row": 1, "column": missing,
                               "message": f"Required column '{missing}' is missing."})

            missing_columns = expected - set(headers)
            seen_ids: dict[str, int] = {}
            row_count = 0
            for row_number, row in enumerate(reader, start=2):
                row_count += 1
                if None in row:
                    issues.append({"row": row_number, "column": None,
                                   "message": "Row contains more values than the header."})
                for column in required:
                    if column in headers and not (row.get(column) or "").strip():
                        issues.append({"row": row_number, "column": column,
                                       "message": f"Required value '{column}' is empty."})

                if id_column and id_column in headers:
                    value = (row.get(id_column) or "").strip()
                    if value:
                        if value in seen_ids:
                            issues.append({
                                "row": row_number, "column": id_column,
                                "message": f"Duplicate identifier '{value}' (first seen on row {seen_ids[value]}).",
                            })
                        else:
                            seen_ids[value] = row_number

                if timestamp_column and timestamp_column in headers:
                    value = (row.get(timestamp_column) or "").strip()
                    if not validate_timestamp(value):
                        issues.append({"row": row_number, "column": timestamp_column,
                                       "message": f"Invalid or empty ISO-8601 timestamp '{value}'."})

                for column, permitted in allowed_labels.items():
                    if column in headers:
                        value = (row.get(column) or "").strip()
                        if value not in permitted:
                            issues.append({
                                "row": row_number, "column": column,
                                "message": f"Unexpected label '{value}'. Allowed values: {', '.join(permitted)}.",
                            })
    except OSError as exc:
        raise ValidationInputError(f"Cannot read CSV '{path}': {exc}") from exc
    except csv.Error as exc:
        raise ValidationInputError(f"CSV parsing failed: {exc}") from exc

    return {
        "file": path.name,
        "row_count": row_count,
        "issue_count": len(issues),
        "valid": not issues,
        "issues": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV file to validate")
    parser.add_argument("--config", type=Path, required=True, help="JSON validation config")
    parser.add_argument("--report", type=Path, default=Path("validation-report.json"))
    args = parser.parse_args()

    try:
        if args.input.resolve() == args.report.resolve():
            raise ValidationInputError("Report path must not overwrite the source CSV file.")
        config = load_config(args.config)
        report = validate_csv(args.input, config)
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except (ValidationInputError, OSError) as exc:
        parser.exit(2, f"Error: {exc}\n")

    print(f"Checked {report['row_count']} rows; found {report['issue_count']} issue(s).")
    print(f"Report written to: {args.report}")
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
