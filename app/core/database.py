from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine
from sqlalchemy.orm import sessionmaker
from typing import AsyncGenerator
import os
from dotenv import load_dotenv

load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")

if not DATABASE_URL:
    raise ValueError("DATABASE_URL не найден в .env файле")

# Асинхронный движок
engine = create_async_engine(DATABASE_URL, echo=True)

# Фабрика сессий
AsyncSessionLocal = sessionmaker(
    bind=engine,
    class_=AsyncSession,
    expire_on_commit=False
)

# Зависимость для FastAPI
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """
    Генератор сессии БД для внедрения в роуты.
    Автоматически открывает и закрывает сессию.
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
