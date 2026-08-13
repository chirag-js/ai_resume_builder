import os
from typing import List, Tuple

import numpy as np
import streamlit as st
from dotenv import load_dotenv
from google import genai
from sentence_transformers import SentenceTransformer

from resume_parser import extract_text
from text_cleaner import clean_text, word_count
from skill_extractor import load_skill_dictionary, extract_skills, flatten_skills
from job_matcher import load_job_roles, rank_job_roles, top_roles
from roadmap_generator import generate_roadmap

load_dotenv()

st.set_page_config(page_title="AI Resume Analyzer", page_icon="📄", layout="wide")


@st.cache_resource
def load_embedding_model() -> SentenceTransformer:
    """Load the local embedding model only once."""
    return SentenceTransformer("all-MiniLM-L6-v2")


def chunk_text(text: str, chunk_size: int = 700, overlap: int = 120) -> List[str]:
    """Split text into overlapping word chunks for retrieval."""
    words = text.split()
    chunks: List[str] = []
    start = 0

    while start < len(words):
        end = min(start + chunk_size, len(words))
        chunks.append(" ".join(words[start:end]))
        if end == len(words):
            break
        start = end - overlap

    return chunks


def retrieve_chunks(
    chunks: List[str], query: str, model: SentenceTransformer, top_k: int = 4
) -> Tuple[List[str], float]:
    """Embed chunks and retrieve the chunks most relevant to the job description."""
    chunk_embeddings = model.encode(chunks, normalize_embeddings=True)
    query_embedding = model.encode([query], normalize_embeddings=True)[0]

    scores = chunk_embeddings @ query_embedding
    top_indices = np.argsort(scores)[::-1][:top_k]
    retrieved = [chunks[index] for index in top_indices]
    best_score = float(scores[top_indices[0]]) if len(top_indices) else 0.0
    return retrieved, best_score


def score_to_percentage(similarity: float) -> int:
    normalized = max(0.0, min(1.0, (similarity + 1) / 2))
    return round(normalized * 100)


def analyze_with_gemini(job_description: str, context: str, api_key: str, model_name: str) -> str:
    client = genai.Client(api_key=api_key)

    prompt = f"""
You are a fair and practical resume screening assistant.
Use only the retrieved resume context given below. Do not invent qualifications.

JOB DESCRIPTION:
{job_description}

RETRIEVED RESUME CONTEXT:
{context}

Return the analysis in this exact structure:
## Overall Assessment
A short paragraph explaining the candidate's suitability.

## Matching Skills
- List skills or experience clearly supported by the resume.

## Missing or Weak Areas
- List important job requirements that are missing or insufficiently demonstrated.

## Resume Improvements
- Give specific improvements the candidate can make without fabricating experience.

## Interview Questions
1. Give five relevant interview questions based on the resume and job description.

Important: Do not use age, gender, nationality, photo, marital status, religion, disability, or other protected personal information in the assessment.
"""

    response = client.models.generate_content(model=model_name, contents=prompt)
    return response.text or "No response was returned by the model."


st.title("📄 AI Resume Analyzer and Job Recommendation System")
st.caption(
    "Upload a resume, optionally paste a job description, see your top matching roles, "
    "skill gaps, a learning roadmap, and a grounded AI analysis."
)

with st.sidebar:
    st.header("Settings")
    api_key = st.text_input(
        "Gemini API key",
        value=os.getenv("GEMINI_API_KEY", ""),
        type="password",
        help="You may also store it in a .env file.",
    )
    model_name = st.text_input(
        "Gemini model",
        value="gemini-flash-latest",
        help="Rolling alias for the latest Gemini Flash model.",
    )
    top_k = st.slider("Retrieved chunks (for AI analysis)", min_value=2, max_value=8, value=4)
    st.info("Skill extraction and role matching run locally. Gemini is used only for the final written analysis.")

resume_file = st.file_uploader("Upload resume", type=["pdf", "docx", "txt"])
job_description = st.text_area(
    "Paste a job description (optional, enables the detailed AI analysis)",
    height=180,
    placeholder="Example: We are hiring a Python developer with Flask, SQL, REST API, Git, and cloud deployment experience...",
)

if st.button("Analyze Resume", type="primary", use_container_width=True):
    if resume_file is None:
        st.error("Please upload a resume.")
        st.stop()

    try:
        with st.spinner("Reading the resume..."):
            raw_text = extract_text(resume_file)
            resume_text = clean_text(raw_text)

        if word_count(resume_text) < 20:
            st.error("Very little text was extracted. The PDF may be scanned. Try a DOCX or text-based PDF.")
            st.stop()

        # --- Module 3: Skill Extraction ---
        skill_dictionary = load_skill_dictionary("data/skill_dictionary.csv")
        skills_by_category = extract_skills(resume_text, skill_dictionary)
        resume_skills = flatten_skills(skills_by_category)

        st.subheader("Extracted Skills")
        if skills_by_category:
            cols = st.columns(len(skills_by_category))
            for col, (category, skills) in zip(cols, skills_by_category.items()):
                with col:
                    st.markdown(f"**{category.title()}**")
                    for skill in skills:
                        st.write(f"- {skill}")
        else:
            st.warning("No skills from the dictionary were detected in this resume.")

        # --- Module 4 & 5: Job Role Dataset + Matching and Recommendation ---
        job_roles = load_job_roles("data/job_roles.csv")
        ranked_roles = rank_job_roles(resume_skills, job_roles)
        best_roles = top_roles(ranked_roles, top_n=3)

        st.subheader("Recommended Roles")
        role_cols = st.columns(3)
        for col, role in zip(role_cols, best_roles):
            with col:
                st.metric(role["role"], f"{role['score']}%")

        # --- Module 6: Skill-Gap Analysis + Learning Roadmap ---
        st.subheader("Skill-Gap Analysis")
        role_names = [role["role"] for role in ranked_roles]
        selected_role_name = st.selectbox("Select a target role for a detailed gap analysis", role_names)
        selected_role = next(role for role in ranked_roles if role["role"] == selected_role_name)

        gap_col1, gap_col2 = st.columns(2)
        with gap_col1:
            st.markdown("**Skills Found**")
            for skill in selected_role["matched_skills"]:
                st.write(f"✅ {skill}")
        with gap_col2:
            st.markdown("**Missing Skills**")
            for skill in selected_role["missing_skills"]:
                st.write(f"❌ {skill}")

        st.subheader("Suggested Learning Roadmap")
        roadmap = generate_roadmap(selected_role["missing_skills"])
        for line in roadmap:
            st.write(line)

        # --- Optional: RAG-based Gemini analysis against a pasted job description ---
        if job_description.strip():
            st.divider()
            st.subheader("AI Analysis Against Pasted Job Description")

            chunks = chunk_text(resume_text)
            embedding_model = load_embedding_model()

            with st.spinner("Finding the most relevant resume sections..."):
                retrieved_chunks, best_similarity = retrieve_chunks(
                    chunks, job_description, embedding_model, top_k=top_k
                )

            match_score = score_to_percentage(best_similarity)

            col1, col2, col3 = st.columns(3)
            col1.metric("Resume chunks", len(chunks))
            col2.metric("Retrieved chunks", len(retrieved_chunks))
            col3.metric("Semantic match", f"{match_score}%")

            st.progress(match_score / 100)
            st.caption("This semantic score is an educational indicator, not a hiring decision.")

            context = "\n\n--- RETRIEVED SECTION ---\n".join(retrieved_chunks)

            if api_key:
                with st.spinner("Generating grounded feedback..."):
                    analysis = analyze_with_gemini(
                        job_description=job_description,
                        context=context,
                        api_key=api_key,
                        model_name=model_name,
                    )
                st.markdown(analysis)
            else:
                st.warning("Add a Gemini API key to generate the final AI analysis. Retrieval results are shown below.")

            with st.expander("View retrieved resume evidence"):
                for index, chunk in enumerate(retrieved_chunks, start=1):
                    st.markdown(f"**Evidence {index}**")
                    st.write(chunk)
                    st.divider()

        with st.expander("View extracted resume text"):
            st.write(resume_text)

    except Exception as error:
        st.error(f"Analysis failed: {error}")
        st.exception(error)