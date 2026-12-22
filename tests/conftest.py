import pytest

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from app.main import app
from app.db.database import get_session
from app.db.models import Base, Client, Plan

SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"


@pytest.fixture()
def db_session():
    engine = create_engine(
        SQLALCHEMY_DATABASE_URL,
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
    session = TestingSessionLocal()
    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client_api(db_session):
    def override_get_session():
        yield db_session

    app.dependency_overrides[get_session] = override_get_session
    yield TestClient(app)
    app.dependency_overrides.clear()


@pytest.fixture()
def create_plan(db_session):
    def _create(**overrides):
        defaults = dict(name="8 занятий", classes_count=8, is_unlimited=False, days=30, price=6000)
        defaults.update(overrides)
        plan = Plan(**defaults)
        db_session.add(plan)
        db_session.commit()
        db_session.refresh(plan)
        return plan
    return _create


@pytest.fixture()
def create_client(db_session):
    def _create(**overrides):
        defaults = dict(name="Иван", phone="89881231212")
        defaults.update(overrides)
        client = Client(**defaults)
        db_session.add(client)
        db_session.commit()
        db_session.refresh(client)
        return client
    return _create