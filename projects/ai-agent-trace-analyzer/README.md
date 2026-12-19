# AI Agent Trace Analyzer

![AI Agent Trace Analyzer sample output](../../docs/screenshots/ai-agent-trace-analyzer-cli.png)

**Short walkthrough:** [Watch the MP4 demonstration](../../docs/demos/ai-agent-trace-analyzer.mp4) · [View poster](../../docs/demos/ai-agent-trace-analyzer-poster.png)


![AI Agent Trace Analyzer command-line report](../../docs/screenshots/ai-agent-trace-analyzer-cli.png)

![Python project tests](https://github.com/danteodinga958-collab/Dmoc-intl/actions/workflows/python-tests.yml/badge.svg)

A dependency-free Python tool for inspecting JSONL agent execution traces. It focuses on agent reliability: trace integrity, tool-call/result relationships, policy compliance, guardrail outcomes, and operational failures.

## What it checks

- Required event fields and timezone-aware ISO-8601 timestamps.
- Duplicate event identifiers and missing or cross-trace parent references.
- Tool calls without results, orphan results, duplicate results, and mismatched tool names.
- Tool use against an explicit allowlist.
- Guardrail denials and failed tool outcomes as report metrics.

The analyzer reads trace files without modifying them. It reports findings; it does not execute tools, replay agent actions, or determine whether an agent's reasoning was correct.

## Event format

Each line is one JSON object. Supported `event_type` values are:

- `agent_decision`
- `tool_call`
- `tool_result`
- `guardrail`
- `final_response`
- `error`

Every event includes `event_id`, `trace_id`, `event_type`, and a timezone-aware `timestamp`. Tool-call events also require `tool_call_id` and `tool_name`. Tool-result events require `tool_call_id` and a `status` of `success`, `error`, or `failed`. Guardrail events require a `decision` of `allow` or `deny`.

See [sample_traces.jsonl](sample_traces.jsonl) for a working example.

## Run

Python 3.10+ is recommended. The project uses only the Python standard library.

```bash
python analyzer.py sample_traces.jsonl --policy policy.example.json --report trace-analysis-report.json
```

The policy file is optional. When supplied, it must contain an `allowed_tools` array:

```json
{
  "allowed_tools": ["search", "browser", "calculator"]
}
```

Exit codes:
- `0`: analysis completed with no structural or policy issues
- `1`: analysis completed and one or more issues were found
- `2`: input, policy, or report-writing error

## Report metrics

The JSON report includes event and trace counts, tool calls and results, failed tool results, unauthorized tool attempts, guardrail denials, and line-specific issues.

Example output: [sample_trace_report.json](sample_trace_report.json).

## Tests

```bash
python -m unittest discover -s tests -v
```

## Design boundaries

- Trace data is treated as untrusted input.
- The input JSONL file is read-only; reports are written separately.
- A denied guardrail decision and a failed tool result are measurable outcomes, not automatically malformed trace records.
- An allowlist can identify tools outside the configured policy. It does not prove that an allowed tool call was safe or correctly authorized in a broader business context.
