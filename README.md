# 📊 Deribit Index Price API

API для сбора и отображения индексных цен BTC/USD и ETH/USD с биржи [Deribit](https://www.deribit.com).

## 🚀 Функции

- Подключение к Deribit через WebSocket
- Автоматический сбор цен в реальном времени
- Хранение в PostgreSQL
- Фоновые задачи через Celery + Redis
- REST API с документацией (Swagger)
- Веб-интерфейс с графиком (Chart.js)

## 🛠 Технологии

- Python 3.13
- FastAPI
- Celery
- Redis
- PostgreSQL
- SQLAlchemy (async)
- WebSockets
- Chart.js

## 🔧 Локальный запуск

### 1. Установи зависимости
bash
pip install -r requirements.txt

### 2. Настрой `.env`
env
DATABASE_URL=postgresql+asyncpg://postgres:password@localhost:5432/crypto_db
REDIS_URL=redis://localhost:6379/0

### 3. Запусти сервисы

| Сервис | Команда |
|-------|--------|
| Redis | `redis-server.exe` |
| PostgreSQL | Убедись, что запущен |
| Celery | `celery -A app.tasks worker --loglevel=info --pool=solo` |
| FastAPI | `uvicorn app.main:app --reload` |

### 4. Открой
- API: [http://localhost:8000/docs](http://localhost:8000/docs)
- График: [http://localhost:8000](http://localhost:8000)

## 🧠 Design Decisions

### 1. Почему WebSocket, а не REST?
- Цены на Deribit обновляются в реальном времени.
- Опрос через REST (каждые N секунд) — неэффективен и создаёт задержки.
- WebSocket позволяет получать данные **мгновенно**, как только они появляются.

### 2. Почему Celery + Redis?
- Сбор данных — фоновая задача.
- Не должен блокировать API.
- Redis используется как брокер очередей — надёжный, быстрый и простой.

### 3. Почему async/await?
- FastAPI работает асинхронно.
- Подключение к PostgreSQL через `asyncpg` — даёт высокую производительность.
- WebSocket-клиент (`websockets`) — тоже асинхронный.

### 4. Почему `deribit_price_index.btc_usd`?
- Это **индексная цена**, рассчитанная по нескольким биржам.
- Более устойчива к манипуляциям, чем цена на одной бирже.
- Используется для расчёта маржи и фьючерсов.

### 5. Почему Chart.js?
- Лёгкий, не требует бэкенда.
- Просто внедряется в HTML.
- Поддерживает динамическое обновление графика.

### 6. Почему нет авторизации?
- Приложение читает **публичные данные**.
- Нет чувствительной информации.
- Цель — демонстрация сбора и визуализации данных.
