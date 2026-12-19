"""Measure agreement between two annotators using Cohen's kappa."""
from __future__ import annotations

import argparse
import csv
import json
from collections import Counter, defaultdict
from pathlib import Path
from typing import Any, Iterable


class AnnotationDataError(ValueError):
    """Raised when annotation records cannot support a valid comparison."""


REQUIRED_COLUMNS = ("item_id", "annotator", "label")


def analyze_rows(rows: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """Analyze paired categorical annotations without modifying input records."""
    issues: list[str] = []
    item_labels: dict[str, dict[str, str]] = defaultdict(dict)
    annotators: set[str] = set()
    row_count = 0

    for row_number, row in enumerate(rows, start=2):
        row_count += 1
        if not isinstance(row, dict):
            issues.append(f"Row {row_number}: expected a mapping of columns to values.")
            continue

        values = {}
        for column in REQUIRED_COLUMNS:
            value = row.get(column)
            if value is None or not str(value).strip():
                issues.append(f"Row {row_number}: '{column}' is empty.")
                values[column] = None
            else:
                values[column] = str(value).strip()

        item_id, annotator, label = (
            values["item_id"], values["annotator"], values["label"]
        )
        if item_id is None or annotator is None or label is None:
            continue

        annotators.add(annotator)
        if annotator in item_labels[item_id]:
            issues.append(
                f"Row {row_number}: duplicate annotation for item '{item_id}' "
                f"by annotator '{annotator}'."
            )
            continue
        item_labels[item_id][annotator] = label

    if row_count == 0:
        issues.append("Annotation dataset contains no records.")
    if len(annotators) != 2:
        issues.append(
            f"Exactly two annotators are required; found {len(annotators)}."
        )

    annotator_names = sorted(annotators)
    paired_items: list[tuple[str, str, str]] = []
    for item_id in sorted(item_labels):
        labels_by_annotator = item_labels[item_id]
        missing = [name for name in annotator_names if name not in labels_by_annotator]
        if missing:
            issues.append(
                f"Item '{item_id}' is missing an annotation from: {', '.join(missing)}."
            )
        elif len(annotator_names) == 2:
            paired_items.append(
                (item_id, labels_by_annotator[annotator_names[0]],
                 labels_by_annotator[annotator_names[1]])
            )

    if issues:
        raise AnnotationDataError("\n".join(issues))
    if not paired_items:
        raise AnnotationDataError("No complete item pairs are available for comparison.")

    first_labels = [first for _, first, _ in paired_items]
    second_labels = [second for _, _, second in paired_items]
    item_count = len(paired_items)
    agreements = sum(a == b for a, b in zip(first_labels, second_labels))
    observed = agreements / item_count

    categories = sorted(set(first_labels) | set(second_labels))
    first_counts = Counter(first_labels)
    second_counts = Counter(second_labels)
    expected = sum(
        (first_counts[label] / item_count) * (second_counts[label] / item_count)
        for label in categories
    )

    # Cohen's kappa is undefined when expected agreement is exactly one and
    # observed agreement is not perfect. Return None rather than inventing a value.
    if expected == 1.0:
        kappa = 1.0 if observed == 1.0 else None
    else:
        kappa = (observed - expected) / (1.0 - expected)

    confusion = {
        first: {
            second: sum(a == first and b == second
                        for a, b in zip(first_labels, second_labels))
            for second in categories
        }
        for first in categories
    }
    disagreements = [
        {"item_id": item_id, annotator_names[0]: first, annotator_names[1]: second}
        for item_id, first, second in paired_items if first != second
    ]

    return {
        "valid": True,
        "item_count": item_count,
        "annotators": annotator_names,
        "agreement_count": agreements,
        "disagreement_count": item_count - agreements,
        "percent_agreement": round(observed * 100, 2),
        "expected_agreement": round(expected, 4),
        "cohens_kappa": None if kappa is None else round(kappa, 4),
        "confusion_matrix": confusion,
        "disagreements": disagreements,
        "notes": (
            ["Cohen's kappa is undefined for this degenerate label distribution."]
            if kappa is None else []
        ),
    }


def read_csv(path: Path) -> list[dict[str, str]]:
    """Read annotation CSV and validate its header."""
    try:
        with path.open("r", encoding="utf-8-sig", newline="") as source:
            reader = csv.DictReader(source)
            headers = reader.fieldnames
            if headers is None:
                raise AnnotationDataError("CSV is empty or has no header row.")
            missing = [name for name in REQUIRED_COLUMNS if name not in headers]
            if missing:
                raise AnnotationDataError(
                    "Missing required column(s): " + ", ".join(missing) + "."
                )
            return list(reader)
    except OSError as exc:
        raise AnnotationDataError(f"Cannot read CSV '{path}': {exc}") from exc
    except UnicodeError as exc:
        raise AnnotationDataError(f"CSV '{path}' is not valid UTF-8 text.") from exc
    except csv.Error as exc:
        raise AnnotationDataError(f"CSV parsing failed: {exc}") from exc


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="CSV with item_id, annotator, label")
    parser.add_argument(
        "--report", type=Path, default=Path("agreement-report.json"),
        help="Path for the JSON report",
    )
    args = parser.parse_args()

    try:
        if args.input.resolve() == args.report.resolve():
            raise AnnotationDataError("Report path must not overwrite the source CSV.")
        report = analyze_rows(read_csv(args.input))
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except (AnnotationDataError, OSError) as exc:
        parser.exit(2, f"Error: {exc}\n")

    print(
        f"Compared {report['item_count']} items; "
        f"agreement {report['percent_agreement']:.2f}%; "
        f"Cohen's kappa: {report['cohens_kappa']}."
    )
    print(f"Report written to: {args.report}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
