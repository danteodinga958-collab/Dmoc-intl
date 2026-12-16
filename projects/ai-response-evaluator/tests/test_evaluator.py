import json
import tempfile
import unittest
from pathlib import Path

from evaluator import (
    DIMENSIONS, EvaluationError, evaluate_records, load_jsonl,
    validate_record, weighted_score,
)


def valid_record(record_id="a"):
    return {
        "id": record_id,
        "prompt": "Question?",
        "response": "Answer.",
        "scores": {dimension: 4 for dimension in DIMENSIONS},
    }


class EvaluationTests(unittest.TestCase):
    def test_weighted_score_equal_scores(self):
        self.assertEqual(weighted_score({d: 4 for d in DIMENSIONS}), 4.0)

    def test_weighted_score_rejects_zero_weight(self):
        weights = {d: 1 for d in DIMENSIONS}
        weights["accuracy"] = 0
        with self.assertRaisesRegex(ValueError, "positive"):
            weighted_score({d: 4 for d in DIMENSIONS}, weights)

    def test_rejects_score_out_of_range(self):
        record = valid_record()
        record["scores"]["accuracy"] = 6
        with self.assertRaisesRegex(EvaluationError, "1 to 5"):
            validate_record(record, 1, set())

    def test_rejects_boolean_score(self):
        record = valid_record()
        record["scores"]["accuracy"] = True
        with self.assertRaises(EvaluationError):
            validate_record(record, 1, set())

    def test_rejects_duplicate_id(self):
        seen = set()
        validate_record(valid_record(), 1, seen)
        with self.assertRaisesRegex(EvaluationError, "duplicate id"):
            validate_record(valid_record(), 2, seen)

    def test_report_averages(self):
        records = [validate_record(valid_record("a"), 1, set()),
                   validate_record(valid_record("b"), 2, set())]
        report = evaluate_records(records)
        self.assertEqual(report["record_count"], 2)
        self.assertEqual(report["mean_weighted_score"], 4.0)

    def test_rejects_empty_evaluation_list(self):
        with self.assertRaisesRegex(ValueError, "No evaluation"):
            evaluate_records([])

    def test_jsonl_invalid_json_has_line_number(self):
        with tempfile.TemporaryDirectory() as folder:
            path = Path(folder) / "bad.jsonl"
            path.write_text("{not-json}\n", encoding="utf-8")
            with self.assertRaisesRegex(EvaluationError, "Line 1"):
                load_jsonl(path)


if __name__ == "__main__":
    unittest.main()
