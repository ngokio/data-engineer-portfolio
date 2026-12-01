from fastapi import FastAPI, Depends, Header, HTTPException
from fastapi.responses import FileResponse
from pathlib import Path
from contextlib import asynccontextmanager
from sqlalchemy.ext.asyncio import AsyncSession
from .database import Base, engine, get_db
from . import schemas, crud
from .alerts import send_alert
from typing import Optional
from .config import settings
import pandas as pd
import os
from .forecast import train_prophet, make_forecast

API_KEY = os.getenv("API_KEY", settings.API_KEY)

async def verify_api_key(x_api_key: str = Header(..., alias="x-api-key")):
    if x_api_key.strip() != API_KEY.strip():
        raise HTTPException(status_code=401, detail="API Key invalide")
    return x_api_key

@asynccontextmanager
async def lifespan(app: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield

app = FastAPI(title="Data Ingest API -shopify-stripe", lifespan=lifespan)

@app.get("/health")
async def health():
    return {"status": "ok", "service": "data-ingest-api"}

@app.post("/ingest/bulk", dependencies=[Depends(verify_api_key)])
async def ingest_bulk(bulk: schemas.BulkCreate, db: AsyncSession = Depends(get_db)):
    count = await crud.bulk_insert(db, bulk)
    return {"status": "accepted", "inserted": count}

@app.get("/data", response_model=list[schemas.EventRead])
async def list_data(source: Optional[str] = None, limit: int = 100, offset: int = 0, db: AsyncSession = Depends(get_db)):
    return await crud.get_events(db, source=source, limit=limit, offset=offset)

@app.get("/stats")
async def stats(db: AsyncSession = Depends(get_db)):
    rows = await crud.get_stats(db)
    return [{"source": r.source, "total": r.total, "total_amount": float(r.total_amount or 0)} for r in rows]

@app.get("/anomalies")
async def anomalies(db: AsyncSession = Depends(get_db)):
    events = await crud.get_events(db, limit=5000)
    if not events:
        return {"total": 0, "q1": 0, "q3": 0, "seuil": 0, "anomalies": []}

    df = pd.DataFrame([{"amount": e.amount or 0, "source": e.source, "created_at": str(e.created_at), "id": str(e.id)} for e in events])
    # On enlève les montants à 0, ce sont des erreurs, pas des ventes
    df = df[df["amount"] > 0]

    # Seuil = top 1% des plus grosses ventes
    q1 = float(df["amount"].quantile(0.25))
    q3 = float(df["amount"].quantile(0.75))
    seuil = float(df["amount"].quantile(0.99))

    # On ne garde que le TOP 10, trié de la plus grosse à la plus petite
    anom = df[df["amount"] > seuil].sort_values("amount", ascending=False).head(10).to_dict(orient="records")

    # Module 9 : Alerte auto Slack si anomalie > seuil
    for a in anom:
        if a["amount"] > seuil:
            send_alert(a["amount"], seuil, a.get("source", "shopify"))

    return {
        "total": len(events),
        "q1": round(q1, 2),
        "q3": round(q3, 2),
        "seuil": round(seuil, 2),
        "anomalies": anom
    }

@app.get("/forecast")
async def forecast(jours: int = 7, db: AsyncSession = Depends(get_db)):
    rows = await crud.get_daily_revenue(db)
    if not rows:
        return {"methode": "median_30j", "horizon_jours": jours, "previsions": []}

    daily = pd.DataFrame([{"ds": r.date, "y": float(r.montant or 0)} for r in rows])
    daily["ds"] = pd.to_datetime(daily["ds"])

    model = train_prophet(daily)
    result = make_forecast(model, jours=jours)
    result["ds"] = result["ds"].astype(str)

    return {
        "methode": "median_30j",
        "horizon_jours": jours,
        "previsions": result.to_dict(orient="records")
    }

@app.get("/alerts/test")
async def alerts_test():
    # Test avec une fausse anomalie a 2500 euros
    result = send_alert(anomalie_montant=2500.0, seuil=1984.0, source='shopify')
    return result

@app.get("/dashboard", tags=["dashboard"])
async def dashboard():
    dashboard_path = Path(__file__).resolve().parent.parent / "dashboard.html"
    return FileResponse(dashboard_path, media_type="text/html")