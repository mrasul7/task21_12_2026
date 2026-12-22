from collections.abc import Sequence
from sqlalchemy.orm import Session 
from sqlalchemy import select, desc
from app.db.models import Visit

def get_visits_from_db(client_id: int, db: Session) -> Sequence[Visit]:
	stmt = (
		select(Visit)
		.where(Visit.client_id == client_id)
		.order_by(desc(Visit.visited_at))
	)
	visits = db.execute(stmt).scalars().all()
	return visits