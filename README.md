# Acme Enterprise Support AI Assistant

An AI-powered customer support web application built with **FastAPI**, **Groq API** (`openai-gpt-oss/120b`), **SQLite** persistent memory, and a **HTML/CSS/JavaScript** enterprise workspace UI.

## Screenshot

![Acme Enterprise Support AI Interface](assets/screenshot.png)

## Features

- **AI Chat System:** Handles customer support queries and generates fast, structured responses using Groq (`openai-gpt-oss/120b`).
- **Persistent Conversation & Customer Memory:** Stores chat history and extracted customer facts (such as account details, issues, or preferences) in SQLite (`support_memory.db`) across server restarts, with a `GET /api/memory/{session_id}` endpoint and `New Session` reset support.
- **Enterprise Support Persona:** Configured with a dedicated system prompt focused on polite, accurate assistance and smooth human specialist escalation.
- **Error Handling & Security:** Validates empty inputs, handles missing API keys and Groq API errors gracefully, and loads secrets from `.env` while keeping `.env.example` in version control.
- **Workspace UI:** Includes quick-action topic chips, response latency tracking, human escalation shortcut, and one-click transcript export.

## Project Structure

```text
enterprise-support-ai/
├── assets/
│   └── screenshot.png
├── static/
│   ├── index.html
│   ├── script.js
│   └── style.css
├── .env
├── .env.example
├── .gitignore
├── app.py
├── README.md
└── requirements.txt

Setup & Installation
Create and activate a virtual environment:

Bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
Install dependencies:

Bash
pip install -r requirements.txt
Configure environment variables:

Bash
cp .env.example .env
Edit .env and add your Groq API key and model:

Code snippet
GROQ_API_KEY=your_groq_api_key_here
GROQ_MODEL=openai-gpt-oss/120b
Run the application:

Bash
uvicorn app:app --reload
Open http://127.0.0.1:8000 in your browser.