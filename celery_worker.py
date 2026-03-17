from celery import Celery
from contextlib import asynccontextmanager
import asyncio
from app.services.deribit_client import DeribitClient
from app.core.database import AsyncSessionLocal
from app.services.data_service import DataService
import os

# Настройка Celery
celery = Celery(__name__)
celery.conf.broker_url = os.getenv("REDIS_URL")
celery.conf.result_backend = os.getenv("REDIS_URL")

# Позволяет использовать async/await внутри Celery-задач
celery.conf.worker_pool = 'solo'

# Расписание: каждые 60 секунд
celery.conf.beat_schedule = {
    'fetch-prices-every-minute': {
        'task': 'celery_worker.fetch_prices_sync',
        'schedule': 60.0,
    },
}
celery.conf.timezone = 'UTC'

@asynccontextmanager
async def get_db_session():
    """Создаёт и закрывает асинхронную сессию"""
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()

@celery.task
def fetch_prices_sync():
    """Синхронная обёртка для асинхронной задачи"""
    asyncio.run(fetch_prices())

async def fetch_prices():
    """Асинхронная задача: получает и сохраняет цены"""
    currencies = {
        "BTC": "BTC_USD",
        "ETH": "ETH_USD"
    }

    async with DeribitClient() as client:
        async with get_db_session() as db:
            service = DataService(db)

            for currency, ticker in currencies.items():
                price = await client.get_index_price(currency)
                if price is not None:
                    await service.save_price(ticker, price)
                    print(f"[OK] Saved {ticker}: {price}")
                else:
                    print(f"[Fail] Failed to fetch {ticker}")
