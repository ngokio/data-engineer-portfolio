[![Tests API](https://github.com/ngokio/data-engineer-portfolio/actions/workflows/ci.yml/badge.svg)](https://github.com/ngokio/data-engineer-portfolio/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.12-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-0.110.0-green)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-16-blue)
![Docker](https://img.shields.io/badge/Docker-Ready-blue)
[![Live Demo](https://img.shields.io/badge/Live-Dashboard-brightgreen)](https://data-ingest-api-l8r1.onrender.com/dashboard)


# 01 - Ingest API Shopify / Stripe + Anomalies IA + Forecast

API de Data Engineering qui ingère, nettoie, détecte les anomalies et prévoit les ventes.

**Live :** https://data-ingest-api-l8r1.onrender.com/dashboard
**Demo :** https://data-ingest-api-l8r1.onrender.com/forecast\?jours\=7

## Ce que ça fait

- **Ingestion :** `POST /ingest/bulk` - 5000 lignes ingérées, Shopify + Stripe
- **Stats :** `GET /stats` - Total, revenu par source
- **Anomalies IA :** `GET /anomalies` - TOP 10, seuil 1984€ (top 1%)
- **Forecast :** `GET /forecast?jours=7` - Prévision 7 jours, médiane 30j
- **Dashboard :** `GET /dashboard` - Vue client

## Stack

FastAPI, PostgreSQL, SQLAlchemy, Pandas, Scikit-learn, Docker, Render

## Pourquoi c'est différent ?

1. Pas juste des stats, de la prévision.
2. Anomalies détectées automatiquement, pas à la main.
3. Groupe par vraie date de vente (`payload.date_commande`), pas par date d'ingestion.

## Offre

- **Setup :** 1500€ - Installation + branchement Shopify / Stripe
- **Abonnement :** 250€/mois - Monitoring, anomalies, forecast, support

## Lancer en local

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload


