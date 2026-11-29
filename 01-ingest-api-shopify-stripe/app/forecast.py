# app/forecast.py - Version legere, sans Prophet
import pandas as pd
import numpy as np
from sklearn.linear_model import LinearRegression

def train_prophet(daily_df):
    # On garde le meme nom pour ne pas toucher a main.py
    # daily_df a : ds, y
    df = daily_df.copy()
    df["jour"] = np.arange(len(df))
    df["jour_semaine"] = pd.to_datetime(df["ds"]).dt.dayofweek
    # One-hot jour de semaine
    X = pd.get_dummies(df[["jour", "jour_semaine"]], columns=["jour_semaine"], drop_first=True)
    model = LinearRegression()
    model.fit(X, df["y"])
    # On sauve les colonnes pour la prediction
    model.feature_names_ = list(X.columns)
    model.last_jour = int(df["jour"].max())
    model.last_date = pd.to_datetime(df["ds"]).max()
    return model

def make_forecast(model, jours=7):
    rows = []
    for i in range(1, jours + 1):
        jour = model.last_jour + i
        date = model.last_date + pd.Timedelta(days=i)
        jour_semaine = date.dayofweek
        # Reconstruit les features comme a l'entrainement
        data = {"jour": [jour]}
        for col in model.feature_names_:
            if col.startswith("jour_semaine_"):
                data[col] = [1 if int(col.split("_")[-1]) == jour_semaine else 0]
        X = pd.DataFrame(data)
        # Remet les colonnes dans l'ordre
        X = X.reindex(columns=model.feature_names_, fill_value=0)
        yhat = float(model.predict(X)[0])
        rows.append({
            "ds": date,
            "yhat": round(max(yhat, 0), 2),
            "yhat_lower": round(max(yhat * 0.85, 0), 2),
            "yhat_upper": round(max(yhat * 1.15, 0), 2)
        })
    return pd.DataFrame(rows)