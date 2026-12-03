# NovaChat — Flask + OpenRouter

A local, single-user AI chat application with a responsive interface, streaming answers, model selection, and SQLite conversation history.

## Requirements
- Python 3.10+
- An OpenRouter API key: https://openrouter.ai/keys

## Windows installation

```powershell
cd novachat
py -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
copy .env.example .env
```

Open `.env` and replace `your_openrouter_api_key_here` with your OpenRouter key.

Then run:

```powershell
python app.py
```

Open http://127.0.0.1:5000

## macOS / Linux

```bash
cd novachat
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
# Add your key to .env
python app.py
```

## Notes
- Your API key stays on the Flask server and is never sent to browser JavaScript.
- Chats are stored in `novachat.db` in the project directory.
- The model list is loaded from OpenRouter. `openrouter/auto` is the initial fallback.
- Model availability, pricing, context length, and rate limits depend on OpenRouter and the selected provider/model.
- This starter is designed for local, single-user use. Before public deployment, add user authentication, CSRF protection, rate limiting, secure session handling, HTTPS, and per-user data isolation.
- Do not commit `.env` or publish your API key. Set a spending limit for the key in OpenRouter.
