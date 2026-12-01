# app/alerts.py - Module 9 : Alertes via Resend (HTTPS)
import os
import json
import urllib.request

def send_alert(anomalie_montant: float, seuil: float, source: str):
    to_email = os.getenv("ALERT_EMAIL_TO")
    from_email = os.getenv("ALERT_EMAIL_FROM", "onboarding@resend.dev")
    api_key = os.getenv("RESEND_API_KEY")
    message = f"Alerte Anomalie IA : {anomalie_montant}€ sur {source}, seuil {seuil}€. Dashboard : https://data-ingest-api-l8r1.onrender.com/dashboard"
    if not to_email or not api_key:
        print(f"[ALERT - non configure] {message}")
        return {"status": "log_only", "message": message}
    try:
        data = json.dumps({"from": from_email, "to": [to_email], "subject": f"Anomalie IA : {anomalie_montant}€ sur {source}", "text": message}).encode()
        req = urllib.request.Request("https://api.resend.com/emails", data=data, headers={"Authorization": f"Bearer {api_key}", "Content-Type": "application/json"}, method="POST")
        with urllib.request.urlopen(req, timeout=10) as r:
            return {"status": "sent", "message": message}
    except Exception as e:
        print(f"[ALERT ERROR] {e}")
        return {"status": "error", "error": str(e)}
