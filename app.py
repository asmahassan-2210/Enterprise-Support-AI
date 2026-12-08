import json
import os
import sqlite3
from typing import Dict, List
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pydantic import BaseModel
from dotenv import load_dotenv
from groq import Groq, GroqError

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai-gpt-oss/120b")
DB_PATH = os.getenv("MEMORY_DB_PATH", "support_memory.db")

app = FastAPI(title="Enterprise Customer Support AI")
client = Groq(api_key=GROQ_API_KEY) if GROQ_API_KEY else None

BASE_SYSTEM_PROMPT = (
    "You are an Enterprise Customer Support Assistant for Acme Corp. "
    "Your goal is to help customers politely, concisely, and accurately. "
    "Maintain a professional, empathetic, and solution-oriented tone. "
    "If you do not know the answer to a specific account or billing issue, "
    "politely offer to escalate the ticket to a human specialist."
)

MAX_HISTORY_MESSAGES = 20


# --- SQLite Memory Storage ---
def init_db():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("""
        CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            session_id TEXT NOT NULL,
            role TEXT NOT NULL,
            content TEXT NOT NULL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    """)
    cur.execute("""
        CREATE TABLE IF NOT EXISTS customer_memory (
            session_id TEXT PRIMARY KEY,
            facts_json TEXT NOT NULL DEFAULT '{}'
        )
    """)
    conn.commit()
    conn.close()


def get_history(session_id: str) -> List[Dict[str, str]]:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "SELECT role, content FROM messages WHERE session_id = ? ORDER BY id DESC LIMIT ?",
        (session_id, MAX_HISTORY_MESSAGES),
    )
    rows = cur.fetchall()
    conn.close()
    rows.reverse()
    return [{"role": r, "content": c} for r, c in rows]


def save_message(session_id: str, role: str, content: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO messages (session_id, role, content) VALUES (?, ?, ?)",
        (session_id, role, content),
    )
    conn.commit()
    conn.close()


def clear_history(session_id: str):
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("DELETE FROM messages WHERE session_id = ?", (session_id,))
    conn.commit()
    conn.close()


def get_customer_facts(session_id: str) -> dict:
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()
    cur.execute("SELECT facts_json FROM customer_memory WHERE session_id = ?", (session_id,))
    row = cur.fetchone()
    conn.close()
    return json.loads(row[0]) if row else {}


def update_customer_facts(session_id: str, user_msg: str, assistant_msg: str):
    """Extract key customer facts (e.g., name, company, plan, issue) using the LLM."""
    if not client:
        return
    existing = get_customer_facts(session_id)
    extraction_prompt = [
        {
            "role": "system",
            "content": (
                "Extract key customer facts from the exchange into a concise JSON object "
                "(e.g., name, company, account_id, plan, issue, preferred_contact). "
                "Merge with existing facts and omit unknowns. Return ONLY valid JSON."
            ),
        },
        {
            "role": "user",
            "content": f"Existing facts: {json.dumps(existing)}\nUser: {user_msg}\nAssistant: {assistant_msg}",
        },
    ]
    try:
        res = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=extraction_prompt,
            temperature=0.1,
            max_tokens=200,
        )
        raw = res.choices[0].message.content.strip()
        # Strip markdown fences if present
        if raw.startswith("```"):
            raw = raw.strip("`").removeprefix("json").strip()
        parsed = json.loads(raw)
        if isinstance(parsed, dict):
            merged = {**existing, **parsed}
            conn = sqlite3.connect(DB_PATH)
            cur = conn.cursor()
            cur.execute(
                """
                INSERT INTO customer_memory (session_id, facts_json)
                VALUES (?, ?)
                ON CONFLICT(session_id) DO UPDATE SET facts_json = excluded.facts_json
                """,
                (session_id, json.dumps(merged)),
            )
            conn.commit()
            conn.close()
    except Exception:
        # Never break the main chat flow if fact extraction fails
        pass


init_db()


class ChatRequest(BaseModel):
    session_id: str
    message: str


class ResetRequest(BaseModel):
    session_id: str


@app.post("/api/chat")
async def chat(request: ChatRequest):
    if not client or not GROQ_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="Server configuration error: GROQ_API_KEY is missing.",
        )

    user_message = request.message.strip()
    if not user_message:
        raise HTTPException(status_code=400, detail="Message cannot be empty.")

    session_id = request.session_id.strip() or "default_session"

    # Build dynamic system prompt with remembered customer facts
    facts = get_customer_facts(session_id)
    system_content = BASE_SYSTEM_PROMPT
    if facts:
        system_content += f"\n\nKnown customer context for this session: {json.dumps(facts)}"

    history = get_history(session_id)
    messages_payload = (
        [{"role": "system", "content": system_content}]
        + history
        + [{"role": "user", "content": user_message}]
    )

    try:
        completion = client.chat.completions.create(
            model=GROQ_MODEL,
            messages=messages_payload,
            temperature=0.4,
            max_tokens=512,
        )
        ai_reply = completion.choices[0].message.content

        save_message(session_id, "user", user_message)
        save_message(session_id, "assistant", ai_reply)
        update_customer_facts(session_id, user_message, ai_reply)

        return {
            "reply": ai_reply,
            "session_id": session_id,
            "memory": get_customer_facts(session_id),
        }

    except GroqError as e:
        raise HTTPException(status_code=502, detail=f"AI Service Error: {str(e)}")
    except Exception:
        raise HTTPException(status_code=500, detail="An unexpected internal server error occurred.")


@app.get("/api/memory/{session_id}")
async def read_memory(session_id: str):
    return {
        "session_id": session_id,
        "facts": get_customer_facts(session_id),
        "history": get_history(session_id),
    }


@app.post("/api/reset")
async def reset_chat(request: ResetRequest):
    session_id = request.session_id.strip()
    if session_id:
        clear_history(session_id)
    return {"status": "success", "message": "Conversation history cleared."}


app.mount("/static", StaticFiles(directory="static"), name="static")


@app.get("/")
async def serve_frontend():
    return FileResponse("static/index.html")