# Lead Management System

Микросервисная система для приема и обработки лидов.

## Стек
- Python 3.11+
- FastAPI
- PostgreSQL (SQLAlchemy 2.0, asyncpg)
- Redis (черга та дедуплікація)
- JWT (авторизація)
- Alembic (міграції)

## Структура
- `app/landings_service` - Прийом лідів.
- `app/core_service` - Аналітика та фоновий воркер.
- `app/shared` - Спільний код (БД, моделі, авторизація, Redis).

## Запуск

### 1. Налаштування середовища
Встановіть залежності:
```bash
pip install -r requirements.txt
```

### 2. База даних та ініціалізація
За замовчуванням використовується **SQLite** (`test.db` у корені проекту), що дозволяє швидко протестувати функціонал без налаштування PostgreSQL.

Якщо ви бажаєте використовувати PostgreSQL, встановіть змінну оточення:
```bash
export DATABASE_URL=postgresql+asyncpg://user:pass@localhost:5432/dbname
```

Запустіть скрипт для створення таблиць та наповнення початковими даними:
```bash
python seed.py
```
Ви отримаєте JWT токен, який потрібно використовувати в Bearer auth.

*(Примітка: Alembic також підтримує SQLite, але для простого тестування `seed.py` автоматично створює всі необхідні таблиці).*

### 3. Redis
Для роботи черги та дедуплікації необхідний запущений Redis.

**Через Docker (рекомендовано):**
```bash
docker run -d --name redis-leads -p 6379:6379 redis
```

**Або встановіть локально:**
За замовчуванням система підключається до `redis://localhost:6379/0`. Ви можете змінити це через змінну оточення `REDIS_URL`.

### 4. Запуск сервісів

**Landings Service:**
```bash
uvicorn app.landings_service.main:app --port 8001
```

**Core Analytics Service:**
```bash
uvicorn app.core_service.main:app --port 8002
```

**Worker:**
```bash
python -m app.core_service.worker
```

## Тестування

Для запуску тестів використовуйте:
```bash
python -m pytest
```
Тести покривають:
- Landings Service (валідація та авторизація).
- Core Service (аналітика та фільтрація).
- Core Worker (дедуплікація та збереження лідів).

## Документація API (Swagger)

Кожен сервіс має власну Swagger документацію:
- **Landings Service:** [http://localhost:8001/docs](http://localhost:8001/docs)
- **Core Analytics Service:** [http://localhost:8002/docs](http://localhost:8002/docs)

## API Ендпоінти

### Landings Service (Port 8001)
- `POST /lead` - Прийом ліда. Потрібен Bearer токен. `affiliate_id` у тілі має збігатися з id у токені.

### Core Service (Port 8002)
- `GET /leads` - Отримання аналітики. Параметри: `date_from`, `date_to`, `group` (date/offer). Потрібен Bearer токен.

## Особливості реалізації
- **Дедуплікація:** Воркер перевіряє наявність ліда з такими ж даними (name, phone, offer, affiliate) за останні 10 хвилин перед записом в БД.
- **Асинхронність:** Вся робота з БД та Redis виконується асинхронно.
- **Сервіси:** Хоча код знаходиться в одному репозиторії, сервіси логічно розділені та можуть запускатися незалежно.
