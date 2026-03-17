from celery import Celery
import os

# Загружаем переменные окружения
from dotenv import load_dotenv
load_dotenv()

# Получаем URL Redis из .env
REDIS_URL = os.getenv("REDIS_URL", "redis://localhost:6379/0")

# Инициализируем Celery
celery_app = Celery("tasks")
celery_app.conf.broker_url = REDIS_URL
celery_app.conf.result_backend = REDIS_URL

# Тестовая задача
@celery_app.task
def add(a: int, b: int) -> int:
    return a + b

# Пример периодической задачи
@celery_app.task
def health_check():
    print("✅ Celery работает. Задача выполнена!")

# --- Задачи для Deribit ---
from app.models.price import PriceRecord
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import sessionmaker
from app.core.database import engine
import asyncio
import websockets
import json
from datetime import datetime

# Фабрика сессий
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

@celery_app.task
def start_price_listener():
    """
    Запускает прослушивание цен с Deribit.
    """
    asyncio.run(listen_deribit())

async def listen_deribit():
    """
    Подключается к WebSocket Deribit и сохраняет цены.
    """
    url = "wss://www.deribit.com/ws/api/v2"
    async with websockets.connect(
            url,
            ping_interval=20,  # Отправлять ping каждые 20 секунд
            ping_timeout=20,  # Ждать ответ до 20 секунд
            close_timeout=10,  # Таймаут закрытия
    ) as websocket:
        # Подписка на тикер BTC_USD
        subscribe_msg = {
            "jsonrpc": "2.0",
            "method": "public/subscribe",
            "id": 42,
            "params": {
                "channels": ["deribit_price_index.btc_usd"]
            }
        }
        await websocket.send(json.dumps(subscribe_msg))
        print("✅ Подписан на ticker.BTC_USD.1min")

        while True:
            try:
                response = await websocket.recv()
                print("📩 Пришло сообщение:", response)  # ← Добавь эту строку
                data = json.loads(response)

                if "params" in data and "data" in data["params"]:
                    ticker_data = data["params"]["data"]

                    # Извлекаем цену и timestamp
                    price = ticker_data.get("price")  # price
                    msg_timestamp = ticker_data.get("timestamp")  # timestamp от Deribit (в миллисекундах)

                    # Проверяем, что цена есть
                    if price and msg_timestamp:
                        # Конвертируем миллисекунды в секунды
                        unix_timestamp = msg_timestamp // 1000
                        await save_price_to_db("BTC_USD", price, unix_timestamp)
                        print(f"✅ Обработано: цена={price}, время={unix_timestamp}")

            except Exception as e:
                print(f"❌ Ошибка: {e}")
                await asyncio.sleep(5)

async def save_price_to_db(ticker: str, price: float, timestamp: int):
    """
    Сохраняет цену в PostgreSQL.
    """
    async with AsyncSessionLocal() as session:
        try:
            record = PriceRecord(ticker=ticker, price=price, timestamp=timestamp)
            session.add(record)
            await session.commit()
            print(f"💾 Сохранено: {ticker} = {price} @ {timestamp}")
        except Exception as e:
            await session.rollback()
            print(f"❌ Ошибка: {e}")
