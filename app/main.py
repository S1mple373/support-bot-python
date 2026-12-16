import logging
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from app.routers import auth_router, chat_router

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)
logger = logging.getLogger(__name__)

app = FastAPI(
    title="Чат-бот поддержки API",
    description="Итоговый проект по курсу Продвинутый Python",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.middleware("http")
async def log_requests(request: Request, call_next):
    logger.info(f"Запрос: {request.method} {request.url.path}")
    try:
        response = await call_next(request)
        logger.info(f"Ответ: статус {response.status_code}")
        return response
    except Exception as e:
        logger.error(f"Ошибка при обработке запроса: {e}")
        raise

app.include_router(auth_router.router)
app.include_router(chat_router.router)
