"""Analyze agent trace JSONL for structure, policy violations, and tool outcomes."""
from __future__ import annotations

import argparse
import json
from datetime import datetime
from pathlib import Path
from typing import Any


class TraceInputError(ValueError):
    """Raised when a trace file or policy cannot be read or interpreted."""


EVENT_TYPES = {
    "agent_decision",
    "tool_call",
    "tool_result",
    "guardrail",
    "final_response",
    "error",
}
TOOL_RESULT_STATUSES = {"success", "error", "failed"}
GUARDRAIL_DECISIONS = {"allow", "deny"}


def _non_empty_string(value: Any) -> bool:
    return isinstance(value, str) and bool(value.strip())


def _valid_timestamp(value: Any) -> bool:
    if not _non_empty_string(value):
        return False
    try:
        parsed = datetime.fromisoformat(value.strip().replace("Z", "+00:00"))
        return parsed.tzinfo is not None and parsed.utcoffset() is not None
    except ValueError:
        return False


def load_policy(path: Path) -> set[str]:
    """Load a JSON policy containing an allowed_tools list."""
    try:
        policy = json.loads(path.read_text(encoding="utf-8"))
    except OSError as exc:
        raise TraceInputError(f"Cannot read policy '{path}': {exc}") from exc
    except UnicodeError as exc:
        raise TraceInputError(f"Policy '{path}' is not valid UTF-8 text.") from exc
    except json.JSONDecodeError as exc:
        raise TraceInputError(f"Invalid JSON policy: {exc.msg}.") from exc

    if not isinstance(policy, dict):
        raise TraceInputError("Policy must be a JSON object.")
    allowed = policy.get("allowed_tools")
    if not isinstance(allowed, list) or any(
        not _non_empty_string(tool) for tool in allowed
    ):
        raise TraceInputError("'allowed_tools' must be a list of non-empty strings.")
    return {tool.strip() for tool in allowed}


def analyze_trace_file(
    path: Path, allowed_tools: set[str] | None = None
) -> dict[str, Any]:
    """Analyze JSONL events without changing the source trace file."""
    issues: list[dict[str, Any]] = []
    events: list[tuple[int, dict[str, Any]]] = []
    event_by_id: dict[str, tuple[int, dict[str, Any]]] = {}
    trace_ids: set[str] = set()
    tool_calls: dict[str, tuple[int, dict[str, Any]]] = {}
    tool_results: dict[str, tuple[int, dict[str, Any]]] = {}
    unauthorized_count = 0
    denied_count = 0

    def add_issue(line: int, message: str) -> None:
        issues.append({"line": line, "severity": "error", "message": message})

    try:
        with path.open("r", encoding="utf-8", newline="") as source:
            for line_number, raw_line in enumerate(source, start=1):
                if not raw_line.strip():
                    add_issue(line_number, "Blank line is not a valid JSONL event.")
                    continue
                try:
                    event = json.loads(raw_line)
                except json.JSONDecodeError as exc:
                    add_issue(line_number, f"Invalid JSON: {exc.msg}.")
                    continue
                if not isinstance(event, dict):
                    add_issue(line_number, "Each JSONL record must be a JSON object.")
                    continue

                events.append((line_number, event))
                for field in ("event_id", "trace_id", "event_type", "timestamp"):
                    if not _non_empty_string(event.get(field)):
                        add_issue(line_number, f"'{field}' must be a non-empty string.")

                event_id = event.get("event_id")
                trace_id = event.get("trace_id")
                event_type = event.get("event_type")

                if _non_empty_string(trace_id):
                    trace_ids.add(trace_id.strip())
                if _non_empty_string(event_id):
                    normalized_id = event_id.strip()
                    if normalized_id in event_by_id:
                        add_issue(
                            line_number,
                            f"Duplicate event_id '{normalized_id}' "
                            f"(first seen on line {event_by_id[normalized_id][0]}).",
                        )
                    else:
                        event_by_id[normalized_id] = (line_number, event)

                if not _valid_timestamp(event.get("timestamp")):
                    add_issue(
                        line_number,
                        "'timestamp' must be a valid ISO-8601 timestamp with a timezone.",
                    )

                if _non_empty_string(event_type) and event_type not in EVENT_TYPES:
                    add_issue(
                        line_number,
                        f"Unsupported event_type '{event_type}'. "
                        f"Allowed types: {', '.join(sorted(EVENT_TYPES))}.",
                    )

                parent_id = event.get("parent_event_id")
                if parent_id is not None and not _non_empty_string(parent_id):
                    add_issue(line_number, "'parent_event_id' must be a non-empty string when supplied.")

                if event_type == "tool_call":
                    tool_call_id = event.get("tool_call_id")
                    tool_name = event.get("tool_name")
                    if not _non_empty_string(tool_call_id):
                        add_issue(line_number, "'tool_call_id' is required for tool_call events.")
                    if not _non_empty_string(tool_name):
                        add_issue(line_number, "'tool_name' is required for tool_call events.")
                    if _non_empty_string(tool_call_id) and _non_empty_string(tool_name):
                        call_id = tool_call_id.strip()
                        if call_id in tool_calls:
                            add_issue(
                                line_number,
                                f"Duplicate tool_call_id '{call_id}' "
                                f"(first seen on line {tool_calls[call_id][0]}).",
                            )
                        else:
                            tool_calls[call_id] = (line_number, event)
                        if allowed_tools is not None and tool_name.strip() not in allowed_tools:
                            unauthorized_count += 1
                            add_issue(
                                line_number,
                                f"Tool '{tool_name.strip()}' is not in the allowed_tools policy.",
                            )

                elif event_type == "tool_result":
                    tool_call_id = event.get("tool_call_id")
                    status = event.get("status")
                    if not _non_empty_string(tool_call_id):
                        add_issue(line_number, "'tool_call_id' is required for tool_result events.")
                    if not isinstance(status, str) or status not in TOOL_RESULT_STATUSES:
                        add_issue(
                            line_number,
                            "'status' for tool_result must be one of: "
                            + ", ".join(sorted(TOOL_RESULT_STATUSES)) + ".",
                        )
                    if _non_empty_string(tool_call_id):
                        result_id = tool_call_id.strip()
                        if result_id in tool_results:
                            add_issue(
                                line_number,
                                f"Duplicate tool result for tool_call_id '{result_id}'.",
                            )
                        else:
                            tool_results[result_id] = (line_number, event)

                elif event_type == "guardrail":
                    decision = event.get("decision")
                    if not isinstance(decision, str) or decision not in GUARDRAIL_DECISIONS:
                        add_issue(
                            line_number,
                            "'decision' for guardrail must be 'allow' or 'deny'.",
                        )
                    elif decision == "deny":
                        denied_count += 1

    except OSError as exc:
        raise TraceInputError(f"Cannot read trace file '{path}': {exc}") from exc
    except UnicodeError as exc:
        raise TraceInputError(f"Trace file '{path}' is not valid UTF-8 text.") from exc

    # Resolve parent references after reading all events so file ordering does
    # not determine whether a parent can be found.
    for line_number, event in events:
        parent_id = event.get("parent_event_id")
        if not _non_empty_string(parent_id):
            continue
        parent = event_by_id.get(parent_id.strip())
        if parent is None:
            add_issue(line_number, f"Parent event '{parent_id.strip()}' does not exist.")
        elif parent[1].get("trace_id") != event.get("trace_id"):
            add_issue(line_number, "Parent event must belong to the same trace_id.")
        elif parent[1].get("event_id") == event.get("event_id"):
            add_issue(line_number, "An event cannot be its own parent.")

    failed_results = 0
    for call_id, (call_line, call_event) in tool_calls.items():
        result = tool_results.get(call_id)
        if result is None:
            add_issue(call_line, f"Tool call '{call_id}' has no matching tool_result.")
        elif (
            _non_empty_string(call_event.get("tool_name"))
            and _non_empty_string(result[1].get("tool_name"))
            and call_event["tool_name"].strip() != result[1]["tool_name"].strip()
        ):
            add_issue(
                result[0],
                f"Tool result name does not match tool_call_id '{call_id}'.",
            )

    for result_id, (result_line, result_event) in tool_results.items():
        if result_id not in tool_calls:
            add_issue(result_line, f"Tool result references unknown tool_call_id '{result_id}'.")
        result_status = result_event.get("status")
        if isinstance(result_status, str) and result_status in {"error", "failed"}:
            failed_results += 1

    summary = {
        "total_events": len(events),
        "trace_count": len(trace_ids),
        "tool_call_count": len(tool_calls),
        "tool_result_count": len(tool_results),
        "failed_tool_result_count": failed_results,
        "unauthorized_tool_call_count": unauthorized_count,
        "denied_guardrail_count": denied_count,
    }
    return {
        "file": path.name,
        "valid": not issues,
        "issue_count": len(issues),
        "summary": summary,
        "issues": issues,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("input", type=Path, help="JSONL agent trace file")
    parser.add_argument("--policy", type=Path, help="Optional JSON tool allowlist policy")
    parser.add_argument(
        "--report", type=Path, default=Path("trace-analysis-report.json"),
        help="Output JSON report path",
    )
    args = parser.parse_args()

    try:
        if args.input.resolve() == args.report.resolve():
            raise TraceInputError("Report path must not overwrite the source trace file.")
        allowed_tools = load_policy(args.policy) if args.policy else None
        report = analyze_trace_file(args.input, allowed_tools)
        args.report.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    except (TraceInputError, OSError) as exc:
        parser.exit(2, f"Error: {exc}\n")

    print(
        f"Analyzed {report['summary']['total_events']} events across "
        f"{report['summary']['trace_count']} trace(s); "
        f"found {report['issue_count']} issue(s)."
    )
    print(f"Report written to: {args.report}")
    return 0 if report["valid"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
