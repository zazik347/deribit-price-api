import asyncio
import asyncpg

# Параметры подключения
DATABASE_URL = "postgresql://postgres:password@localhost:5432/crypto_db"

async def test_connection():
    try:
        # Попробуем подключиться
        conn = await asyncpg.connect(
            host="localhost",
            database="crypto_db",
            user="postgres",
            password="password"
        )
        print("✅ asyncpg: Подключение успешно!")

        # Выполним запрос
        version = await conn.fetchval("SELECT version();")
        print(f"📦 Версия PostgreSQL: {version}")

        # Закроем соединение
        await conn.close()
    except Exception as e:
        print(f"❌ Ошибка asyncpg: {e}")

if __name__ == "__main__":
    asyncio.run(test_connection())
