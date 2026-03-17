from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.models.price import PriceRecord
from datetime import datetime

class DataService:
    def __init__(self, db: AsyncSession):
        self.db = db  # Асинхронная сессия из FastAPI или Celery

    async def save_price(self, ticker: str, price: float):
        """
        Сохраняет цену в БД
        :param ticker: например 'BTC_USD'
        :param price: цена как float
        """
        # Создаём запись
        record = PriceRecord(
            ticker=ticker,
            price=price,
            timestamp=int(datetime.utcnow().timestamp())  # Unix timestamp
        )
        # Добавляем в сессию
        self.db.add(record)
        # Фиксируем изменения
        await self.db.commit()

    async def get_latest_price(self, ticker: str) -> PriceRecord | None:
        """
        Возвращает последнюю сохранённую цену по тикеру
        :param ticker: 'BTC_USD' или 'ETH_USD'
        :return: объект PriceRecord или None
        """
        result = await self.db.execute(
            select(PriceRecord)
            .where(PriceRecord.ticker == ticker)
            .order_by(PriceRecord.timestamp.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()  # Возвращает один объект или None

    async def get_all_by_ticker(self, ticker: str):
        """
        Возвращает все записи по тикеру
        :param ticker: 'BTC_USD' и т.д.
        :return: список объектов PriceRecord
        """
        result = await self.db.execute(
            select(PriceRecord).where(PriceRecord.ticker == ticker)
        )
        return result.scalars().all()

    async def get_price_by_date_range(self, ticker: str, start: int, end: int):
        """
        Возвращает цены в диапазоне временных меток
        :param ticker: тикер
        :param start: начало (Unix timestamp)
        :param end: конец (Unix timestamp)
        :return: список записей
        """
        result = await self.db.execute(
            select(PriceRecord)
            .where(
                PriceRecord.ticker == ticker,
                PriceRecord.timestamp >= start,
                PriceRecord.timestamp <= end
            )
        )
        return result.scalars().all()
