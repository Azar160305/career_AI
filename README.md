# AI Resume & Career Assistant

A local-first Streamlit portfolio application that extracts text from PDF resumes, highlights skills and profile details, suggests career directions and learning areas, and offers a resume-grounded chat experience.

## Features

- PDF text extraction with a friendly message for scanned/image-only files.
- Lightweight, explainable parsing for contact details, education, skills, projects, certifications and experience.
- Skill dictionary covering programming, data science, analytics, web, databases and AI.
- Role-fit scores based on skill overlap, plus practical learning suggestions.
- Resume Q&A using an optional OpenAI-compatible chat completion API. Without a key, a local rule-based guide responds to common questions.
- SQLite history saved beside the app. Resume text is included in the local history so past analyses can be reopened.

## Run locally

Python 3.11 or newer is recommended.

```powershell
py -3.11 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
streamlit run app.py
```

Add your API key to `.env` to enable the hosted LLM. Keep `.env` private; it is ignored by Git. The app does not display or store the API key. No key is needed to explore the local fallback.

## Notes

Resume parsing and role-fit scores are heuristic portfolio features, not a validated hiring assessment. PDFs need selectable text; scanned documents need OCR before upload. The local SQLite database contains uploaded resume-derived text and should be treated as personal data. Delete `resume_history.db` to clear all history.
