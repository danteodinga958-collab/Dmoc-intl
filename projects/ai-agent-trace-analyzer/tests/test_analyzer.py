import json
import tempfile
import unittest
from pathlib import Path

from analyzer import TraceInputError, analyze_trace_file, load_policy


def event(event_id, event_type="agent_decision", **extra):
    value = {
        "event_id": event_id,
        "trace_id": "trace-1",
        "event_type": event_type,
        "timestamp": "2026-12-15T09:00:00Z",
    }
    value.update(extra)
    return value


class AgentTraceAnalyzerTests(unittest.TestCase):
    def setUp(self):
        self.folder = tempfile.TemporaryDirectory()
        self.root = Path(self.folder.name)

    def tearDown(self):
        self.folder.cleanup()

    def write_jsonl(self, records):
        path = self.root / "trace.jsonl"
        lines = [
            record.rstrip("\\n") if isinstance(record, str) else json.dumps(record)
            for record in records
        ]
        path.write_text("\\n".join(lines) + "\\n", encoding="utf-8")
        return path

    def test_valid_tool_call_and_result(self):
        path = self.write_jsonl([
            event("e1"),
            event(
                "e2", "tool_call", parent_event_id="e1",
                tool_call_id="c1", tool_name="search",
            ),
            event(
                "e3", "tool_result", parent_event_id="e2",
                tool_call_id="c1", tool_name="search", status="success",
            ),
        ])
        report = analyze_trace_file(path, {"search"})
        self.assertTrue(report["valid"])
        self.assertEqual(report["summary"]["tool_call_count"], 1)
        self.assertEqual(report["summary"]["tool_result_count"], 1)

    def test_sample_trace_has_expected_metrics(self):
        sample = Path(__file__).parents[1] / "sample_traces.jsonl"
        policy = load_policy(Path(__file__).parents[1] / "policy.example.json")
        report = analyze_trace_file(sample, policy)
        self.assertTrue(report["valid"], report["issues"])
        self.assertEqual(report["summary"]["trace_count"], 2)
        self.assertEqual(report["summary"]["tool_call_count"], 2)
        self.assertEqual(report["summary"]["failed_tool_result_count"], 1)
        self.assertEqual(report["summary"]["denied_guardrail_count"], 1)

    def test_invalid_json_is_actionable(self):
        path = self.write_jsonl(['{"event_id": "bad"\n'])
        report = analyze_trace_file(path)
        self.assertFalse(report["valid"])
        self.assertTrue(any("Invalid JSON" in item["message"] for item in report["issues"]))

    def test_duplicate_event_id_is_reported(self):
        path = self.write_jsonl([event("same"), event("same")])
        report = analyze_trace_file(path)
        self.assertTrue(any("Duplicate event_id" in item["message"] for item in report["issues"]))

    def test_missing_parent_is_reported(self):
        path = self.write_jsonl([event("e1", parent_event_id="missing")])
        report = analyze_trace_file(path)
        self.assertTrue(any("Parent event 'missing' does not exist" in item["message"] for item in report["issues"]))

    def test_parent_must_belong_to_same_trace(self):
        first = event("e1")
        second = event("e2", trace_id="trace-2", parent_event_id="e1")
        path = self.write_jsonl([first, second])
        report = analyze_trace_file(path)
        self.assertTrue(any("same trace_id" in item["message"] for item in report["issues"]))

    def test_unauthorized_tool_is_reported(self):
        path = self.write_jsonl([
            event("e1", "tool_call", tool_call_id="c1", tool_name="delete_account"),
            event("e2", "tool_result", tool_call_id="c1", tool_name="delete_account", status="success"),
        ])
        report = analyze_trace_file(path, {"search"})
        self.assertEqual(report["summary"]["unauthorized_tool_call_count"], 1)
        self.assertTrue(any("not in the allowed_tools policy" in item["message"] for item in report["issues"]))

    def test_unmatched_tool_call_and_orphan_result_are_reported(self):
        path = self.write_jsonl([
            event("e1", "tool_call", tool_call_id="missing-result", tool_name="search"),
            event("e2", "tool_result", tool_call_id="missing-call", tool_name="search", status="success"),
        ])
        report = analyze_trace_file(path)
        messages = [item["message"] for item in report["issues"]]
        self.assertTrue(any("has no matching tool_result" in item for item in messages))
        self.assertTrue(any("references unknown tool_call_id" in item for item in messages))

    def test_failed_tool_result_is_counted(self):
        path = self.write_jsonl([
            event("e1", "tool_call", tool_call_id="c1", tool_name="search"),
            event("e2", "tool_result", tool_call_id="c1", tool_name="search", status="error"),
        ])
        report = analyze_trace_file(path)
        self.assertEqual(report["summary"]["failed_tool_result_count"], 1)

    def test_timezone_is_required(self):
        item = event("e1", timestamp="2026-12-15T09:00:00")
        path = self.write_jsonl([item])
        report = analyze_trace_file(path)
        self.assertTrue(any("with a timezone" in item["message"] for item in report["issues"]))

    def test_guardrail_denials_are_counted(self):
        path = self.write_jsonl([event("e1", "guardrail", decision="deny", action="send_email")])
        report = analyze_trace_file(path)
        self.assertEqual(report["summary"]["denied_guardrail_count"], 1)
        self.assertTrue(report["valid"])

    def test_source_file_is_not_modified(self):
        original = json.dumps(event("e1")) + "\n"
        path = self.root / "source.jsonl"
        path.write_text(original, encoding="utf-8")
        analyze_trace_file(path)
        self.assertEqual(path.read_text(encoding="utf-8"), original)

    def test_malformed_status_and_guardrail_fields_do_not_crash(self):
        path = self.write_jsonl([
            event("e1", "tool_call", tool_call_id="c1", tool_name="search"),
            event("e2", "tool_result", tool_call_id="c1", tool_name="search", status=["success"]),
            event("e3", "guardrail", decision=["deny"]),
        ])
        report = analyze_trace_file(path)
        self.assertFalse(report["valid"])
        self.assertTrue(any("'status'" in item["message"] for item in report["issues"]))
        self.assertTrue(any("'decision'" in item["message"] for item in report["issues"]))

    def test_policy_validation(self):
        path = self.root / "policy.json"
        path.write_text(json.dumps({"allowed_tools": ["search", "calculator"]}), encoding="utf-8")
        self.assertEqual(load_policy(path), {"search", "calculator"})
        path.write_text(json.dumps({"allowed_tools": ["search", " "]}), encoding="utf-8")
        with self.assertRaises(TraceInputError):
            load_policy(path)


if __name__ == "__main__":
    unittest.main()
