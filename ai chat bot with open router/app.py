import os, json, sqlite3, uuid
from datetime import datetime
from flask import Flask, render_template, request, jsonify, Response, stream_with_context
from dotenv import load_dotenv
import requests

load_dotenv()
app = Flask(__name__)
app.config["SECRET_KEY"] = os.getenv("FLASK_SECRET_KEY", "change-this-local-secret")
DB_PATH = os.getenv("DATABASE_PATH", "novachat.db")
OPENROUTER_URL = "https://openrouter.ai/api/v1"

def db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

def init_db():
    with db() as conn:
        conn.execute("""CREATE TABLE IF NOT EXISTS chats (
            id TEXT PRIMARY KEY, title TEXT NOT NULL, model TEXT NOT NULL,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL)""")
        conn.execute("""CREATE TABLE IF NOT EXISTS messages (
            id INTEGER PRIMARY KEY AUTOINCREMENT, chat_id TEXT NOT NULL,
            role TEXT NOT NULL, content TEXT NOT NULL, created_at TEXT NOT NULL,
            FOREIGN KEY(chat_id) REFERENCES chats(id))""")

def now():
    return datetime.utcnow().isoformat(timespec="seconds") + "Z"

@app.get("/")
def home():
    return render_template("index.html")

@app.get("/api/models")
def models():
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        return jsonify({"models": [], "error": "Add OPENROUTER_API_KEY to your .env file."}), 200
    try:
        r = requests.get(OPENROUTER_URL + "/models", headers={"Authorization": f"Bearer {key}"}, timeout=20)
        r.raise_for_status()
        items = r.json().get("data", [])
        result = [{"id": m.get("id"), "name": m.get("name") or m.get("id")} for m in items]
        return jsonify({"models": result})
    except requests.RequestException as e:
        return jsonify({"models": [], "error": f"Could not load models: {e}"}), 502

@app.get("/api/chats")
def list_chats():
    with db() as conn:
        rows = conn.execute("SELECT * FROM chats ORDER BY updated_at DESC").fetchall()
    return jsonify([dict(r) for r in rows])

@app.post("/api/chats")
def create_chat():
    data = request.get_json(silent=True) or {}
    chat_id = str(uuid.uuid4())
    model = (data.get("model") or "openrouter/auto")[:200]
    stamp = now()
    with db() as conn:
        conn.execute("INSERT INTO chats VALUES (?, ?, ?, ?, ?)",
                     (chat_id, "New chat", model, stamp, stamp))
    return jsonify({"id": chat_id, "title": "New chat", "model": model})

@app.get("/api/chats/<chat_id>")
def get_chat(chat_id):
    with db() as conn:
        chat = conn.execute("SELECT * FROM chats WHERE id=?", (chat_id,)).fetchone()
        if not chat:
            return jsonify({"error": "Chat not found"}), 404
        messages = conn.execute(
            "SELECT role, content, created_at FROM messages WHERE chat_id=? ORDER BY id",
            (chat_id,)).fetchall()
    return jsonify({"chat": dict(chat), "messages": [dict(m) for m in messages]})

@app.patch("/api/chats/<chat_id>")
def rename_chat(chat_id):
    title = (request.get_json(silent=True) or {}).get("title", "").strip()[:100]
    if not title:
        return jsonify({"error": "Title cannot be empty"}), 400
    with db() as conn:
        cur = conn.execute("UPDATE chats SET title=?, updated_at=? WHERE id=?", (title, now(), chat_id))
        if not cur.rowcount:
            return jsonify({"error": "Chat not found"}), 404
    return jsonify({"ok": True})

@app.delete("/api/chats/<chat_id>")
def delete_chat(chat_id):
    with db() as conn:
        conn.execute("DELETE FROM messages WHERE chat_id=?", (chat_id,))
        conn.execute("DELETE FROM chats WHERE id=?", (chat_id,))
    return jsonify({"ok": True})

@app.post("/api/chat")
def chat():
    key = os.getenv("OPENROUTER_API_KEY")
    if not key:
        return jsonify({"error": "OpenRouter API key is missing. Add it to .env and restart the app."}), 400
    data = request.get_json(silent=True) or {}
    chat_id = data.get("chat_id")
    prompt = (data.get("message") or "").strip()
    model = (data.get("model") or "openrouter/auto").strip()
    system_prompt = (data.get("system_prompt") or "You are a helpful, accurate AI assistant.").strip()
    if not chat_id or not prompt:
        return jsonify({"error": "A chat and a message are required."}), 400

    with db() as conn:
        chat_row = conn.execute("SELECT id FROM chats WHERE id=?", (chat_id,)).fetchone()
        if not chat_row:
            return jsonify({"error": "Chat not found"}), 404
        history = conn.execute(
            "SELECT role, content FROM messages WHERE chat_id=? ORDER BY id DESC LIMIT 30",
            (chat_id,)).fetchall()
        history = list(reversed(history))
        is_first = len(history) == 0
        conn.execute("INSERT INTO messages(chat_id,role,content,created_at) VALUES(?,?,?,?)",
                     (chat_id, "user", prompt, now()))
        conn.execute("UPDATE chats SET model=?, updated_at=? WHERE id=?", (model, now(), chat_id))
        if is_first:
            title = prompt[:48] + ("…" if len(prompt) > 48 else "")
            conn.execute("UPDATE chats SET title=? WHERE id=?", (title, chat_id))

    messages = [{"role": "system", "content": system_prompt}]
    messages.extend({"role": r["role"], "content": r["content"]} for r in history)
    messages.append({"role": "user", "content": prompt})

    def generate():
        full_answer = []
        payload = {"model": model, "messages": messages, "stream": True,
                   "temperature": 0.7}
        headers = {"Authorization": f"Bearer {key}", "Content-Type": "application/json",
                   "HTTP-Referer": "http://localhost:5000", "X-OpenRouter-Title": "NovaChat"}
        try:
            with requests.post(OPENROUTER_URL + "/chat/completions", headers=headers,
                               json=payload, stream=True, timeout=(15, 300)) as upstream:
                if upstream.status_code != 200:
                    try:
                        detail = upstream.json().get("error", {}).get("message", upstream.text)
                    except Exception:
                        detail = upstream.text
                    yield "data: " + json.dumps({"error": f"OpenRouter error ({upstream.status_code}): {detail}"}) + "\n\n"
                    return
                for line in upstream.iter_lines(decode_unicode=True):
                    if not line or not line.startswith("data:"):
                        continue
                    raw = line[5:].strip()
                    if raw == "[DONE]":
                        break
                    try:
                        packet = json.loads(raw)
                        delta = packet["choices"][0].get("delta", {}).get("content")
                        if delta:
                            full_answer.append(delta)
                            yield "data: " + json.dumps({"token": delta}) + "\n\n"
                    except (ValueError, KeyError, IndexError, TypeError):
                        continue
            answer = "".join(full_answer)
            if answer:
                with db() as conn:
                    conn.execute("INSERT INTO messages(chat_id,role,content,created_at) VALUES(?,?,?,?)",
                                 (chat_id, "assistant", answer, now()))
                    conn.execute("UPDATE chats SET updated_at=? WHERE id=?", (now(), chat_id))
            yield "data: " + json.dumps({"done": True}) + "\n\n"
        except requests.RequestException as e:
            yield "data: " + json.dumps({"error": f"Connection error: {e}"}) + "\n\n"

    return Response(stream_with_context(generate()), mimetype="text/event-stream",
                    headers={"Cache-Control": "no-cache", "X-Accel-Buffering": "no"})

if __name__ == "__main__":
    init_db()
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", 5000)), debug=os.getenv("FLASK_DEBUG") == "1")
