import logging
import uvicorn

from contextlib import asynccontextmanager
from fastapi import FastAPI

from app.api.routes.client import router as client_router
from app.api.routes.plan import router as plan_router
from app.db.database import engine, session_maker
from app.db.models import Base
from app.data import create_start_plans
from app.config.logger_config import setup_logging
from app.handlers import global_exception_handler
from app.middleware.logging import LoggingMiddleware


@asynccontextmanager
async def lifespan(app: FastAPI):
	Base.metadata.create_all(bind=engine)
	with session_maker() as db_session:
		create_start_plans(db_session)
	yield
	Base.metadata.drop_all(bind=engine)


setup_logging()
logger = logging.getLogger(__name__)
app = FastAPI(lifespan=lifespan)

app.include_router(client_router)
app.include_router(plan_router)

app.add_exception_handler(Exception, global_exception_handler)
app.add_middleware(LoggingMiddleware)


if __name__ == "__main__":
	uvicorn.run("app.main:app")
