from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func
from . import models, schemas

async def bulk_insert(db: AsyncSession, bulk: schemas.BulkCreate):
    objects = [
        models.DataEvent(
            source=e.source,
            event_type=e.event_type,
            user_id=e.user_id,
            amount=e.amount,
            payload=e.payload
        ) for e in bulk.events
    ]
    db.add_all(objects)
    await db.flush()
    return len(objects)

async def get_events(db: AsyncSession, source: str = None, limit: int = 100, offset: int = 0):
    query = select(models.DataEvent).order_by(models.DataEvent.created_at.desc())
    if source:
        query = query.where(func.lower(func.trim(models.DataEvent.source)).like(f"%{source.lower().strip()}%"))
    query = query.limit(limit).offset(offset)
    result = await db.execute(query)
    return result.scalars().all()

async def get_stats(db: AsyncSession):
    query = select(
        models.DataEvent.source,
        func.count().label("total"),
        func.sum(models.DataEvent.amount).label("total_amount")
    ).group_by(models.DataEvent.source)
    result = await db.execute(query)
    return result.all()

async def get_daily_revenue(db: AsyncSession):
    result = await db.execute(select(models.DataEvent))
    events = result.scalars().all()
    from collections import defaultdict
    daily = defaultdict(float)
    for e in events:
        if not e.amount or e.amount <= 0:
            continue
        d = (e.payload or {}).get("date_commande")
        if not d:
            continue
        daily[d] += float(e.amount)
    class Row:
        def __init__(self, date, montant):
            self.date = date
            self.montant = montant
    rows = [Row(d, m) for d, m in sorted(daily.items())]
    return rows
