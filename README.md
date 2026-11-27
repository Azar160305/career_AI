# CareerAI

**Your AI-Powered Career Assistant** — a local Streamlit app for resume insights, career matching, skill gaps, interview practice, and a personalized learning roadmap.

## Run locally

Use Python 3.11. From this folder:

```bash
python -m venv .venv
# Windows PowerShell: .venv\Scripts\Activate.ps1
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set `OPENAI_API_KEY` to enable live LLM chat and generated interview answers. Resume parsing, analysis, career matching, interview question selection, roadmap, and history work without an API key.

```bash
streamlit run app.py
```

The app stores analysis records in a local SQLite database (`careerai.db`). Uploaded PDF content is processed in memory; the database stores the resume filename, score, extracted insight summary, and skills.

## Features

- PDF text extraction with clear errors for invalid or empty files.
- Contact, education, experience, project, certification, and skill extraction.
- Explainable resume score and role matching based on TF-IDF similarity and skill coverage.
- Strong, developing, and recommended skills, plus a role-oriented learning roadmap.
- Context-aware AI chat powered by the OpenAI API when configured.
- Interview practice, analysis history, and light/dark theme setting.

Career matches and scores are estimates to support exploration, not hiring or career guarantees.
