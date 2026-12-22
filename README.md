# Task21_12_2026 — FastAPI + SQLAlchemy (SQLite)

REST API для управления клиентами, тарифами (абонементами) и посещениями.

## Стек
- Python 3.12
- FastAPI
- SQLAlchemy 2.x
- SQLite
- pytest

## Структура проекта
- `app/main.py` — точка входа FastAPI
- `app/db/` — подключение к БД и ORM-модели
- `app/api/routes/` — роутеры
- `app/repository/` — работа с БД
- `app/schemas/` — Pydantic-схемы
- `tests/` — pytest-тесты

## Запуск проекта

```bash
uv sync
uv run -m app.main
```

## Запуск тестов
```bash
pytest -v
```

## Примеры запросов

# 1. Создать клиента
```bash
curl -X POST "http://127.0.0.1:8000/clients/" -H "Content-Type: application/json" -d "{\"name\": \"Иван\", \"phone\": \"89881231212\"}"
```
Пример ответа: {"id":1,"name":"Иван","phone":"89881231212"}


# 2. Купить абонемент клиенту
```bash
curl -X POST "http://127.0.0.1:8000/clients/1/memberships" -H "Content-Type: application/json" -d "{\"plan_id\": 1}"
```
Пример ответа: {"message":"Клиент успешно приобрел тариф "Разовое""}


# 3. Отметить посещение
```bash
curl -X POST "http://127.0.0.1:8000/clients/1/visits"
```
Пример ответа: {"message":"Посещение записано. Осталось 0 посещений"}


# 4. Получить историю посещений
```bash
curl "http://127.0.0.1:8000/clients/1/visits"
```
Пример ответа: [{"id":1,"visited_at":"2026-12-22T12:48:41.792090"}]


# 5. Поиск клиента по телефону с помощью Query параметра
```bash
curl -X GET "http://127.0.0.1:8000/clients/?phone=89881231212"
```
Примеры ответа:
1. Клиент не найден: {"detail":"Пользователь с данным телефоном не найден"}
2. Клиент найден: {"id":1,"name":"Иван","phone":"89881231212"}
