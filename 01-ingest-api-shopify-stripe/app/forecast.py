# app/forecast.py - V1 robuste : mediane 30 derniers jours
import pandas as pd

def train_prophet(daily_df):
    # On garde le meme nom pour ne pas toucher a main.py
    df = daily_df.copy()
    df["ds"] = pd.to_datetime(df["ds"])
    df = df.sort_values("ds")
    # On prend les 30 derniers jours reels
    last_30 = df.tail(30)
    mediane = float(last_30["y"].median())
    # On sauve pour la prediction
    model = {}
    model["mediane"] = mediane
    model["last_date"] = df["ds"].max()
    return model

def make_forecast(model, jours=7):
    mediane = model["mediane"]
    last_date = model["last_date"]
    rows = []
    for i in range(1, jours + 1):
        date = last_date + pd.Timedelta(days=i)
        rows.append({
            "ds": date,
            "yhat": round(max(mediane, 0), 2),
            "yhat_lower": round(max(mediane * 0.85, 0), 2),
            "yhat_upper": round(max(mediane * 1.15, 0), 2)
        })
    return pd.DataFrame(rows)
