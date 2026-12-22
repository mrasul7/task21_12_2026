from datetime import datetime, timedelta, timezone


def test_buy_plan_success(client_api, create_plan, create_client):
    plan = create_plan(name="8 занятий", classes_count=8, is_unlimited=False, days=30)
    client = create_client()

    response = client_api.post(
        f"/clients/{client.id}/memberships",
        json={"plan_id": plan.id},
    )
    assert response.status_code == 201

    check = client_api.get(f"/clients/{client.id}").json()
    assert check["plan"]["name"] == "8 занятий"
    assert check["remaining_classes"] == 8


def test_buy_plan_client_not_found(client_api, create_plan):
    plan = create_plan()
    response = client_api.post(
        "/clients/9999/memberships",
        json={"plan_id": plan.id},
    )
    assert response.status_code == 404


def test_buy_plan_plan_not_found(client_api, create_client):
    client = create_client()
    response = client_api.post(
        f"/clients/{client.id}/memberships",
        json={"plan_id": 9999},
    )
    assert response.status_code == 404


def test_buy_plan_already_active(client_api, create_plan, create_client):
    plan = create_plan(classes_count=8, is_unlimited=False, days=30)
    client = create_client(
        plan_id=plan.id,
        is_unlimited_plan=False,
        remaining_classes=8,
        plan_started_at=datetime.now(timezone.utc),
        plan_expires_at=datetime.now(timezone.utc) + timedelta(days=30),
    )

    response = client_api.post(
        f"/clients/{client.id}/memberships",
        json={"plan_id": plan.id},
    )
    assert response.status_code == 409


def test_buy_unlimited_plan_success(client_api, create_plan, create_client):
    plan = create_plan(name="Безлимит", classes_count=1111, is_unlimited=True, days=30)
    client = create_client()

    response = client_api.post(
        f"/clients/{client.id}/memberships",
        json={"plan_id": plan.id},
    )
    assert response.status_code == 201

    check = client_api.get(f"/clients/{client.id}").json()
    assert check["plan"]["is_unlimited"] is True
    assert check["remaining_classes"] == 1111