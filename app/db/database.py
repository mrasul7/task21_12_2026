from collections.abc import Generator
from typing import Any
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session

DATABASE_URL = "sqlite:///./sql_app.db"


engine = create_engine(
	DATABASE_URL, 
	connect_args={"check_same_thread": False},
)

session_maker = sessionmaker(
	bind=engine,
	autoflush=False,
	expire_on_commit=False,
)

def get_session() -> Generator[Session, Any, None]:
	with session_maker() as session:
		try:
			yield session
		except Exception:
			session.rollback()
			raise
