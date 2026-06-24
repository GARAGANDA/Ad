#Импорты
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from db import create_db_and_tables
from seed import seed_db
import routers, time, logging

#Настройка логирования
logging.basicConfig(level=logging.INFO)

#Создание таблиц и наполнения их данными при старте
@asynccontextmanager
async def lifespan(app: FastAPI):
    create_db_and_tables()
    seed_db()
    yield

#Создание приложения и передача ему функции для инициализации БД при старте
app = FastAPI(lifespan=lifespan)

#Логирование всех HTTP-запросов
@app.middleware("http")
async def log_requests(request: Request, call_next):
    start_time = time.time()
    response = await call_next(request)
    process_time = time.time() - start_time
    logging.info(f"{request.method} {request.url.path} - {response.status_code} - {process_time:.3f}s")
    return response

# Подключение роутеров
app.include_router(routers.users_router)
app.include_router(routers.adverts_router)
app.include_router(routers.categories_router)
app.include_router(routers.responses_router)
app.include_router(routers.favorites_router)