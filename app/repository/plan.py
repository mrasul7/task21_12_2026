from collections.abc import Sequence
from sqlalchemy.orm import Session
from sqlalchemy import select
from app.db.models import Plan



def get_plans_from_db(db: Session) -> Sequence[Plan]:
	plans = db.execute(select(Plan))
	return plans.scalars().all()