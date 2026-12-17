"""Streamlit interface for transparent human-led AI response evaluation."""
from __future__ import annotations

import json
from pathlib import Path

import pandas as pd
import streamlit as st

from evaluation import DEFAULT_WEIGHTS, DIMENSIONS, DatasetError, add_weighted_scores, summary_metrics, validate_dataset

st.set_page_config(page_title="AI Response Evaluation Dashboard", page_icon="📊", layout="wide")
st.title("AI Response Evaluation Dashboard")
st.caption("A transparent workspace for rubric-based human review of AI-generated responses.")
st.info("This application calculates scores entered by reviewers. It does not independently verify facts or act as an autonomous AI judge.")

with st.sidebar:
    st.header("Evaluation settings")
    st.write("Adjust the relative importance of each rubric dimension.")
    weights = {}
    for dimension, default in DEFAULT_WEIGHTS.items():
        weights[dimension] = st.slider(dimension.replace("_", " ").title(), 0.0, 1.0, float(default), 0.05)
    st.caption("Weights are normalized automatically. At least one must be above zero.")
    uploaded = st.file_uploader("Upload evaluation CSV", type=["csv"])
    use_sample = st.button("Load sample data", use_container_width=True)

if "evaluation_data" not in st.session_state:
    st.session_state.evaluation_data = None
if use_sample:
    st.session_state.evaluation_data = pd.read_csv(Path(__file__).resolve().parent / "sample_evaluations.csv")
if uploaded is not None:
    try:
        st.session_state.evaluation_data = pd.read_csv(uploaded)
    except (UnicodeDecodeError, pd.errors.ParserError, OSError) as exc:
        st.error(f"Could not read the uploaded CSV: {exc}")

frame = st.session_state.evaluation_data
if frame is None:
    st.markdown("### Get started")
    st.write("Load the included sample dataset or upload a CSV with the required columns.")
    st.code("id,prompt,response,accuracy,relevance,clarity,instruction_following\nsample-001,Question,Response,5,4,4,5")
    st.stop()

issues = validate_dataset(frame)
if issues:
    st.error(f"Dataset validation found {len(issues)} issue(s). Correct the CSV and upload it again.")
    st.write(issues[:50])
    if len(issues) > 50:
        st.caption(f"Showing first 50 of {len(issues)} issues.")
    st.stop()

try:
    scored = add_weighted_scores(frame, weights)
except (DatasetError, ValueError) as exc:
    st.error(str(exc))
    st.stop()

metrics = summary_metrics(scored)
col1, col2, col3 = st.columns(3)
col1.metric("Responses reviewed", metrics["record_count"])
col2.metric("Mean weighted score", f"{metrics['mean_weighted_score']:.2f} / 5")
col3.metric("Highest score", f"{scored['weighted_score'].max():.2f} / 5")

st.subheader("Rubric dimension averages")
averages = pd.Series(metrics["dimension_averages"], name="Average score")
averages_frame = averages.rename_axis("Dimension").reset_index()
st.bar_chart(averages_frame, x="Dimension", y="Average score")

st.subheader("Response-level results")
minimum, maximum = st.slider("Filter by weighted score", 1.0, 5.0, (1.0, 5.0), 0.1)
filtered = scored[scored["weighted_score"].between(minimum, maximum)]
st.dataframe(filtered, use_container_width=True, hide_index=True)
st.caption(f"Showing {len(filtered)} of {len(scored)} responses.")

csv_bytes = filtered.to_csv(index=False).encode("utf-8")
json_bytes = json.dumps({"summary": metrics, "records": filtered.to_dict(orient="records")}, indent=2, default=str).encode("utf-8")
d1, d2 = st.columns(2)
d1.download_button("Download filtered CSV", csv_bytes, "ai-evaluation-results.csv", "text/csv", use_container_width=True)
d2.download_button("Download evaluation JSON", json_bytes, "ai-evaluation-report.json", "application/json", use_container_width=True)

with st.expander("Scoring methodology"):
    st.write("Each rubric dimension is rated from 1 (lowest) to 5 (highest). The weighted score is the sum of each dimension multiplied by its normalized weight. The four dimensions are accuracy, relevance, clarity, and instruction following.")
    st.write("Document your rubric definitions and reviewer calibration process when using this dashboard in a real evaluation project.")
