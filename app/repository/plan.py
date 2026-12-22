import logging

from collections.abc import Sequence
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import Plan


logger = logging.getLogger(__name__)

def get_plans_from_db(db: Session) -> Sequence[Plan]:
	logger.info("Получение всех тарифов из БД")
	plans = db.execute(select(Plan)).scalars().all()
	logger.info("Получены все тарифы из БД. Кол-во тарифов: %s", len(plans))
	return plans