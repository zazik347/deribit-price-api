from fastapi import FastAPI
from app.api.routers import router
from contextlib import asynccontextmanager
from app.core.database import engine
from app.models.price import Base
from fastapi import Request
from fastapi.templating import Jinja2Templates

# Инициализируем шаблоны
templates = Jinja2Templates(directory="templates")

@asynccontextmanager
async def lifespan(app: FastAPI):
    # При старте
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    print("✅ Таблицы созданы (если не существовали)")

    # Запускаем парсер цен
    from app.tasks import start_price_listener
    print("🔄 Запускаем прослушивание цен с Deribit...")
    start_price_listener.delay()
    yield

# Создаём приложение
app = FastAPI(
    title="Deribit Index Price API",
    description="API для получения и хранения индексных цен BTC/ETH с Deribit",
    version="1.0.0",
    lifespan=lifespan
)

# Подключаем роуты
app.include_router(router)

# Корневой эндпоинт
@app.get("/")
def root(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})
    # return {
    #     "message": "Добро пожаловать в Deribit Price API",
    #     "docs": "/api/docs",
    #     "redoc": "/api/redoc"
    # }

