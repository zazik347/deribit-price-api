from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.services.data_service import DataService
from typing import List, Dict
import datetime

ResponseItem = Dict[str, str | float | int]
router = APIRouter(
    prefix="/api",
    tags=["prices"],
    responses={404: {"description": "Не найдено"}}
)

@router.get("/prices/", summary="Получить все цены по тикеру")
async def get_all_prices(
    # ticker: str = Query(
    #     ...,
    #     title="Ticker",
    #     description="Тикер актива, например BTC_USD",
    #     example="BTC_USD"
    # ),
    ticker: str = Query(..., description="Тикер, например BTC_USD"),
    db: AsyncSession = Depends(get_db)
):
    """
    Возвращает все сохранённые цены для указанного тикера.
    """
    service = DataService(db)
    records = await service.get_all_by_ticker(ticker)
    if not records:
        raise HTTPException(status_code=404, detail="Данные не найдены")
    return [
        {"ticker": r.ticker, "price": r.price, "timestamp": r.timestamp}
        for r in records
    ]

@router.get("/latest_price/", summary="Последняя цена")
async def get_latest_price(
    ticker: str = Query(..., description="Тикер, например BTC_USD"),
    db: AsyncSession = Depends(get_db)
):
    """
    Возвращает последнюю сохранённую цену.
    """
    service = DataService(db)
    record = await service.get_latest_price(ticker)
    if not record:
        raise HTTPException(status_code=404, detail="Цена не найдена")
    return {"ticker": record.ticker, "price": record.price, "timestamp": record.timestamp}

@router.get("/price_by_date/", summary="Цены в диапазоне дат")
async def get_price_by_date(
    ticker: str = Query(...),
    date_from: str = Query(..., description="Начало (YYYY-MM-DD)"),
    date_to: str = Query(..., description="Конец (YYYY-MM-DD)"),
    db: AsyncSession = Depends(get_db)
):
    """
    Возвращает цены в указанном временном диапазоне.
    """
    try:
        start_ts = int(datetime.datetime.strptime(date_from, "%Y-%m-%d").timestamp())
        end_ts = int(datetime.datetime.strptime(date_to, "%Y-%m-%d").timestamp())
    except ValueError:
        raise HTTPException(status_code=400, detail="Неверный формат даты. Используйте YYYY-MM-DD")

    service = DataService(db)
    records = await service.get_price_by_date_range(ticker, start_ts, end_ts)
    if not records:
        raise HTTPException(status_code=404, detail="Данные не найдены в указанном диапазоне")
    return [
        {"ticker": r.ticker, "price": r.price, "timestamp": r.timestamp}
        for r in records
    ]
