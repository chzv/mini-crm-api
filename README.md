# Mini-CRM API

Лёгкий сервис для регистрации обращений (contacts), распределения на операторов по весам и лимитам, и базовых срезов статистики. Бэкенд на **FastAPI + SQLAlchemy**, БД по умолчанию — **SQLite** (sync) с возможностью async-доступа через **aiosqlite**.

---

## Быстрый старт

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
# обязательно: дополнительные зависимости, если не установлены
pip install 'aiosqlite>=0.19.0,<1.0.0' 'pydantic[email]'
# (опц.) миграции: alembic upgrade head
uvicorn app.main:app --reload
```

Проверка запуска:
```bash
# Если видите это сообщение — включён fallback-router,
# значит боевые роуты не смонтировались из‑за ошибки импорта.
curl -s localhost:8000/api/v1/_bootstrap-ok
# {"status":"ok","message":"fallback-router active"}
```
> Установите отсутствующие зависимости (`aiosqlite`, `pydantic[email]` / `email-validator`) и перезапустите — после успешного импорта появятся все CRUD‑эндпоинты.

---

## Конфигурация окружения

Переменные и значения по умолчанию берутся из `app/core/config.py` (и `.env`, если есть):
- `API_PREFIX` — префикс API, по умолчанию `/api/v1`  
- `DATABASE_URL` — по умолчанию `sqlite:///./app.db`  
- `HOST` — `0.0.0.0`  
- `PORT` — `8000`

SQLite + async: драйвер `aiosqlite` обязателен, поскольку в `app/db/session.py` создаётся `async_engine` на уровне модуля.

---

## Структура проекта (важное)

```
app/
  api/
    router.py                 # реестр роутов
    routers/
      operators.py            # /operators
      sources.py              # /sources (+ /{id}/weights)
      contacts.py             # /contacts (регистрация обращения)
      leads.py                # /leads
      stats.py                # /stats
    deps.py                   # зависимости (DB-сессии и т.п.)
  core/config.py              # настройки и .env
  db/
    session.py                # sync/async движки и sessionmaker
    base.py                   # Base для моделей
  models/                     # SQLAlchemy модели (operators, leads, sources, contacts, source_operator_weights)
  repositories/               # слой доступа к данным
  services/                   # бизнес-логика (распределение и т.п.)
  schemas/                    # Pydantic-схемы
README.md
requirements.txt
alembic/                      # миграции (если используются)
```

---

## API (ключевые маршруты)

Префикс: **`/api/v1`** (может быть изменён `API_PREFIX`).

### Operators
- `POST   /operators`
- `GET    /operators`
- `GET    /operators/{operator_id}`
- `PATCH  /operators/{operator_id}`

### Sources
- `POST   /sources`
- `GET    /sources`
- `GET    /sources/{source_id}`
- `PATCH  /sources/{source_id}`
- `DELETE /sources/{source_id}`
- `PUT    /sources/{source_id}/weights`
- `GET    /sources/{source_id}/weights`

### Contacts
- `POST   /contacts`
- `GET    /contacts`
- `GET    /contacts/{contact_id}`
- `PATCH  /contacts/{contact_id}`

### Leads
- `GET    /leads`
- `GET    /leads/{lead_id}`
- `GET    /leads/{lead_id}/contacts`

### Stats
- `GET    /stats/operators`
- `GET    /stats/sources`

---

## Примеры запросов (curl)

Создать оператора:
```bash
curl -sX POST localhost:8000/api/v1/operators   -H 'Content-Type: application/json'   -d '{"name":"alice","is_active":true,"load_limit":10}'
```

Создать источник и задать веса операторов:
```bash
# источник
curl -sX POST localhost:8000/api/v1/sources   -H 'Content-Type: application/json'   -d '{"name":"bot"}'
# веса
curl -sX PUT localhost:8000/api/v1/sources/1/weights   -H 'Content-Type: application/json'   -d '{ "items": [ {"operator_id":1,"weight":1}, {"operator_id":2,"weight":3} ] }'
```

Зарегистрировать обращение (лид по ссылке lead_ref либо по lead_id):
```bash
curl -sX POST localhost:8000/api/v1/contacts   -H 'Content-Type: application/json'   -d '{
        "source_id": 1,
        "lead_ref": { "external_key": "A-001", "email": "a@example.com", "phone": "+79990000000" },
        "payload": { "text": "help me" }
      }'
```

Статистика по операторам:
```bash
curl -s localhost:8000/api/v1/stats/operators
```

---

## Миграции

```bash
# инициализация (если не создано)
alembic init alembic

# настроить alembic.ini/ env.py под SQLAlchemy 2.0 и вашу Base
# создать ревизию
alembic revision -m "create core tables"
# применить схему
alembic upgrade head
```

> В репозитории уже есть базовая ревизия `alembic/versions/0001_create_core_tables.py` (проверьте соответствие моделям).

---

## Docker

```bash
docker build -t mini-crm-api .

# Вариант 1: одноконтейнерный запуск
docker run --rm -p 8000:8000   -e DATABASE_URL="sqlite:////data/app.db"   -v "$(pwd)/.data:/data"   mini-crm-api

# Вариант 2: docker compose
docker compose up --build
# по умолчанию API доступен на http://localhost:8000
```

---

## Тесты

```bash
pytest -q
```

---

## Частые проблемы и решения

- **`ModuleNotFoundError: No module named 'aiosqlite'`**  
  Установите драйвер:  
  ```bash
  pip install 'aiosqlite>=0.19.0,<1.0.0'
  ```

- **`ImportError: email-validator is not installed, run pip install 'pydantic[email]'`**  
  Установите зависимость Pydantic extras или сам валидатор:  
  ```bash
  pip install 'pydantic[email]'
  # или
  pip install 'email-validator>=2.0.0'
  ```

- **`{"status":"ok","message":"fallback-router active"}` на `/api/v1/_bootstrap-ok`**  
  Это признак, что «боевой» роутер не смонтирован (ошибка импорта). Исправьте зависимости и перезапустите Uvicorn.

---

## Лицензия

MIT
