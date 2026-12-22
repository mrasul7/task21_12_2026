from pydantic import BaseModel

from app.schemas.plan import PlanResponse


class ClientCreate(BaseModel):
	name: str
	phone: str


class ClientResponse(BaseModel):
	id: int
	name: str
	phone: str
	model_config = {'from_attributes': True}


class ClientWithPlan(BaseModel):
	name: str
	phone: str
	remaining_classes: int | None = None
	plan: PlanResponse | None = None