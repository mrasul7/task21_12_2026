from app.db.models import Client
from sqlalchemy.orm import Session
from app.db.models import Plan
from datetime import datetime, timezone
from app.schemas.client import ClientWithPlan
from app.schemas.plan import PlanResponse


def validate_phone(phone: str) -> bool:
	if phone[0] != "8" or len(phone) != 11 or (not(phone[1:].isdigit())):
		return False
	return True


def is_subscription_active(client: Client) -> bool:
	if client.plan_id is None:
		return False
	if client.plan_expires_at is not None and \
		client.plan_expires_at.replace(tzinfo=timezone.utc) <= datetime.now(timezone.utc):
		return False
	if not(client.is_unlimited_plan):
		if client.remaining_classes is None or client.remaining_classes <= 0:
			return False
	return True


def build_client_with_plan(client: Client, plan: Plan | None) -> ClientWithPlan:
    return ClientWithPlan(
        name=client.name,
        phone=client.phone,
        remaining_classes=client.remaining_classes,
        plan=PlanResponse(
            name=plan.name,
            classes_count=plan.classes_count,
            plan_started_at=client.plan_started_at,
            plan_expires_at=client.plan_expires_at,
            is_unlimited=plan.is_unlimited,
        ) if plan else None,
    )

