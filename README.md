# AI Resume Analyzer and Job Recommendation System

An NLP-based Streamlit application that helps students understand how well
their resume matches selected job roles. It provides a match score, lists
missing skills, and generates a simple learning roadmap.

## Project structure

```text
ai_resume_analyzer/
├── app.py                   # Streamlit dashboard (entry point)
├── resume_parser.py         # PDF / DOCX / TXT text extraction
├── text_cleaner.py          # Text cleaning and normalization
├── skill_extractor.py       # Skill dictionary matching
├── job_matcher.py           # Role ranking and matching
├── roadmap_generator.py     # Rule-based learning roadmap
├── requirements.txt
├── README.md
├── .env / .env.example
├── .gitignore
├── data/
│   ├── job_roles.csv
│   └── skill_dictionary.csv
├── sample_resumes/
│   └── sample_resume.txt
├── reports/
└── tests/
    └── test_cases.csv
```

## Setup in VS Code

1. Open the project folder:
   ```powershell
   cd path\to\ai_resume_analyzer
   ```
2. Create and activate a virtual environment:
   ```powershell
   python -m venv venv
   venv\Scripts\activate
   ```
3. Install dependencies:
   ```powershell
   python -m pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env` and add your Gemini API key:
   ```env
   GEMINI_API_KEY=your_real_api_key
   ```
5. Run the app:
   ```powershell
   python -m streamlit run app.py
   ```

## What the app does

1. Upload a resume (PDF, DOCX, or TXT).
2. Extracts and cleans the resume text.
3. Detects skills using a controlled skill dictionary, grouped by category.
4. Ranks the resume against a set of job roles (`data/job_roles.csv`) and
   shows the top 3 recommended roles.
5. For a selected target role, shows matched vs. missing skills and a
   week-by-week learning roadmap.
6. Optionally, paste a specific job description to get a retrieval-augmented
   (RAG) semantic match score and a grounded Gemini-generated analysis,
   including matching skills, gaps, resume improvements, and interview
   questions.

## Responsible AI notes

- This tool is for guidance only, not automatic hiring or rejection.
- It does not use age, gender, nationality, photo, marital status,
  religion, or disability in any scoring.
- Match scores are estimates, not recruiter decisions.
- Uploaded resumes are processed in memory and not stored permanently.