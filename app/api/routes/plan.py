from collections.abc import Sequence
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session
from app.db.database import get_session
from app.db.models import Plan
from app.repository.plan import get_plans_from_db
from app.schemas.plan import PlanList


router = APIRouter(prefix="/plans", tags=["Plans"])


@router.get("/", status_code=status.HTTP_200_OK, response_model=list[PlanList],
            description="Эндпоинт GET для получения списка тарифов")
def get_plans(db: Session = Depends(get_session)) -> Sequence[Plan]:
	return get_plans_from_db(db)