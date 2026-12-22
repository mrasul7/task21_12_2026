#обязательный тест: повторная регистрация с тем же телефоном -> 409
def test_create_client_duplicate_phone(client_api, create_client):
    create_client(phone="89881231212")
    response = client_api.post(
        "/clients/",
        json={"name": "Пётр", "phone": "89881231212"},
    )
    assert response.status_code == 409


def test_create_client_success(client_api, db_session):
    response = client_api.post(
        "/clients/",
        json={"name": "Иван", "phone": "89881231212"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Иван"
    assert data["phone"] == "89881231212"


def test_create_client_invalid_phone(client_api):
    response = client_api.post(
        "/clients/",
        json={"name": "Иван", "phone": "12345"},
    )
    assert response.status_code == 422
    

def test_get_client_by_id_success(client_api, create_plan, create_client):
    plan = create_plan(name="8 занятий", classes_count=8, is_unlimited=False, days=30)
    client = create_client(
        plan_id=plan.id,
        is_unlimited_plan=False,
        remaining_classes=8,
    )
    response = client_api.get(f"/clients/{client.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["name"] == "Иван"
    assert data["phone"] == "89881231212"
    assert data["remaining_classes"] == 8
    assert data["plan"]["name"] == "8 занятий"


def test_get_client_by_id_not_found(client_api):
    response = client_api.get("/clients/9999")
    assert response.status_code == 404


def test_get_client_without_plan(client_api, create_client):
    client = create_client()
    response = client_api.get(f"/clients/{client.id}")
    assert response.status_code == 200
    data = response.json()
    assert data["plan"] is None