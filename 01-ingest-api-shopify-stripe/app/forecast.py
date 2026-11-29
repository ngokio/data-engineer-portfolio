# app/forecast.py
import pandas as pd
from prophet import Prophet

def prepare_daily_revenue(df):
    """Transforme tes 5000 lignes en 1 ligne par jour."""
    # df doit avoir : date, montant
    # Adapte les noms si chez toi c'est different
    daily = df.groupby("date")["montant"].sum().reset_index()
    daily = daily.rename(columns={"date": "ds", "montant": "y"})
    daily["ds"] = pd.to_datetime(daily["ds"])
    return daily

def train_prophet(daily_df):
    """Entraine Prophet. Le plus simple + efficace."""
    model = Prophet(
        daily_seasonality=False,
        weekly_seasonality=True,
        yearly_seasonality=True
    )
    model.fit(daily_df)
    return model

def make_forecast(model, jours=7):
    """Prevision pour les N prochains jours."""
    future = model.make_future_dataframe(periods=jours)
    forecast = model.predict(future)
    # On garde que le futur
    result = forecast[["ds", "yhat", "yhat_lower", "yhat_upper"]].tail(jours)
    result["yhat"] = result["yhat"].clip(lower=0).round(2)
    return result