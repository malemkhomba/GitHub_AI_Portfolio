import hmac
import os

import requests
from flask import Flask, jsonify, redirect, render_template, request, session, url_for

from agents.agent_factory import create_agents


app = Flask(__name__)
app.config.update(
    SECRET_KEY=os.getenv("SECRET_KEY"),
    SESSION_COOKIE_HTTPONLY=True,
    SESSION_COOKIE_SAMESITE="Lax",
    SESSION_COOKIE_SECURE=os.getenv("COOKIE_SECURE", "false").lower() == "true",
    MAX_CONTENT_LENGTH=16 * 1024,
)

AGENTS = {agent.name: agent for agent in create_agents()}


@app.get("/")
def home():
    return render_template(
        "index.html",
        agents=AGENTS.values(),
        authenticated=session.get("authenticated", False),
    )


@app.post("/login")
def login():
    password = os.getenv("APP_PASSWORD")
    secret_key = app.config.get("SECRET_KEY")
    if not password or not secret_key:
        return jsonify(error="The app is not fully configured. Set APP_PASSWORD and SECRET_KEY."), 503

    data = request.get_json(silent=True)
    submitted_password = data.get("password") if isinstance(data, dict) else None
    if not isinstance(submitted_password, str) or not hmac.compare_digest(submitted_password, password):
        return jsonify(error="Incorrect password."), 401

    session.clear()
    session["authenticated"] = True
    return jsonify(ok=True)


@app.post("/logout")
def logout():
    session.clear()
    return redirect(url_for("home"))


@app.post("/api/chat")
def chat():
    if not session.get("authenticated"):
        return jsonify(error="Please sign in to use the agents."), 401

    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return jsonify(error="Send a JSON object containing agent and message."), 400

    agent_name = data.get("agent")
    prompt = data.get("message")
    if not isinstance(agent_name, str) or agent_name not in AGENTS:
        return jsonify(error="Choose one of the available agents."), 400
    if not isinstance(prompt, str) or not prompt.strip():
        return jsonify(error="Enter a message first."), 400
    if len(prompt) > 4000:
        return jsonify(error="Messages must be 4,000 characters or fewer."), 400

    api_key = os.getenv("AI_API_KEY")
    model = os.getenv("AI_MODEL")
    base_url = os.getenv("AI_BASE_URL", "https://api.openai.com/v1").rstrip("/")
    if not api_key or not model:
        return jsonify(error="The AI provider is not configured. Set AI_API_KEY and AI_MODEL."), 503

    agent = AGENTS[agent_name]
    try:
        response = requests.post(
            f"{base_url}/chat/completions",
            headers={"Authorization": f"Bearer {api_key}"},
            json={
                "model": model,
                "messages": [
                    {"role": "system", "content": f"You are {agent.name}. {agent.persona}"},
                    {"role": "user", "content": prompt.strip()},
                ],
            },
            timeout=45,
        )
        response.raise_for_status()
    except requests.exceptions.Timeout:
        return jsonify(error="The AI provider timed out. Please try again."), 504
    except requests.exceptions.RequestException:
        return jsonify(error="The AI provider request failed. Check its configuration and try again."), 502

    try:
        result = response.json()
    except ValueError:
        return jsonify(error="The AI provider returned an invalid response."), 502

    choices = result.get("choices") if isinstance(result, dict) else None
    first_choice = choices[0] if isinstance(choices, list) and choices else None
    message = first_choice.get("message") if isinstance(first_choice, dict) else None
    answer = message.get("content") if isinstance(message, dict) else None
    if not isinstance(answer, str) or not answer.strip():
        return jsonify(error="The AI provider response did not contain a message."), 502

    return jsonify(reply=answer.strip())


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.getenv("PORT", "5000")))
