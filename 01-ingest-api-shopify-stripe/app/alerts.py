# app/alerts.py - Module 9 : Alertes via Slack Webhook (HTTPS)
import os
import json
import urllib.request

def send_alert(anomalie_montant: float, seuil: float, source: str):
    webhook = os.getenv("SLACK_WEBHOOK_URL")
    message = f"🚨 Alerte Anomalie IA : {anomalie_montant}€ sur {source}, seuil {seuil}€. Dashboard : https://data-ingest-api-l8r1.onrender.com/dashboard"
    if not webhook:
        print(f"[ALERT - non configure] {message}")
        return {"status": "log_only", "message": message}
    try:
        data = json.dumps({"text": message}).encode()
        req = urllib.request.Request(webhook, data=data, headers={"Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=10) as r:
            return {"status": "sent", "message": message}
    except Exception as e:
        print(f"[ALERT ERROR] {e}")
        return {"status": "error", "error": str(e)}
