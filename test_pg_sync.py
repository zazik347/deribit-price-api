import psycopg2
from sqlalchemy import create_engine, text

# Параметры подключения
DATABASE_URL = "postgresql://postgres:password@localhost:5432/crypto_db"

try:
    # Тест через psycopg2
    conn = psycopg2.connect(
        host="localhost",
        database="crypto_db",
        user="postgres",
        password="password"
    )
    print("✅ psycopg2: Подключение успешно!")

    cur = conn.cursor()
    cur.execute("SELECT version();")
    version = cur.fetchone()[0]
    print(f"📦 Версия PostgreSQL: {version}")
    cur.close()
    conn.close()

    # Тест через SQLAlchemy (синхронный)
    engine = create_engine(DATABASE_URL, echo=True)
    with engine.connect() as conn:
        result = conn.execute(text("SELECT version();"))
        version = result.fetchone()[0]
        print(f"📦 SQLAlchemy: Версия PostgreSQL: {version}")

    print("✅ Все тесты пройдены — подключение к БД работает!")

except Exception as e:
    print(f"❌ Ошибка: {e}")

