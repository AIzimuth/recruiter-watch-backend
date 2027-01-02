# RecruiterWatch API

Отзывы о компаниях, подбор компаний по навыкам и анализ резюме через Claude.
FastAPI, SQLAlchemy 2.0, PostgreSQL, Alembic.

## Запуск

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements-dev.txt
cp .env.example .env   # заполнить значения
createdb recruiterwatch
python -m alembic upgrade head
uvicorn main:app --reload
```

Без `JWT_SECRET` и `ADMIN_API_KEY` (не короче 32 символов) приложение не запустится.
Документация API: http://localhost:8000/docs

## Доступ

| Действие | Что нужно |
| --- | --- |
| Читать компании и отзывы, `/companies/match` | ничего |
| Оставить отзыв, сводка отзывов, анализ резюме | `Authorization: Bearer <token>` из `/auth/login` |
| Создать, изменить, удалить компанию | заголовок `X-Admin-Key` |

## Тесты

```bash
python -m pytest
```

База в тестах SQLite в памяти, ответы Claude подменены. CI дополнительно прогоняет миграции на PostgreSQL.
