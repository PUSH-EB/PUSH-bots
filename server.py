from flask import Flask, request, jsonify
import requests
import os

app = Flask(__name__)

API_KEY = os.getenv("API_KEY")
AGENT_HELGA_ID = os.getenv("AGENT_HELGA_ID")
AGENT_BERTA_ID = os.getenv("AGENT_BERTA_ID")
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN")
TELEGRAM_URL = f"https://api.telegram.org/bot{TELEGRAM_BOT_TOKEN}/sendMessage"


def send_to_agent(agent_id, message):
    url = "https://api.openai.com/v1/responses"
    headers = {"Authorization": f"Bearer {API_KEY}", "Content-Type": "application/json"}
    payload = {"model": agent_id, "input": message}

    res = requests.post(url, json=payload, headers=headers)

    try:
        data = res.json()
        answer = data.get("output_text", "Fehler beim Agenten.")
    except:
        answer = "Fehler bei der Kommunikation mit dem Agenten."

    return answer


@app.route("/telegram", methods=["POST"])
def telegram_webhook():
    data = request.get_json()
    chat_id = data["message"]["chat"]["id"]
    text = data["message"]["text"]

    if text.lower().startswith("helga:"):
        answer = send_to_agent(AGENT_HELGA_ID, text[6:].strip())
    elif text.lower().startswith("berta:"):
        answer = send_to_agent(AGENT_BERTA_ID, text[6:].strip())
    else:
        answer = "Bitte beginne mit 'Helga:' oder 'Berta:'."

    requests.post(TELEGRAM_URL, json={"chat_id": chat_id, "text": answer})
    return jsonify({"status": "ok"})


@app.route("/teams", methods=["POST"])
def teams_webhook():
    data = request.get_json()
    text = data.get("text", "")

    if text.lower().startswith("helga:"):
        answer = send_to_agent(AGENT_HELGA_ID, text[6:].strip())
    elif text.lower().startswith("berta:"):
        answer = send_to_agent(AGENT_BERTA_ID, text[6:].strip())
    else:
        answer = "Bitte beginne mit 'Helga:' oder 'Berta:'."

    return jsonify({"type": "message", "text": answer})


@app.route("/")
def home():
    return "Helga & Berta Bot läuft."


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
