from datetime import datetime, timedelta, timezone
from app.db.models import Visit
from tests.utils import _active_regular_client

# обязательный тест: занятия закончились, следующее занятие -> 400
def test_mark_visit_decreases_until_zero_then_400(client_api, db_session, create_plan, create_client):
    plan = create_plan(classes_count=2, is_unlimited=False, days=30)
    client = create_client(
        plan_id=plan.id,
        is_unlimited_plan=False,
        remaining_classes=2,
        plan_started_at=datetime.now(timezone.utc),
        plan_expires_at=datetime.now(timezone.utc) + timedelta(days=30),
    )

    r1 = client_api.post(f"/clients/{client.id}/visits")
    assert r1.status_code == 201
    assert "Осталось 1" in r1.json()["message"]

    r2 = client_api.post(f"/clients/{client.id}/visits")
    assert r2.status_code == 201
    assert "Осталось 0" in r2.json()["message"]

    r3 = client_api.post(f"/clients/{client.id}/visits")
    assert r3.status_code == 400

# обязательный тест: у безлимита занятия не списываются. было 1111, стало 1111
def test_mark_visit_unlimited_does_not_decrease(client_api, db_session, create_plan, create_client):
    plan = create_plan(name="Безлимит", classes_count=1111, is_unlimited=True, days=30)
    client = create_client(
        plan_id=plan.id,
        is_unlimited_plan=True,
        remaining_classes=plan.classes_count,
        plan_started_at=datetime.now(timezone.utc),
        plan_expires_at=datetime.now(timezone.utc) + timedelta(days=30),
    )

    response = client_api.post(f"/clients/{client.id}/visits")
    assert response.status_code == 201

    db_session.refresh(client)
    assert client.remaining_classes == 1111


def test_mark_visit_success(client_api, db_session, create_plan, create_client):
    plan, client = _active_regular_client(create_plan, create_client, remaining=8)

    response = client_api.post(f"/clients/{client.id}/visits")
    assert response.status_code == 201
    assert "Осталось 7 посещений" in response.json()["message"]

    db_session.refresh(client)
    assert client.remaining_classes == 7

    visits = db_session.query(Visit).filter_by(client_id=client.id).all()
    assert len(visits) == 1


def test_mark_visit_unlimited(client_api, create_plan, create_client):
    plan = create_plan(name="Безлимит", classes_count=1111, is_unlimited=True, days=30)
    client = create_client(
        plan_id=plan.id,
        is_unlimited_plan=True,
        remaining_classes=None,
        plan_started_at=datetime.now(timezone.utc),
        plan_expires_at=datetime.now(timezone.utc) + timedelta(days=30),
    )

    response = client_api.post(f"/clients/{client.id}/visits")
    assert response.status_code == 201
    assert "БЕЗЛИМИТНЫМ" in response.json()["message"]


def test_mark_visit_client_not_found(client_api):
    response = client_api.post("/clients/9999/visits")
    assert response.status_code == 404


def test_mark_visit_no_plan(client_api, create_client):
    client = create_client()
    response = client_api.post(f"/clients/{client.id}/visits")
    assert response.status_code == 400


def test_mark_visit_no_classes_left(client_api, create_plan, create_client):
    _, client = _active_regular_client(create_plan, create_client, remaining=0)
    response = client_api.post(f"/clients/{client.id}/visits")
    assert response.status_code == 400


def test_mark_visit_expired(client_api, create_plan, create_client):
    plan = create_plan(classes_count=8, is_unlimited=False, days=30)
    client = create_client(
        plan_id=plan.id,
        is_unlimited_plan=False,
        remaining_classes=8,
        plan_started_at=datetime.now(timezone.utc) - timedelta(days=40),
        plan_expires_at=datetime.now(timezone.utc) - timedelta(days=1),
    )
    response = client_api.post(f"/clients/{client.id}/visits")
    assert response.status_code == 400


def test_get_visits_history(client_api, db_session, create_plan, create_client):
    plan, client = _active_regular_client(create_plan, create_client, remaining=8)

    client_api.post(f"/clients/{client.id}/visits")
    client_api.post(f"/clients/{client.id}/visits")

    response = client_api.get(f"/clients/{client.id}/visits")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2

