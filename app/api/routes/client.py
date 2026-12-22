from collections.abc import Sequence
from fastapi import APIRouter, Depends, status, Query
from sqlalchemy.orm import Session

from app.db.database import get_session
from app.db.models import Client, Visit
from app.repository.client import (
	add_plan_for_client_to_db, 
	add_visit_to_db, 
	get_client_from_db_by_id, 
	add_client_to_db, 
	get_client_from_db_by_phone
)
from app.repository.visit import get_visits_from_db
from app.schemas.client import ClientResponse, ClientWithPlan, ClientCreate
from app.schemas.plan import MembershipCreate
from app.schemas.visit import VisitResponse
from app.utils import build_client_with_plan


router = APIRouter(prefix="/clients", tags=["Client"])


@router.post("/", status_code=status.HTTP_201_CREATED, response_model=ClientResponse, 
            description="Эндпоинт POST для добавления нового клиента")
def create_client(client: ClientCreate, db: Session = Depends(get_session)) -> Client:
	return add_client_to_db(client, db)
	

@router.get("/{id}", status_code=status.HTTP_200_OK, response_model=ClientWithPlan,
            description="Эндпоинт GET для получения клиента по id")
def get_client_by_id(id: int, db: Session = Depends(get_session)) -> ClientWithPlan:
	client, plan = get_client_from_db_by_id(id, db)
	return build_client_with_plan(client, plan)


@router.post("/{id}/memberships", status_code=status.HTTP_201_CREATED,
            description="Эндпоинт POST для добавления тарифа клиенту")
def buy_plan_by_client(id: int, payload: MembershipCreate, db: Session = Depends(get_session)) -> dict[str, str]:
	plan = add_plan_for_client_to_db(id, payload.plan_id, db)
	return {"message": f"Клиент успешно приобрел тариф с названием {plan.name}"}


@router.post("/{id}/visits", status_code=status.HTTP_201_CREATED,
            description="Эндпоинт POST для добавления посещений клиента")
def mark_visit(id: int, db: Session = Depends(get_session)) -> dict[str, str]:
	client = add_visit_to_db(id, db)
	msg = f"Осталось {client.remaining_classes} посещений"
	if client.is_unlimited_plan:
		msg = "Количество посещений не ограничено, так как тариф является БЕЗЛИМИТНЫМ"
	return {"message": f"Посещение записано. {msg}"}


@router.get("/{id}/visits", status_code=status.HTTP_200_OK, response_model=list[VisitResponse],
            description="Эндпоинт GET для получения истории посещений клиента")
def get_visits(id: int, db: Session = Depends(get_session)) -> Sequence[Visit]:
	return get_visits_from_db(id, db)


@router.get("/", response_model=ClientResponse)
def get_client_by_phone(phone: str = Query(...), db: Session = Depends(get_session)) -> Client:
	return get_client_from_db_by_phone(phone, db)

