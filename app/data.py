from sqlalchemy.orm import Session

from app.db.models import Plan


def create_start_plans(db: Session) -> None:
	one_time_plan = Plan(
		name="Разовое",
		classes_count=1,
		is_unlimited=False,
		days=7,
		price=1000,
	)
	reusable_plan = Plan(
		name="8 занятий",
		classes_count=8,
		is_unlimited=False,
		days=30,
		price=6000,
	)
	unlimited_plan = Plan(
		name="Безлимит",
		classes_count=1111,
		is_unlimited=True,
		days=30,
		price=9000,		
	)

	db.add_all([one_time_plan, reusable_plan, unlimited_plan])
	db.commit()