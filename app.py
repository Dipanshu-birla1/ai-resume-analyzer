import re
from io import BytesIO

import PyPDF2
import streamlit as st

st.set_page_config(
    page_title="AI Resume Analyzer",
    layout="wide",
    initial_sidebar_state="expanded",
)

st.markdown(
    """
    <style>
    .stApp {
        background-color: #FFFFFF;
        color: #111827;
        font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif;
    }
    .block-container {
        padding-top: 2rem;
        padding-bottom: 2.5rem;
        max-width: 1180px;
    }
    section[data-testid="stSidebar"] {
        background-color: #F8F9FA;
        border-right: 1px solid #E5E7EB;
    }
    .page-header {
        border-bottom: 1px solid #E5E7EB;
        padding-bottom: 1rem;
        margin-bottom: 1.5rem;
    }
    .page-kicker {
        font-size: 0.75rem;
        font-weight: 600;
        letter-spacing: 0.08em;
        text-transform: uppercase;
        color: #EA580C;
        margin-bottom: 0.25rem;
    }
    .page-title {
        font-size: 1.75rem;
        font-weight: 700;
        color: #111827;
        margin: 0;
        line-height: 1.2;
    }
    .page-subtitle {
        font-size: 0.95rem;
        color: #4B5563;
        margin-top: 0.35rem;
        margin-bottom: 0;
    }
    .kpi-card {
        background-color: #F8F9FA;
        border: 1px solid #E5E7EB;
        border-radius: 6px;
        padding: 1rem 1.25rem;
    }
    .kpi-label {
        font-size: 0.78rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.05em;
        color: #6B7280;
        margin-bottom: 0.35rem;
    }
    .kpi-value {
        font-size: 1.65rem;
        font-weight: 700;
        color: #111827;
        line-height: 1.1;
    }
    .kpi-accent {
        color: #EA580C;
    }
    .panel-box {
        background-color: #FFFFFF;
        border: 1px solid #E5E7EB;
        border-radius: 6px;
        padding: 1rem 1.25rem;
        margin-top: 0.5rem;
    }
    .panel-heading {
        font-size: 0.92rem;
        font-weight: 600;
        color: #111827;
        margin-bottom: 0.75rem;
    }
    .tag-row {
        display: flex;
        flex-wrap: wrap;
        gap: 0.45rem;
    }
    .skill-tag-match {
        background-color: #FFF7ED;
        color: #9A3412;
        border: 1px solid #FDBA74;
        border-radius: 4px;
        padding: 0.22rem 0.6rem;
        font-size: 0.82rem;
        font-weight: 500;
    }
    .skill-tag-miss {
        background-color: #F3F4F6;
        color: #374151;
        border: 1px solid #D1D5DB;
        border-radius: 4px;
        padding: 0.22rem 0.6rem;
        font-size: 0.82rem;
        font-weight: 500;
    }
    .rec-item {
        border-left: 3px solid #EA580C;
        background-color: #F8F9FA;
        padding: 0.65rem 0.9rem;
        margin-bottom: 0.55rem;
        font-size: 0.9rem;
        color: #1F2937;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

SKILLS = [
    "python", "sql", "machine learning", "deep learning", "nlp", "rag", "llm",
    "streamlit", "fastapi", "flask", "django", "docker", "kubernetes", "git",
    "github", "tensorflow", "pytorch", "scikit-learn", "pandas", "numpy",
    "matplotlib", "plotly", "aws", "gcp", "azure", "ci/cd", "postgresql",
    "mongodb", "redis", "rest api", "react", "typescript", "javascript",
    "langchain", "data analysis", "statistics", "excel", "power bi", "tableau",
]


def extract_pdf_text(uploaded_file) -> str:
    raw_bytes = uploaded_file.read()
    reader = PyPDF2.PdfReader(BytesIO(raw_bytes))
    pages = []
    for page in reader.pages:
        text = page.extract_text() or ""
        if text.strip():
            pages.append(text.strip())
    return "\n".join(pages)


def extract_skills(text: str) -> set[str]:
    lowered = text.lower()
    found = set()
    for skill in SKILLS:
        pattern = r"(?<!\w)" + re.escape(skill) + r"(?!\w)"
        if re.search(pattern, lowered):
            found.add(skill)
    return found


def analyze_resume(resume_text: str, jd_text: str) -> tuple[list[str], list[str], float]:
    resume_skills = extract_skills(resume_text)
    jd_skills = extract_skills(jd_text)

    if jd_skills:
        matched = sorted(resume_skills & jd_skills)
        missing = sorted(jd_skills - resume_skills)
        score = round((len(matched) / len(jd_skills)) * 100.0, 1)
        return matched, missing, score

    resume_words = set(re.findall(r"\b[a-zA-Z]{3,}\b", resume_text.lower()))
    jd_words = set(re.findall(r"\b[a-zA-Z]{3,}\b", jd_text.lower()))
    overlap = resume_words & jd_words
    score = round((len(overlap) / max(len(jd_words), 1)) * 100.0, 1)
    return sorted(resume_skills), [], min(score, 100.0)


def build_recommendations(resume_text: str, missing_skills: list[str]) -> list[str]:
    tips = []
    word_count = len(resume_text.split())
    if word_count < 180:
        tips.append("Expand resume content with concrete technical responsibilities and outcomes (currently under 180 words).")
    if not re.search(r"\b(project|projects)\b", resume_text, re.IGNORECASE):
        tips.append("Add a dedicated Projects section detailing architecture, tools used, and measurable results.")
    if not re.search(r"\b(github|linkedin)\b", resume_text, re.IGNORECASE):
        tips.append("Include links to your GitHub profile and LinkedIn so reviewers can verify code and work history.")
    if not re.search(r"\d+%|\$\d+|\b\d+\s*(users|requests|ms|hours|days)\b", resume_text, re.IGNORECASE):
        tips.append("Quantify impact with concrete metrics such as latency reductions, accuracy gains, or user volume.")
    if missing_skills:
        top_missing = ", ".join(missing_skills[:6])
        tips.append(f"Address missing job description keywords where applicable: {top_missing}.")
    if not tips:
        tips.append("Resume covers the core structural checks and target skill keywords detected in the job description.")
    return tips


with st.sidebar:
    st.subheader("Analysis Scope")
    st.write(
        "Evaluates a candidate PDF resume against a target job description using "
        "deterministic skill extraction and structural completeness checks."
    )
    st.divider()
    st.caption("Tracked Skills Dictionary")
    st.write(f"{len(SKILLS)} technical and data engineering competencies indexed.")
    st.info("Match scores are deterministic keyword estimates and do not replace human review.")

st.markdown(
    """
    <div class="page-header">
        <div class="page-kicker">Talent Screening Workspace</div>
        <h1 class="page-title">AI Resume Analyzer</h1>
        <p class="page-subtitle">Compare a candidate resume PDF against a target job description with structured skill gap reporting.</p>
    </div>
    """,
    unsafe_allow_html=True,
)

col_left, col_right = st.columns([1, 1], gap="large")

resume_text = ""
with col_left:
    st.subheader("1. Candidate Resume")
    uploaded = st.file_uploader("Upload Resume (PDF)", type=["pdf"])
    if uploaded is not None:
        try:
            resume_text = extract_pdf_text(uploaded)
            if resume_text.strip():
                st.success(f"Extracted {len(resume_text.split())} words from {uploaded.name}.")
                with st.expander("Preview Extracted Text", expanded=False):
                    st.text(resume_text[:3000])
            else:
                st.warning("No readable text was found in this PDF.")
        except Exception as exc:
            st.error(f"Could not read the PDF: {exc}")

with col_right:
    st.subheader("2. Target Job Description")
    jd_text = st.text_area(
        "Paste Job Description",
        height=230,
        placeholder="Paste the full role requirements, responsibilities, and preferred technical stack...",
    )

run_clicked = st.button("Analyze Resume", type="primary", use_container_width=True)

if run_clicked:
    if not resume_text.strip():
        st.warning("Please upload a readable PDF resume before running analysis.")
    elif not jd_text.strip():
        st.warning("Please paste a target job description before running analysis.")
    else:
        matched, missing, score = analyze_resume(resume_text, jd_text)
        tips = build_recommendations(resume_text, missing)

        st.divider()
        st.subheader("Analysis Results")

        m1, m2, m3 = st.columns(3, gap="medium")
        with m1:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">Match Score</div><div class="kpi-value kpi-accent">{score}%</div></div>',
                unsafe_allow_html=True,
            )
        with m2:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">Matched Skills</div><div class="kpi-value">{len(matched)}</div></div>',
                unsafe_allow_html=True,
            )
        with m3:
            st.markdown(
                f'<div class="kpi-card"><div class="kpi-label">Missing Skills</div><div class="kpi-value">{len(missing)}</div></div>',
                unsafe_allow_html=True,
            )

        s1, s2 = st.columns(2, gap="large")
        with s1:
            tags_html = "".join(f'<span class="skill-tag-match">{s}</span>' for s in matched) or "<span style='color:#6B7280;font-size:0.88rem;'>No exact skill tags matched.</span>"
            st.markdown(
                f'<div class="panel-box"><div class="panel-heading">Matched Skills</div><div class="tag-row">{tags_html}</div></div>',
                unsafe_allow_html=True,
            )
        with s2:
            miss_html = "".join(f'<span class="skill-tag-miss">{s}</span>' for s in missing) or "<span style='color:#6B7280;font-size:0.88rem;'>No missing target skills detected.</span>"
            st.markdown(
                f'<div class="panel-box"><div class="panel-heading">Missing Skills</div><div class="tag-row">{miss_html}</div></div>',
                unsafe_allow_html=True,
            )

        st.markdown('<div class="panel-box"><div class="panel-heading">Actionable Recommendations</div>', unsafe_allow_html=True)
        for tip in tips:
            st.markdown(f'<div class="rec-item">{tip}</div>', unsafe_allow_html=True)
        st.markdown("</div>", unsafe_allow_html=True)
