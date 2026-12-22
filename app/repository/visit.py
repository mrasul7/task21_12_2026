import logging

from collections.abc import Sequence
from sqlalchemy import select, desc
from sqlalchemy.orm import Session 

from app.db.models import Visit


logger = logging.getLogger(__name__)

def get_visits_from_db(client_id: int, db: Session) -> Sequence[Visit]:
	logger.info("Получение списка посещений для клиента с id=%s", client_id)
	stmt = (
		select(Visit)
		.where(Visit.client_id == client_id)
		.order_by(desc(Visit.visited_at))
	)
	visits = db.execute(stmt).scalars().all()
	logger.info("Получен список посещений для клиента с id=%s. Количество посещений: %s",
	            client_id, len(visits))
	return visits