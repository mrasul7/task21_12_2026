from sqlalchemy.engine.row import Row
from sqlalchemy.orm import Session
from sqlalchemy import select
from fastapi import HTTPException, status
from app.db.models import Client, Plan, Visit
from app.schemas.client import ClientResponse, ClientWithPlan, ClientCreate
from app.schemas.plan import PlanResponse
from app.utils import validate_phone, is_subscription_active
from datetime import datetime, timedelta, timezone

import logging

logger = logging.getLogger(__name__)


def add_client_to_db(client: ClientCreate, db: Session) -> Client:
	logger.info("Добавление нового клиента")

	if not validate_phone(client.phone):
		logger.warning("Указан неверный номер при добавлении нового клиента")
		raise HTTPException(
			status_code=status.HTTP_422_UNPROCESSABLE_CONTENT,
			detail="Указан неверный номер. Допустимый номер: 89881234567"
		)
	
	client_is_exist = db.execute(select(Client).where(Client.phone == client.phone))
	if client_is_exist.scalar_one_or_none():
		logger.warning("Клиент с данным номером уже существует")
		raise HTTPException(
			status_code=status.HTTP_409_CONFLICT,
			detail="Клиент с таким номером уже существует"
		)
	
	db_client = Client(
		name=client.name,
		phone=client.phone
	)
	db.add(db_client)
	db.commit()
	db.refresh(db_client)

	logger.info("Новый клиент успешно добавлен")
	return db_client


def get_client_from_db_by_id(id: int, db: Session) -> Row[Client, Plan]:
	logger.info("Поиск клиента с id=%s", id)
	row = db.execute(
		select(Client, Plan)
		.join(Plan, Client.plan_id == Plan.id, isouter=True)
		.where(Client.id == id)
	).one_or_none()

	if row is None:
		logger.warning("Клиент с id=%s не найден", id)
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Клиент не найден"
		)
	
	logger.info("Клиент с id=%s успешно найден", id)
	return row


def add_plan_for_client_to_db(client_id: int, plan_id: int, db: Session) -> Plan:
	logger.info("Добавление клиенту с id=%s тариф с id=%s", client_id, plan_id)
	client_exist = db.execute(select(Client).where(Client.id == client_id))
	client = client_exist.scalar_one_or_none()

	if client is None:
		logger.warning("Клиент с id=%s не найден", client_id)
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Клиент не найден"
		)
	
	if is_subscription_active(client):
		logger.warning("У клиента с id=%s уже есть активный тариф с id=%s", client_id, client.plan_id)
		raise HTTPException(
			status_code=status.HTTP_409_CONFLICT,
			detail="У клиента уже есть активный абонемент"
		)

	plan_exist = db.execute(select(Plan).where(Plan.id == plan_id))
	plan = plan_exist.scalar_one_or_none()
	if plan is None:
		logger.warning("Тариф с id=%s не найден", plan_id)
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Тариф не найден"
		)


	now = datetime.now(timezone.utc)

	client.is_unlimited_plan = plan.is_unlimited
	client.remaining_classes = plan.classes_count
	client.plan_started_at = now
	client.plan_expires_at = now + timedelta(days=plan.days)
	client.plan_id = plan.id

	db.commit()
	db.refresh(plan)
	logger.info("Для клиента с id=%s успешно добавлен тариф с id=%s", client_id, plan_id)
	return plan


def add_visit_to_db(client_id: int, db: Session) -> Client:
	logger.info("Запись посещения клиента с id=%s", client_id)
	client_exist = db.execute(select(Client).where(Client.id == client_id))
	client = client_exist.scalar_one_or_none()

	if client is None:
		logger.warning("Клиент с id=%s не найден", client_id)
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Клиент не найден"
		)

	if not(is_subscription_active(client)):
		logger.warning("У клиента с id=%s не имеется активного абонемента", client_id)
		raise HTTPException(
			status_code=status.HTTP_400_BAD_REQUEST,
			detail="Нет активного абонемента"
		)

	if not(client.is_unlimited_plan):
		client.remaining_classes -= 1

	db_visit = Visit(
		client_id=client.id,
		visited_at=datetime.now(timezone.utc)
	)

	db.add(db_visit)
	db.commit()
	db.refresh(client)

	logger.info("Посещение для клиента с id=%s успешно записано. Осталось %s посещений", 
	            client_id, client.remaining_classes)
	return client


def get_client_from_db_by_phone(phone: str, db: Session) -> Client:
	logger.info("Поиск клиента с телефоном: %s", phone)
	result = db.execute(select(Client).where(Client.phone == phone))
	client = result.scalar_one_or_none()
	if client is None:
		logger.warning("Клиент с телефоном %s не найден", phone)
		raise HTTPException(
			status_code=status.HTTP_404_NOT_FOUND,
			detail="Пользователь с данным телефоном не найден"
		)
	logger.info("Клиент с телефоном %s успешно найден", phone)
	return client

