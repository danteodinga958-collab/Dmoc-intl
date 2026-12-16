"""Validate and aggregate structured AI response evaluations.

This module calculates rubric scores supplied by an evaluator. It does not
make autonomous judgments about response quality or factual correctness.
"""
from __future__ import annotations

import argparse
import json
import math
from pathlib import Path
from typing import Any

DIMENSIONS = ("accuracy", "relevance", "clarity", "instruction_following")
DEFAULT_WEIGHTS = {
    "accuracy": 0.35,
    "relevance": 0.25,
    "clarity": 0.15,
    "instruction_following": 0.25,
}


class EvaluationError(ValueError):
    """Raised when an evaluation record is invalid."""


def validate_record(record: Any, line_number: int, seen_ids: set[str]) -> dict[str, Any]:
    """Validate one input record and return a normalized copy."""
    if not isinstance(record, dict):
        raise EvaluationError(f"Line {line_number}: expected a JSON object.")

    record_id = record.get("id")
    if not isinstance(record_id, str) or not record_id.strip():
        raise EvaluationError(f"Line {line_number}: 'id' must be a non-empty string.")
    record_id = record_id.strip()
    if record_id in seen_ids:
        raise EvaluationError(f"Line {line_number}: duplicate id '{record_id}'.")
    seen_ids.add(record_id)

    for field in ("prompt", "response"):
        if not isinstance(record.get(field), str) or not record[field].strip():
            raise EvaluationError(
                f"Line {line_number}: '{field}' must be a non-empty string."
            )

    scores = record.get("scores")
    if not isinstance(scores, dict):
        raise EvaluationError(f"Line {line_number}: 'scores' must be an object.")

    normalized_scores: dict[str, int] = {}
    for dimension in DIMENSIONS:
        score = scores.get(dimension)
        if isinstance(score, bool) or not isinstance(score, int) or not 1 <= score <= 5:
            raise EvaluationError(
                f"Line {line_number}: score '{dimension}' must be an integer from 1 to 5."
            )
        normalized_scores[dimension] = score

    return {
        "id": record_id,
        "prompt": record["prompt"].strip(),
        "response": record["response"].strip(),
        "scores": normalized_scores,
        "notes": record.get("notes", ""),
    }


def weighted_score(scores: dict[str, int], weights: dict[str, float] | None = None) -> float:
    """Return a weighted score on a 1-5 scale."""
    active = weights or DEFAULT_WEIGHTS
    if set(active) != set(DIMENSIONS):
        raise ValueError(f"Weights must contain exactly: {', '.join(DIMENSIONS)}.")
    if any(not isinstance(v, (int, float)) or isinstance(v, bool)
           or not math.isfinite(v) or v <= 0 for v in active.values()):
        raise ValueError("All weights must be finite positive numbers.")
    total = sum(active.values())
    return round(sum(scores[key] * active[key] for key in DIMENSIONS) / total, 2)


def evaluate_records(records: list[dict[str, Any]]) -> dict[str, Any]:
    """Create record scores and aggregate statistics from validated records."""
    if not records:
        raise ValueError("No evaluation records were provided.")

    evaluated = []
    for record in records:
        evaluated.append({
            **record,
            "weighted_score": weighted_score(record["scores"]),
        })

    averages = {
        dimension: round(
            sum(item["scores"][dimension] for item in records) / len(records), 2
        )
        for dimension in DIMENSIONS
    }
    overall = round(
        sum(item["weighted_score"] for item in evaluated) / len(evaluated), 2
    )
    return {
        "record_count": len(evaluated),
        "mean_weighted_score": overall,
        "dimension_averages": averages,
        "records": evaluated,
    }


def load_jsonl(path: Path) -> list[dict[str, Any]]:
    """Load and validate JSONL records; the source file is never modified."""
    records = []
    seen_ids: set[str] = set()
    try:
        with path.open("r", encoding="utf-8") as source:
            for line_number, raw_line in enumerate(source, start=1):
                if not raw_line.strip():
                    continue
                try:
                    parsed = json.loads(raw_line)
                except json.JSONDecodeError as exc:
                    raise EvaluationError(
                        f"Line {line_number}: invalid JSON ({exc.msg})."
                    ) from exc
                records.append(validate_record(parsed, line_number, seen_ids))
    except OSError as exc:
        raise EvaluationError(f"Cannot read input file '{path}': {exc}") from exc

    if not records:
        raise EvaluationError("Input contains no evaluation records.")
    return records


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="Input JSONL file")
    parser.add_argument("--output", type=Path, default=Path("evaluation-report.json"))
    args = parser.parse_args()

    try:
        if args.input.resolve() == args.output.resolve():
            raise EvaluationError("Output report must not overwrite the input JSONL file.")
        report = evaluate_records(load_jsonl(args.input))
        args.output.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except (EvaluationError, ValueError, OSError) as exc:
        parser.exit(2, f"Error: {exc}\n")

    print(f"Evaluated {report['record_count']} records.")
    print(f"Mean weighted score: {report['mean_weighted_score']}/5")
    print(f"Report written to: {args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
