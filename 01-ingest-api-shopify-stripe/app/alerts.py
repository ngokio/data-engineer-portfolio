# app/alerts.py - Module 9 Etape 1 : Alertes
import os
import smtplib
from email.message import EmailMessage

def send_alert(anomalie_montant: float, seuil: float, source: str):
    """Envoie une alerte email quand anomalie > seuil. Si pas configuré, on log juste."""
    to_email = os.getenv("ALERT_EMAIL_TO")
    from_email = os.getenv("ALERT_EMAIL_FROM")
    password = os.getenv("ALERT_EMAIL_PASSWORD")

    message = f"Alerte Anomalie IA : {anomalie_montant}€ détecté sur {source}, seuil {seuil}€. Vérifiez votre dashboard."

    # Si pas configuré, on ne plante pas, on log
    if not to_email or not from_email or not password:
        print(f"[ALERT - non configuré] {message}")
        return {"status": "log_only", "message": message}

    try:
        msg = EmailMessage()
        msg["Subject"] = f"🚨 Anomalie IA : {anomalie_montant}€ sur {source}"
        msg["From"] = from_email
        msg["To"] = to_email
        msg.set_content(message + "\nDashboard : https://data-ingest-api-l8r1.onrender.com/dashboard")

        with smtplib.SMTP_SSL("smtp.gmail.com", 465) as smtp:
            smtp.login(from_email, password)
            smtp.send_message(msg)
        return {"status": "sent", "message": message}
    except Exception as e:
        print(f"[ALERT ERROR] {e}")
        return {"status": "error", "error": str(e)}
