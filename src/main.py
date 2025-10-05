import logging
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI

from src.api.orders import router as orders_router
from src.seed import remove_seed_data, seed_data

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.info("Запуск приложения: создание таблиц и загрузка тестовых данных")
    seed_data()
    yield
    logger.info("Остановка приложения и  удаление тестовых данных")
    remove_seed_data()


app = FastAPI(lifespan=lifespan)
app.include_router(orders_router)


@app.get("/")
def root():
    return {"message": "API работает!"}


if __name__ == "__main__":
    uvicorn.run("main:app", reload=True)
