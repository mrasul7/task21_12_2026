from sqlalchemy.orm import DeclarativeBase
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, String, Boolean, DateTime, ForeignKey
from datetime import datetime

class Base(DeclarativeBase):
	pass


class Plan(Base):
	__tablename__ = 'plans'
	id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
	name: Mapped[str] = mapped_column(String)
	classes_count: Mapped[int] = mapped_column(Integer)
	is_unlimited: Mapped[bool] = mapped_column(Boolean)
	days: Mapped[int] = mapped_column(Integer)
	price: Mapped[int] = mapped_column(Integer)


class Client(Base):
	__tablename__ = 'clients'
	id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
	name: Mapped[str] = mapped_column(String)
	phone: Mapped[str] = mapped_column(String)
	remaining_classes: Mapped[int] = mapped_column(Integer, nullable=True)
	plan_started_at: Mapped[datetime | None] = mapped_column(DateTime, nullable=True)
	plan_expires_at: Mapped[datetime | None] = mapped_column(DateTime,nullable=True)
	is_unlimited_plan: Mapped[bool] = mapped_column(Boolean, default=False)

	plan_id: Mapped[int] = mapped_column(Integer, ForeignKey("plans.id"), nullable=True)
	plan = relationship("Plan")


class Visit(Base):
	__tablename__ = 'visits'
	id: Mapped[int] = mapped_column(Integer, autoincrement=True, primary_key=True)
	visited_at: Mapped[int] = mapped_column(DateTime)

	client_id: Mapped[int] = mapped_column(Integer, ForeignKey("clients.id"), nullable=True)
	client = relationship("Client")



