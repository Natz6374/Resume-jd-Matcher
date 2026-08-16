"""
Resume ↔ Job Description Matcher
---------------------------------
Paste a resume and a job description, get an instant fit score,
matched skills, gaps, and AI-rewritten bullet points.

Uses Hugging Face's free Inference API.

Run with:
    streamlit run app.py
"""

import json
import os

import streamlit as st
from huggingface_hub import InferenceClient

# ---------- Page setup ----------
st.set_page_config(
    page_title="Resume ↔ JD Matcher",
    page_icon="🎯",
    layout="wide",
)

st.markdown(
    """
    <style>
    .big-score {
        font-size: 64px;
        font-weight: 700;
        text-align: center;
        margin-bottom: 0px;
    }
    .score-label {
        text-align: center;
        color: #888;
        margin-top: 0px;
    }
    .pill {
        display: inline-block;
        padding: 4px 12px;
        border-radius: 20px;
        margin: 3px;
        font-size: 14px;
    }
    .pill-match { background-color: #d1fae5; color: #065f46; }
    .pill-gap { background-color: #fee2e2; color: #991b1b; }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("🎯 Resume ↔ Job Description Matcher")
st.caption("Paste your resume and a job description. Get a match score, skill gaps, and rewritten bullet points — instantly. Powered by Hugging Face's free Inference API.")

# ---------- Sidebar: API key + model ----------
MODEL_OPTIONS = {
    "Qwen 2.5 7B Instruct (recommended, fast)": "Qwen/Qwen2.5-7B-Instruct",
    "Llama 3.1 8B Instruct": "meta-llama/Llama-3.1-8B-Instruct",
    "Mistral 7B Instruct v0.3": "mistralai/Mistral-7B-Instruct-v0.3",
}

with st.sidebar:
    st.header("Setup")
    hf_token = st.text_input(
        "Hugging Face Access Token",
        type="password",
        value=os.environ.get("HF_TOKEN", ""),
        help="Free — create one at huggingface.co/settings/tokens (read access is enough). Not stored anywhere, used only for this session.",
    )
    model_label = st.selectbox("Model", list(MODEL_OPTIONS.keys()))
    model_id = MODEL_OPTIONS[model_label]

    st.markdown("---")
    st.markdown(
        "**How it works**\n\n"
        "1. Paste your resume text\n"
        "2. Paste the job description\n"
        "3. Click *Analyze Match*\n"
        "4. Get a score, gaps, and rewrite suggestions\n\n"
        "**Getting a free token**\n"
        "1. Sign up at [huggingface.co](https://huggingface.co)\n"
        "2. Go to Settings → Access Tokens\n"
        "3. Create a new token (Read role is enough)\n"
        "4. Paste it above — no credit card needed"
    )
    st.markdown("---")
    if st.button("Load sample data"):
        st.session_state["resume_text"] = open("sample_data/sample_resume.txt").read()
        st.session_state["jd_text"] = open("sample_data/sample_jd.txt").read()

# ---------- Input columns ----------
col1, col2 = st.columns(2)

with col1:
    st.subheader("📄 Your Resume")
    resume_text = st.text_area(
        "Paste resume text",
        height=350,
        key="resume_text",
        placeholder="Paste the full text of your resume here...",
    )

with col2:
    st.subheader("💼 Job Description")
    jd_text = st.text_area(
        "Paste job description",
        height=350,
        key="jd_text",
        placeholder="Paste the full job description here...",
    )

analyze = st.button("🔍 Analyze Match", type="primary", use_container_width=True)

# ---------- Core analysis call ----------
SYSTEM_PROMPT = """You are an expert technical recruiter and resume coach.
Compare the given resume against the given job description and respond with
ONLY valid JSON (no markdown, no preamble, no code fences, no explanation
before or after) in this exact shape:

{
  "match_score": <integer 0-100>,
  "summary": "<one or two sentence honest verdict>",
  "matched_skills": ["skill1", "skill2"],
  "missing_skills": ["skill1", "skill2"],
  "bullet_rewrites": [
    {"original": "<a weak or generic bullet from the resume, or empty string if none found>",
     "improved": "<a rewritten, JD-aligned version, honest, no fabricated skills>"}
  ],
  "overall_advice": "<2-3 sentences of concrete, honest advice>"
}

Rules:
- Be honest. Do not inflate the score to be encouraging.
- Never suggest adding skills the resume gives no evidence for. Flag gaps instead.
- bullet_rewrites should have 2-4 entries.
- Keep matched_skills and missing_skills to concrete, specific skills/tools.
- Output ONLY the JSON object, nothing else.
"""


def extract_json(raw: str) -> dict:
    """HF models sometimes wrap JSON in text or code fences — pull the object out."""
    raw = raw.strip()
    raw = raw.replace("```json", "").replace("```", "").strip()
    start = raw.find("{")
    end = raw.rfind("}")
    if start == -1 or end == -1:
        raise ValueError("No JSON object found in model output")
    return json.loads(raw[start : end + 1])


def call_hf(resume, jd, token, model):
    client = InferenceClient(model=model, token=token)
    completion = client.chat_completion(
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"RESUME:\n{resume}\n\nJOB DESCRIPTION:\n{jd}"},
        ],
        max_tokens=1500,
        temperature=0.3,
    )
    raw = completion.choices[0].message.content
    return extract_json(raw)


# ---------- Run + render results ----------
if analyze:
    if not hf_token:
        st.error("Add your Hugging Face access token in the sidebar first.")
    elif not resume_text.strip() or not jd_text.strip():
        st.error("Paste both a resume and a job description.")
    else:
        with st.spinner("Analyzing fit..."):
            try:
                result = call_hf(resume_text, jd_text, hf_token, model_id)
                st.session_state["result"] = result
            except Exception as e:
                st.error(f"Something went wrong: {e}")
                st.caption("Tip: if the model is 'loading' or overloaded on the free tier, wait a few seconds and try again — or switch models in the sidebar.")

if "result" in st.session_state:
    r = st.session_state["result"]
    st.markdown("---")

    score = r.get("match_score", 0)
    color = "#16a34a" if score >= 75 else "#d97706" if score >= 50 else "#dc2626"

    score_col, summary_col = st.columns([1, 2])
    with score_col:
        st.markdown(f'<p class="big-score" style="color:{color}">{score}%</p>', unsafe_allow_html=True)
        st.markdown('<p class="score-label">Match Score</p>', unsafe_allow_html=True)
    with summary_col:
        st.markdown("### Verdict")
        st.write(r.get("summary", ""))

    st.markdown("### Skills")
    sk1, sk2 = st.columns(2)
    with sk1:
        st.markdown("**✅ Matched**")
        for s in r.get("matched_skills", []):
            st.markdown(f'<span class="pill pill-match">{s}</span>', unsafe_allow_html=True)
    with sk2:
        st.markdown("**⚠️ Missing / Gaps**")
        for s in r.get("missing_skills", []):
            st.markdown(f'<span class="pill pill-gap">{s}</span>', unsafe_allow_html=True)

    st.markdown("### ✍️ Suggested Bullet Rewrites")
    for item in r.get("bullet_rewrites", []):
        with st.container(border=True):
            if item.get("original"):
                st.markdown(f"**Original:** {item['original']}")
            st.markdown(f"**Improved:** {item['improved']}")

    st.markdown("### 💡 Overall Advice")
    st.info(r.get("overall_advice", ""))
