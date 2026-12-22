from datetime import datetime

from pydantic import BaseModel


class VisitResponse(BaseModel):
	id: int
	visited_at: datetime