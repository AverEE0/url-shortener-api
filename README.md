# URL Shortener API

REST-сервис сокращения ссылок на **FastAPI**: создать короткую ссылку,
перейти по ней с подсчётом кликов, посмотреть статистику. Небольшой,
но сделан «по-взрослому» — слои разделены, есть тесты и автодокументация.

## Возможности

- `POST /links` — создать короткую ссылку (валидация URL через Pydantic)
- `GET /{code}` — редирект на оригинал с инкрементом счётчика переходов
- `GET /links/{code}/stats` — статистика: оригинал, число кликов, дата
- Хранилище — SQLite через SQLAlchemy 2.0
- Интерактивная документация Swagger из коробки (`/docs`)
- Покрытие тестами (pytest + httpx, изолированная тестовая БД)

## Стек

Python 3.10+ · FastAPI · SQLAlchemy 2.0 · Pydantic v2 · pytest

## Запуск

```bash
git clone https://github.com/AverEE0/url-shortener-api.git
cd url-shortener-api

python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt

uvicorn app.main:app --reload
# Документация: http://127.0.0.1:8000/docs
```

## Пример

```bash
# создать короткую ссылку
curl -X POST http://127.0.0.1:8000/links \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com/very/long/path"}'
# -> {"code": "Ab3xY9", "original_url": "...", "created_at": "..."}

# перейти (редирект)
curl -L http://127.0.0.1:8000/Ab3xY9

# статистика
curl http://127.0.0.1:8000/links/Ab3xY9/stats
```

## Тесты

```bash
pytest -v
```

## Структура

```
url-shortener-api/
├── app/
│   ├── main.py        # эндпоинты FastAPI
│   ├── database.py    # подключение и сессии
│   ├── models.py      # ORM-модель ссылки
│   ├── schemas.py     # схемы запросов/ответов
│   └── crud.py        # операции с БД, генерация кода
├── tests/
│   └── test_api.py
└── requirements.txt
```

---

Демо-проект из портфолио. Делаю бэкенды на FastAPI/Django: API,
авторизация, интеграции с платежами и сторонними сервисами, деплой.
