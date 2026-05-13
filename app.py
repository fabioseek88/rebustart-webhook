from flask import Flask, request, jsonify
import os
import json
from datetime import datetime

app = Flask(__name__)

VERIFY_TOKEN = os.environ.get("VERIFY_TOKEN", "rebustart_token")

# Dizionario per raccogliere le risposte (in memoria)
risposte = {}

@app.route("/webhook", methods=["GET"])
def verify_webhook():
    mode = request.args.get("hub.mode")
    token = request.args.get("hub.verify_token")
    challenge = request.args.get("hub.challenge")
    if mode == "subscribe" and token == VERIFY_TOKEN:
        print("Webhook verificato!")
        return challenge, 200
    return "Token non valido", 403

@app.route("/webhook", methods=["POST"])
def receive_message():
    data = request.get_json()
    print(f"Messaggio ricevuto: {json.dumps(data, indent=2)}")
    
    try:
        entry = data["entry"][0]
        changes = entry["changes"][0]
        value = changes["value"]
        
        if "messages" in value:
            message = value["messages"][0]
            sender = message["from"]
            
            if message["type"] == "text":
                testo = message["text"]["body"].strip().lower()
                timestamp = datetime.now().strftime("%H:%M %d/%m/%Y")
                
                if any(x in testo for x in ["sì", "si", "yes", "ci sono", "👍", "confermo", "vengo"]):
                    risposte[sender] = {"risposta": "✅ SÌ", "timestamp": timestamp}
                elif any(x in testo for x in ["no", "non posso", "non riesco", "👎", "passo"]):
                    risposte[sender] = {"risposta": "❌ NO", "timestamp": timestamp}
                else:
                    risposte[sender] = {"risposta": testo, "timestamp": timestamp}
                
                print(f"Risposta registrata da {sender}: {risposte[sender]}")
    except Exception as e:
        print(f"Errore parsing: {e}")
    
    return jsonify({"status": "ok"}), 200

@app.route("/risposte", methods=["GET"])
def get_risposte():
    return jsonify(risposte), 200

@app.route("/", methods=["GET"])
def home():
    return "Rebustart Webhook attivo ✅", 200

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
