import json
import tempfile
import unittest
from pathlib import Path

from validator import ValidationInputError, load_config, validate_csv, validate_timestamp


class DatasetValidatorTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)
        self.config = {
            "required_columns": ["id", "text", "label", "created_at"],
            "id_column": "id",
            "timestamp_column": "created_at",
            "allowed_labels": {"label": ["positive", "negative"]},
        }

    def tearDown(self):
        self.folder.cleanup()

    def write_csv(self, content):
        path = self.root / "data.csv"
        path.write_text(content, encoding="utf-8")
        return path

    def test_valid_timestamp_with_timezone(self):
        self.assertTrue(validate_timestamp("2026-11-10T09:30:00+03:00"))
        self.assertTrue(validate_timestamp("2026-11-10T06:30:00Z"))

    def test_naive_timestamp_is_rejected(self):
        self.assertFalse(validate_timestamp("2026-11-10T09:30:00"))

    def test_invalid_timestamp(self):
        self.assertFalse(validate_timestamp("not-a-date"))
        self.assertFalse(validate_timestamp(""))

    def test_valid_csv(self):
        path = self.write_csv(
            "id,text,label,created_at\n1,Good,positive,2026-11-10T09:30:00Z\n"
        )
        report = validate_csv(path, self.config)
        self.assertTrue(report["valid"])
        self.assertEqual(report["issue_count"], 0)

    def test_duplicate_identifier_reported(self):
        path = self.write_csv(
            "id,text,label,created_at\n1,Good,positive,2026-11-10T09:30:00Z\n"
            "1,Again,negative,2026-11-10T10:30:00Z\n"
        )
        report = validate_csv(path, self.config)
        self.assertTrue(any("Duplicate identifier" in x["message"] for x in report["issues"]))

    def test_empty_identifier_is_rejected_when_not_in_required_columns(self):
        config = dict(self.config)
        config["required_columns"] = ["text", "label", "created_at"]
        path = self.write_csv(
            "id,text,label,created_at\n,Good,positive,2026-11-10T09:30:00Z\n"
        )
        report = validate_csv(path, config)
        self.assertFalse(report["valid"])
        self.assertTrue(any(
            x["column"] == "id" and "Identifier 'id' is empty" in x["message"]
            for x in report["issues"]
        ))

    def test_empty_identifier_is_reported_once_when_required(self):
        path = self.write_csv(
            "id,text,label,created_at\n,Good,positive,2026-11-10T09:30:00Z\n"
        )
        report = validate_csv(path, self.config)
        identifier_issues = [
            x for x in report["issues"]
            if x["column"] == "id" and "empty" in x["message"].lower()
        ]
        self.assertEqual(len(identifier_issues), 1)

    def test_missing_column_reported(self):
        path = self.write_csv("id,text\n1,Hello\n")
        report = validate_csv(path, self.config)
        self.assertTrue(any("missing" in x["message"] for x in report["issues"]))

    def test_empty_required_value_and_bad_label(self):
        path = self.write_csv(
            "id,text,label,created_at\n1,,unknown,bad-time\n"
        )
        report = validate_csv(path, self.config)
        messages = [x["message"] for x in report["issues"]]
        self.assertTrue(any("empty" in x for x in messages))
        self.assertTrue(any("Unexpected label" in x for x in messages))
        self.assertTrue(any("timestamp" in x for x in messages))

    def test_source_file_is_not_modified(self):
        original = (
            "id,text,label,created_at\n"
            "1,Good,positive,2026-11-10T09:30:00Z\n"
        )
        path = self.write_csv(original)
        validate_csv(path, self.config)
        self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_config_validation(self):
        config_path = self.root / "config.json"
        config_path.write_text(json.dumps({"required_columns": "id"}), encoding="utf-8")
        with self.assertRaises(ValidationInputError):
            load_config(config_path)

    def test_blank_identifier_column_name_is_rejected(self):
        config_path = self.root / "config.json"
        config_path.write_text(json.dumps({"id_column": "  "}), encoding="utf-8")
        with self.assertRaises(ValidationInputError):
            load_config(config_path)


if __name__ == "__main__":
    unittest.main()
