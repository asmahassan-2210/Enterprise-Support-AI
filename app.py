import os
from dotenv import load_dotenv
from pathlib import Path
from flask import Flask, jsonify, request, send_from_directory
from groq import Groq

load_dotenv()

BASE_DIR = Path(__file__).resolve().parent
STATIC_DIR = BASE_DIR / "static"

app = Flask(__name__, static_folder=str(STATIC_DIR), static_url_path="/static")
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = (
    "You are Acme Support AI, an enterprise customer support assistant. "
    "Provide clear, concise, and helpful answers."
)

# Note: Vercel serverless functions are stateless across cold starts
chat_history = []


@app.route("/", methods=["GET"])
def index():
    return send_from_directory("static", "index.html")


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    user_message = (data.get("message") or "").strip()
    if not user_message:
        return jsonify({"error": "Message is required"}), 400
    # Call Groq here and return jsonify({"reply": reply_text}), 200

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    messages.extend(chat_history[-10:])
    messages.append({"role": "user", "content": user_message})

    try:
        completion = client.chat.completions.create(
            model="openai/gpt-oss-120b",
            messages=messages,
            temperature=0.4,
        )
        reply_text = completion.choices[0].message.content
    except Exception as e:
        return jsonify({"error": f"Groq API error: {str(e)}"}), 500

    chat_history.append({"role": "user", "content": user_message})
    chat_history.append({"role": "assistant", "content": reply_text})

    return jsonify({"reply": reply_text, "history": chat_history}), 200