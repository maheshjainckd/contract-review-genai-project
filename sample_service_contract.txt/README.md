# AI Contract Review & Risk Highlighting Tool

A GenAI project: an interactive portal where back-office users
upload contracts (PDF/DOCX/TXT) and receive AI-generated summaries, key
clauses, obligations, key dates and color-coded risk highlights.

## Tech Stack
- Python, Streamlit (UI)
- pypdf + python-docx (text extraction)
- Groq API with openai/gpt-oss-120b (free-tier LLM, JSON mode)

## How it works
Upload → extract text → prompt template → LLM returns structured JSON →
UI renders summary, risks, clauses, dates → metrics dashboard →
user feedback saved to feedback.json.

## Setup
1. `python -m venv venv` and activate it
2. `pip install -r requirements.txt`
3. Create `.env` with `GROQ_API_KEY=your_key`
4. `streamlit run app.py`
