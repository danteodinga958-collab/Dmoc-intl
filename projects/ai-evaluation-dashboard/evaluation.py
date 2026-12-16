"""Core validation and scoring functions for the evaluation dashboard."""
from __future__ import annotations

import math
from typing import Iterable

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


def validate_dataset(frame):
    """Return a list of actionable issues; never mutate the supplied frame."""
    issues = []
    missing = [column for column in REQUIRED_COLUMNS if column not in frame.columns]
    if missing:
        return [f"Missing required column: {column}" for column in missing]

    if frame.empty:
        issues.append("Dataset contains no records.")
        return issues

    ids = frame["id"].astype("string").str.strip()
    blank_ids = ids.isna() | ids.eq("")
    for index in frame.index[blank_ids]:
        issues.append(f"Row {index + 2}: id is empty.")
    duplicated = ids.notna() & ids.ne("") & ids.duplicated(keep="first")
    for index in frame.index[duplicated]:
        issues.append(f"Row {index + 2}: duplicate id '{ids.loc[index]}'.")

    for column in ("prompt", "response"):
        values = frame[column].astype("string")
        empty = values.isna() | values.str.strip().eq("")
        for index in frame.index[empty]:
            issues.append(f"Row {index + 2}: {column} is empty.")

    for column in DIMENSIONS:
        numeric = __import__("pandas").to_numeric(frame[column], errors="coerce")
        invalid = numeric.isna() | (numeric % 1 != 0) | (numeric < 1) | (numeric > 5)
        for index in frame.index[invalid]:
            issues.append(f"Row {index + 2}: {column} must be a whole number from 1 to 5.")
    return issues


def validate_weights(weights: dict[str, float]) -> None:
    if set(weights) != set(DIMENSIONS):
        raise ValueError("Weights must include all four rubric dimensions.")
    if any(isinstance(value, bool) or not isinstance(value, (int, float))
           or not math.isfinite(value) or value < 0 for value in weights.values()):
        raise ValueError("Weights must be finite, non-negative numbers.")
    if sum(weights.values()) <= 0:
        raise ValueError("At least one weight must be greater than zero.")


def add_weighted_scores(frame, weights: dict[str, float]):
    """Return a scored copy; the input DataFrame remains unchanged."""
    import pandas as pd
    validate_weights(weights)
    issues = validate_dataset(frame)
    if issues:
        raise DatasetError("Cannot score dataset:\n" + "\n".join(issues[:20]))
    result = frame.copy(deep=True)
    normalized = {key: value / sum(weights.values()) for key, value in weights.items()}
    result["weighted_score"] = sum(
        pd.to_numeric(result[key]) * normalized[key] for key in DIMENSIONS
    ).round(2)
    return result


def summary_metrics(scored_frame) -> dict:
    if scored_frame.empty or "weighted_score" not in scored_frame:
        raise ValueError("A non-empty scored dataset is required.")
    return {
        "record_count": int(len(scored_frame)),
        "mean_weighted_score": round(float(scored_frame["weighted_score"].mean()), 2),
        "dimension_averages": {
            key: round(float(scored_frame[key].mean()), 2) for key in DIMENSIONS
        },
    }
