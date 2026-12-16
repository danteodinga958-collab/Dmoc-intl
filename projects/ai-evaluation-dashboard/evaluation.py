"""Core validation and scoring functions for the evaluation dashboard."""
from __future__ import annotations

import math

import pandas as pd

DIMENSIONS = ("accuracy", "relevance", "clarity", "instruction_following")
REQUIRED_COLUMNS = ("id", "prompt", "response", *DIMENSIONS)
DEFAULT_WEIGHTS = {
    "accuracy": 0.35,
    "relevance": 0.25,
    "clarity": 0.15,
    "instruction_following": 0.25,
}


class DatasetError(ValueError):
    """Raised when an uploaded evaluation dataset is invalid."""


def validate_dataset(frame: pd.DataFrame) -> list[str]:
    """Return actionable issues without modifying the supplied DataFrame."""
    issues: list[str] = []
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        return [f"Missing required column: {column}" for column in missing]

    if frame.empty:
        return ["Dataset contains no records."]

    # Use positional row numbers so custom or non-integer DataFrame indexes
    # cannot break validation messages.
    ids = frame["id"].astype("string").str.strip()
    seen: set[str] = set()
    for position, value in enumerate(ids.tolist(), start=2):
        if pd.isna(value) or value == "":
            issues.append(f"Row {position}: id is empty.")
        elif value in seen:
            issues.append(f"Row {position}: duplicate id '{value}'.")
        else:
            seen.add(value)

    for column in ("prompt", "response"):
        values = frame[column].astype("string")
        for position, value in enumerate(values.tolist(), start=2):
            if pd.isna(value) or value.strip() == "":
                issues.append(f"Row {position}: {column} is empty.")

    for column in DIMENSIONS:
        original = frame[column]
        numeric = pd.to_numeric(original, errors="coerce")
        invalid = numeric.isna() | (numeric % 1 != 0) | (numeric < 1) | (numeric > 5)
        # Boolean values coerce to 0/1 in pandas, but are not valid rubric ratings.
        invalid = invalid | original.map(lambda value: isinstance(value, bool))
        for position, is_invalid in enumerate(invalid.tolist(), start=2):
            if is_invalid:
                issues.append(
                    f"Row {position}: {column} must be a whole number from 1 to 5."
                )
    return issues


def validate_weights(weights: dict[str, float]) -> None:
    if not isinstance(weights, dict) or set(weights) != set(DIMENSIONS):
        raise ValueError("Weights must include all four rubric dimensions.")
    if any(
        isinstance(value, bool)
        or not isinstance(value, (int, float))
        or not math.isfinite(value)
        or value < 0
        for value in weights.values()
    ):
        raise ValueError("Weights must be finite, non-negative numbers.")
    if sum(weights.values()) <= 0:
        raise ValueError("At least one weight must be greater than zero.")


def add_weighted_scores(
    frame: pd.DataFrame, weights: dict[str, float]
) -> pd.DataFrame:
    """Return a scored copy; the input DataFrame remains unchanged."""
    validate_weights(weights)
    issues = validate_dataset(frame)
    if issues:
        raise DatasetError("Cannot score dataset:\n" + "\n".join(issues[:20]))

    result = frame.copy(deep=True)
    total_weight = sum(weights.values())
    normalized = {key: value / total_weight for key, value in weights.items()}
    result["weighted_score"] = sum(
        pd.to_numeric(result[key]) * normalized[key] for key in DIMENSIONS
    ).round(2)
    return result


def summary_metrics(scored_frame: pd.DataFrame) -> dict:
    if scored_frame.empty or "weighted_score" not in scored_frame:
        raise ValueError("A non-empty scored dataset is required.")
    return {
        "record_count": int(len(scored_frame)),
        "mean_weighted_score": round(float(scored_frame["weighted_score"].mean()), 2),
        "dimension_averages": {
            key: round(float(scored_frame[key].mean()), 2) for key in DIMENSIONS
        },
    }
