"""Capture real portfolio project screenshots in CI.

The dashboard image is captured from a running Streamlit process. The other
images are browser captures of the actual CLI output and generated JSON reports.
"""
from __future__ import annotations

import html
import json
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

from playwright.sync_api import sync_playwright


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "screenshots"
APP_DIR = ROOT / "projects" / "ai-evaluation-dashboard"
BASE_URL = "http://127.0.0.1:8501"


def wait_for_server(timeout_seconds: int = 90) -> None:
    deadline = time.monotonic() + timeout_seconds
    health_url = f"{BASE_URL}/_stcore/health"
    while time.monotonic() < deadline:
        try:
            with urllib.request.urlopen(health_url, timeout=2) as response:
                if response.status == 200:
                    return
        except (OSError, urllib.error.URLError):
            time.sleep(1)
    raise RuntimeError("Streamlit did not become healthy within the startup window.")


def run_cli(project_dir: Path, command: list[str]) -> tuple[str, int]:
    result = subprocess.run(
        command,
        cwd=project_dir,
        check=False,
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
    )
    return result.stdout, result.returncode


def render_terminal_capture(page, output_path: Path, title: str, command: str,
                            output: str, report: dict) -> None:
    """Render real command output and its report in a browser screenshot."""
    report_text = json.dumps(report, indent=2, ensure_ascii=False)
    page.set_content(
        """<!doctype html>
<html lang="en">
<head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<style>
*{box-sizing:border-box}body{margin:0;background:#0a1220;color:#e7edf5;
font-family:ui-monospace,SFMono-Regular,Consolas,monospace;padding:38px}
main{max-width:1220px;margin:0 auto}.eyebrow{color:#62d9be;font:700 13px system-ui;
letter-spacing:.15em;text-transform:uppercase}.window{margin-top:18px;background:#101c2d;
border:1px solid #2d4057;border-radius:14px;overflow:hidden;box-shadow:0 25px 70px #0006}
.bar{padding:14px 18px;background:#17263b;color:#aabbd0;border-bottom:1px solid #2d4057;
font:600 14px system-ui}.dots{color:#7ed6c2;margin-right:12px}
.content{padding:24px}.command{color:#79a9ff;white-space:pre-wrap;font-size:15px}
.output{color:#e7edf5;white-space:pre-wrap;line-height:1.6;font-size:15px}
h1{font:700 30px system-ui;margin:10px 0 6px}p{font:16px/1.5 system-ui;color:#aebdd0}
pre{margin:0;white-space:pre-wrap;overflow-wrap:anywhere;color:#b7e5d4;font-size:13px;line-height:1.55}
.report{margin-top:22px;border-top:1px solid #2d4057;padding-top:18px}
.label{font:700 12px system-ui;letter-spacing:.12em;color:#62d9be;margin-bottom:10px}
</style></head>
<body><main>
<div class="eyebrow">Portfolio project · verified sample run</div>
<h1>__TITLE__</h1>
<p>Captured from the project's command-line program using its bundled sample data.</p>
<section class="window">
<div class="bar"><span class="dots">● ● ●</span>Terminal</div>
<div class="content">
<div class="command">$ __COMMAND__</div>
<pre class="output">__OUTPUT__</pre>
<div class="report"><div class="label">GENERATED JSON REPORT</div><pre>__REPORT__</pre></div>
</div></section></main></body></html>"""
        .replace("__TITLE__", html.escape(title))
        .replace("__COMMAND__", html.escape(command))
        .replace("__OUTPUT__", html.escape(output))
        .replace("__REPORT__", html.escape(report_text))
    )
    page.set_viewport_size({"width": 1440, "height": 1050})
    page.screenshot(path=str(output_path), full_page=True)


def main() -> int:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    log_path = OUTPUT / "streamlit.log"
    log_handle = log_path.open("w", encoding="utf-8")
    process = subprocess.Popen(
        [
            sys.executable, "-m", "streamlit", "run", str(APP_DIR / "app.py"),
            "--server.address=127.0.0.1", "--server.port=8501",
            "--server.headless=true", "--browser.gatherUsageStats=false",
        ],
        cwd=ROOT,
        stdout=log_handle,
        stderr=subprocess.STDOUT,
        text=True,
    )
    try:
        try:
            wait_for_server()
        except RuntimeError as exc:
            log_handle.flush()
            details = log_path.read_text(encoding="utf-8", errors="replace")
            raise RuntimeError(f"{exc} Streamlit log:\\n{details[-6000:]}") from exc
        with sync_playwright() as playwright:
            browser = playwright.chromium.launch(headless=True)
            page = browser.new_page(
                viewport={"width": 1440, "height": 1100},
                device_scale_factor=1,
            )
            page.goto(BASE_URL, wait_until="domcontentloaded", timeout=90000)
            page.wait_for_selector("[data-testid='stAppViewContainer']", timeout=60000)
            page.get_by_role("button", name="Load sample data").click(timeout=30000)
            page.wait_for_timeout(2500)
            page.screenshot(
                path=str(OUTPUT / "ai-evaluation-dashboard.png"),
                full_page=True,
            )

            temp_validator_report = OUTPUT / "sample-validation-output.json"
            validator_dir = ROOT / "projects" / "dataset-validator"
            validator_output, validator_code = run_cli(
                validator_dir,
                [
                    sys.executable, "validator.py", "sample_dataset.csv",
                    "--config", "config.example.json",
                    "--report", str(temp_validator_report),
                ],
            )
            if validator_code != 0:
                raise RuntimeError("Dataset Validator sample execution failed: " + validator_output)
            validator_report = json.loads(temp_validator_report.read_text(encoding="utf-8"))

            temp_trace_report = OUTPUT / "sample-trace-output.json"
            trace_dir = ROOT / "projects" / "ai-agent-trace-analyzer"
            trace_output, trace_code = run_cli(
                trace_dir,
                [
                    sys.executable, "analyzer.py", "sample_traces.jsonl",
                    "--policy", "policy.example.json",
                    "--report", str(temp_trace_report),
                ],
            )
            if trace_code != 0:
                raise RuntimeError("AI Agent Trace Analyzer sample execution failed: " + trace_output)
            trace_report = json.loads(temp_trace_report.read_text(encoding="utf-8"))

            render_terminal_capture(
                page, OUTPUT / "dataset-validator-cli.png",
                "Dataset Validator", "python validator.py sample_dataset.csv --config config.example.json",
                validator_output, validator_report,
            )
            render_terminal_capture(
                page, OUTPUT / "ai-agent-trace-analyzer-cli.png",
                "AI Agent Trace Analyzer", "python analyzer.py sample_traces.jsonl --policy policy.example.json",
                trace_output, trace_report,
            )
            temp_agreement_report = OUTPUT / "sample-agreement-output.json"
            agreement_dir = ROOT / "projects" / "inter-annotator-agreement-analyzer"
            agreement_output, agreement_code = run_cli(
                agreement_dir,
                [
                    sys.executable, "analyzer.py", "sample_annotations.csv",
                    "--report", str(temp_agreement_report),
                ],
            )
            if agreement_code != 0:
                raise RuntimeError("Inter-Annotator Agreement sample execution failed: " + agreement_output)
            agreement_report = json.loads(temp_agreement_report.read_text(encoding="utf-8"))
            render_terminal_capture(
                page, OUTPUT / "inter-annotator-agreement-cli.png",
                "Inter-Annotator Agreement Analyzer",
                "python analyzer.py sample_annotations.csv",
                agreement_output, agreement_report,
            )
            browser.close()

            # Temporary JSON files are inputs to the capture only; do not keep
            # them alongside the final image assets.
            temp_validator_report.unlink(missing_ok=True)
            temp_trace_report.unlink(missing_ok=True)
            temp_agreement_report.unlink(missing_ok=True)
        print("Created four project screenshots in docs/screenshots/.")
        return 0
    finally:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
        log_handle.close()
        log_path.unlink(missing_ok=True)


if __name__ == "__main__":
    raise SystemExit(main())
