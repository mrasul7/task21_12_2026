from datetime import datetime
from pydantic import BaseModel


class PlanResponse(BaseModel):
	name: str
	classes_count: int | None = None
	plan_started_at: datetime | None = None
	plan_expires_at: datetime | None = None
	is_unlimited: bool | None = None


class PlanList(BaseModel):
	id: int
	name: str
	classes_count: int | None = None
	is_unlimited: bool | None = None


class MembershipCreate(BaseModel):
    plan_id: int