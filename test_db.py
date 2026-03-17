import asyncio

from sqlalchemy.ext.asyncio import create_async_engine

DATABASE_URL = "postgresql+asyncpg://postgres:password@localhost:5432/crypto_db"

engine = create_async_engine(DATABASE_URL, echo=True)

async def test_connection():
    try:
        async with engine.begin() as conn:
            print("✅ Подключение к PostgreSQL успешно!")
            result = await conn.execute("SELECT version();")
            version = result.fetchone()
            print(f"📦 Версия PostgreSQL: {version[0]}")
    except Exception as e:
        print(f"❌ Ошибка подключения: {e}")
    finally:
        await engine.dispose()

if __name__ == "__main__":
    asyncio.run(test_connection())
