import unittest

import pandas as pd

from evaluation import (
    DEFAULT_WEIGHTS,
    DIMENSIONS,
    DatasetError,
    add_weighted_scores,
    summary_metrics,
    validate_dataset,
    validate_weights,
)


def sample_frame():
    return pd.DataFrame([{
        "id": "a", "prompt": "Question", "response": "Answer",
        "accuracy": 5, "relevance": 4, "clarity": 3,
        "instruction_following": 5,
    }])


class EvaluationTests(unittest.TestCase):
    def test_valid_dataset(self):
        self.assertEqual(validate_dataset(sample_frame()), [])

    def test_missing_column(self):
        frame = sample_frame().drop(columns=["prompt"])
        self.assertTrue(any("Missing required column" in x for x in validate_dataset(frame)))

    def test_duplicate_id(self):
        frame = pd.concat([sample_frame(), sample_frame()], ignore_index=True)
        self.assertTrue(any("duplicate id" in x for x in validate_dataset(frame)))

    def test_invalid_scores(self):
        frame = sample_frame()
        frame.loc[0, "accuracy"] = 6
        self.assertTrue(any("accuracy" in x for x in validate_dataset(frame)))

    def test_fractional_score_is_rejected(self):
        frame = sample_frame()
        frame["accuracy"] = frame["accuracy"].astype(float)
        frame.loc[0, "accuracy"] = 4.5
        self.assertTrue(any("whole number" in x for x in validate_dataset(frame)))

    def test_missing_score_is_rejected(self):
        frame = sample_frame()
        frame.loc[0, "accuracy"] = float("nan")
        self.assertTrue(any("accuracy" in x for x in validate_dataset(frame)))

    def test_boolean_score_is_rejected(self):
        frame = sample_frame()
        frame["accuracy"] = frame["accuracy"].astype(object)
        frame.loc[0, "accuracy"] = True
        self.assertTrue(any("accuracy" in x for x in validate_dataset(frame)))

    def test_empty_prompt(self):
        frame = sample_frame()
        frame.loc[0, "prompt"] = " "
        self.assertTrue(any("prompt is empty" in x for x in validate_dataset(frame)))

    def test_custom_index_does_not_break_row_reporting(self):
        frame = pd.concat([sample_frame(), sample_frame()], ignore_index=True)
        frame.index = ["first", "second"]
        issues = validate_dataset(frame)
        self.assertIn("Row 3: duplicate id 'a'.", issues)

    def test_weighted_score_and_input_unchanged(self):
        frame = sample_frame()
        original = frame.copy(deep=True)
        scored = add_weighted_scores(frame, DEFAULT_WEIGHTS)
        self.assertAlmostEqual(scored.loc[0, "weighted_score"], 4.45)
        pd.testing.assert_frame_equal(frame, original)
        self.assertNotIn("weighted_score", frame.columns)

    def test_invalid_weights(self):
        weights = dict(DEFAULT_WEIGHTS)
        weights["accuracy"] = -1
        with self.assertRaises(ValueError):
            validate_weights(weights)

    def test_all_zero_weights(self):
        with self.assertRaisesRegex(ValueError, "greater than zero"):
            validate_weights({key: 0 for key in DIMENSIONS})

    def test_boolean_weight_is_rejected(self):
        weights = dict(DEFAULT_WEIGHTS)
        weights["accuracy"] = True
        with self.assertRaises(ValueError):
            validate_weights(weights)

    def test_summary_metrics(self):
        metrics = summary_metrics(add_weighted_scores(sample_frame(), DEFAULT_WEIGHTS))
        self.assertEqual(metrics["record_count"], 1)
        self.assertEqual(metrics["mean_weighted_score"], 4.45)

    def test_empty_dataset(self):
        empty = sample_frame().iloc[0:0]
        self.assertTrue(any("no records" in x for x in validate_dataset(empty)))

    def test_invalid_data_cannot_be_scored(self):
        frame = sample_frame()
        frame.loc[0, "clarity"] = 0
        with self.assertRaises(DatasetError):
            add_weighted_scores(frame, DEFAULT_WEIGHTS)


if __name__ == "__main__":
    unittest.main()
