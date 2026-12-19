"""Create short silent walkthrough videos from the repository's real project assets."""
from __future__ import annotations

import json
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
PROJECTS = ROOT / "projects"
SHOTS = ROOT / "docs" / "screenshots"
DEMOS = ROOT / "docs" / "demos"
W, H, FPS = 1280, 720, 12
BG, PANEL, TEXT, MUTED, ACCENT, BLUE = (
    "#0b1220", "#14243a", "#edf3fa", "#a8b7c9", "#65d6bd", "#88a9ff"
)


def font(size: int, bold: bool = False):
    paths = (
        ["/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"]
        if bold else ["/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]
    )
    for path in paths:
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def wrap(draw, text, face, max_width):
    lines, current = [], ""
    for word in text.split():
        candidate = f"{current} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=face)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def run_agreement_sample():
    folder = PROJECTS / "inter-annotator-agreement-analyzer"
    report_path = DEMOS / ".agreement-report.json"
    result = subprocess.run(
        [sys.executable, "analyzer.py", "sample_annotations.csv",
         "--report", str(report_path)],
        cwd=folder, text=True, stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT, check=False,
    )
    if result.returncode != 0:
        raise RuntimeError("Inter-annotator sample run failed:\n" + result.stdout)
    report = json.loads(report_path.read_text(encoding="utf-8"))
    report_path.unlink(missing_ok=True)
    return result.stdout, report


def agreement_screenshot(output, report, target):
    image = Image.new("RGB", (1440, 920), BG)
    draw = ImageDraw.Draw(image)
    draw.text((64, 44), "SAMPLE RUN / INTER-ANNOTATOR AGREEMENT", font=font(19, True), fill=ACCENT)
    draw.text((64, 92), "Reviewer consistency report", font=font(38, True), fill=TEXT)
    draw.rounded_rectangle((58, 160, 1382, 850), radius=18, fill="#101c2d", outline="#37516d", width=2)
    draw.text((88, 190), "TERMINAL", font=font(16, True), fill=MUTED)
    draw.text((88, 244), "$ python analyzer.py sample_annotations.csv", font=font(20), fill=BLUE)
    draw.text((88, 298), output.strip()[:180], font=font(20), fill=TEXT)
    draw.text((88, 376), "REPORT SUMMARY", font=font(16, True), fill=ACCENT)
    summary = [
        f"Items compared: {report['item_count']}",
        f"Annotators: {', '.join(report['annotators'])}",
        f"Observed agreement: {report['percent_agreement']:.2f}%",
        f"Cohen's kappa: {report['cohens_kappa']}",
        f"Disagreements: {report['disagreement_count']}",
    ]
    y = 430
    for line in summary:
        draw.text((90, y), line, font=font(22), fill=TEXT)
        y += 56
    image.save(target)


def draw_slide(project, scene, frame_index, total_frames):
    canvas = Image.new("RGB", (W, H), BG)
    draw = ImageDraw.Draw(canvas)
    draw.rectangle((0, 0, W, 8), fill=ACCENT)
    draw.text((64, 42), project["eyebrow"], font=font(15, True), fill=ACCENT)
    draw.text((64, 82), project["name"], font=font(32, True), fill=TEXT)
    y = 174
    for line in wrap(draw, scene["title"], font(29, True), 440):
        draw.text((66, y), line, font=font(29, True), fill=TEXT)
        y += 41
    y += 14
    for line in wrap(draw, scene["copy"], font(19), 435):
        draw.text((68, y), line, font=font(19), fill=MUTED)
        y += 30
    y += 18
    for point in scene["points"]:
        draw.rounded_rectangle((68, y + 5, 79, y + 16), radius=4, fill=ACCENT)
        lines = wrap(draw, point, font(16), 390)
        for line in lines:
            draw.text((94, y), line, font=font(16), fill=TEXT)
            y += 24
        y += 8

    draw.rounded_rectangle((560, 148, 1216, 612), radius=16, fill=PANEL, outline="#37516d", width=2)
    shot = Image.open(project["image"]).convert("RGB")
    shot.thumbnail((620, 425), Image.Resampling.LANCZOS)
    canvas.paste(shot, (578 + (620 - shot.width) // 2, 166 + (425 - shot.height) // 2))
    draw.text((66, 648), "SAMPLE WORKFLOW  /  SOURCE AND TESTS IN THIS REPOSITORY", font=font(13, True), fill=MUTED)
    draw.rounded_rectangle((66, 686, 1214, 693), radius=4, fill="#23344b")
    progress = (frame_index + 1) / total_frames
    draw.rounded_rectangle((66, 686, 66 + int(1148 * progress), 693), radius=4, fill=ACCENT)
    return canvas


def create_video(project):
    seconds_per_scene = 2
    total = len(project["scenes"]) * seconds_per_scene * FPS
    temporary = DEMOS / (".frames-" + project["slug"])
    if temporary.exists():
        shutil.rmtree(temporary)
    temporary.mkdir(parents=True)
    poster = DEMOS / (project["slug"] + "-poster.png")
    output = DEMOS / (project["slug"] + ".mp4")

    for frame_no in range(total):
        scene_no = min(len(project["scenes"]) - 1, frame_no // (seconds_per_scene * FPS))
        frame = draw_slide(project, project["scenes"][scene_no], frame_no, total)
        frame.save(temporary / f"frame_{frame_no:04d}.png", optimize=True)
        if frame_no == 0:
            frame.save(poster, optimize=True)

    subprocess.run([
        "ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS),
        "-i", str(temporary / "frame_%04d.png"),
        "-c:v", "libx264", "-preset", "veryfast", "-crf", "27",
        "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(output),
    ], check=True)
    shutil.rmtree(temporary)


def main():
    if shutil.which("ffmpeg") is None:
        raise RuntimeError("ffmpeg is required to build the walkthrough videos.")
    DEMOS.mkdir(parents=True, exist_ok=True)

    agreement_output, agreement_report = run_agreement_sample()
    agreement_image = SHOTS / "inter-annotator-agreement-cli.png"
    agreement_screenshot(agreement_output, agreement_report, agreement_image)

    projects = [
        {
            "slug": "ai-evaluation-dashboard",
            "name": "AI Response Evaluation Dashboard",
            "eyebrow": "HUMAN-LED MODEL EVALUATION",
            "image": SHOTS / "ai-evaluation-dashboard.png",
            "scenes": [
                {"title": "Review model responses against a defined rubric.",
                 "copy": "A reviewer-facing workspace for structured, explainable scoring.",
                 "points": ["Scores are supplied by a human reviewer.", "Four dimensions keep each review consistent."]},
                {"title": "Load a CSV and validate it first.",
                 "copy": "The application checks its input before calculating or displaying scores.",
                 "points": ["Required values and identifiers are checked.", "Invalid ratings are rejected."]},
                {"title": "Compare dimensions with weighted scores.",
                 "copy": "Adjust the relative importance of each rubric dimension.",
                 "points": ["Weights are normalized.", "Summary metrics and response-level results are available."]},
                {"title": "Export the reviewed results.",
                 "copy": "Use the filtered results in a separate analysis workflow.",
                 "points": ["Download CSV or JSON.", "The dashboard is not an autonomous AI judge."]},
            ],
        },
        {
            "slug": "dataset-validator",
            "name": "Dataset Validator",
            "eyebrow": "ANNOTATION DATA QUALITY",
            "image": SHOTS / "dataset-validator-cli.png",
            "scenes": [
                {"title": "Catch data defects before they travel downstream.",
                 "copy": "A focused command-line validator for structured annotation datasets.",
                 "points": ["Configure required columns and allowed labels.", "The source file remains read-only."]},
                {"title": "Check schema and record-level values.",
                 "copy": "Validate headers, required fields, identifiers and timestamps.",
                 "points": ["Detect duplicates and empty values.", "Require timezone-aware ISO timestamps when configured."]},
                {"title": "Get actionable validation findings.",
                 "copy": "Issues point to the affected row and column.",
                 "points": ["Malformed records and duplicate headers are reported.", "Bad configuration is treated as an input error."]},
                {"title": "Keep the report separate from the source.",
                 "copy": "A JSON report and exit code make the tool easy to use in scripts.",
                 "points": ["No automatic repair or silent data changes.", "Suitable for repeatable QA checks."]},
            ],
        },
        {
            "slug": "ai-agent-trace-analyzer",
            "name": "AI Agent Trace Analyzer",
            "eyebrow": "AGENT EXECUTION ANALYSIS",
            "image": SHOTS / "ai-agent-trace-analyzer-cli.png",
            "scenes": [
                {"title": "Inspect recorded agent execution.",
                 "copy": "A dependency-free analyzer for line-delimited JSON trace events.",
                 "points": ["Reads recorded events; does not replay actions.", "Checks required fields and timestamps."]},
                {"title": "Follow events and tool-call relationships.",
                 "copy": "Trace links and tool-call identifiers are checked across events.",
                 "points": ["Find missing parents and duplicate IDs.", "Detect calls without matching results."]},
                {"title": "Apply configured tool policy checks.",
                 "copy": "An optional allowlist flags recorded calls outside the expected tool set.",
                 "points": ["Count guardrail denials.", "Identify failed outcomes and mismatched tool names."]},
                {"title": "Use the report to guide investigation.",
                 "copy": "Findings are summarized in a JSON report for human review.",
                 "points": ["An allowlist does not prove an action was safe.", "The analyzer does not certify an agent."]},
            ],
        },
        {
            "slug": "inter-annotator-agreement-analyzer",
            "name": "Inter-Annotator Agreement Analyzer",
            "eyebrow": "REVIEWER CONSISTENCY",
            "image": agreement_image,
            "scenes": [
                {"title": "Measure whether two reviewers label consistently.",
                 "copy": "A small analysis tool for paired categorical annotations.",
                 "points": ["One label per item from each reviewer.", "Complete item pairs are required."]},
                {"title": "Validate reviewer records before scoring.",
                 "copy": "Duplicate assignments, missing labels and incomplete pairs stop the analysis.",
                 "points": ["Input rows are not modified.", "The tool does not guess missing labels."]},
                {"title": "Calculate agreement beyond raw matching.",
                 "copy": "The report contains percent agreement and chance-adjusted Cohen's kappa.",
                 "points": ["A confusion matrix shows label pairs.", "Kappa is reported as undefined when necessary."]},
                {"title": "Find items that need adjudication.",
                 "copy": "Disagreements are listed by item ID for follow-up.",
                 "points": ["No labels are automatically changed.", "Interpret the statistic with sample size and guidance."]},
            ],
        },
    ]

    for project in projects:
        if not project["image"].exists():
            raise RuntimeError("Missing screenshot: " + str(project["image"]))
        create_video(project)
    print("Created four silent MP4 walkthroughs and their poster images.")


if __name__ == "__main__":
    main()
