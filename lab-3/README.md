# Library API - Лабораторна робота 3

## Опис

REST API для управління бібліотечною системою з підтримкою авторів, книг та користувачів.

## Технології

- **FastAPI** 0.121.0 - веб-фреймворк
- **SQLAlchemy** 2.0.23 - асинхронний ORM
- **PostgreSQL** 15 - база даних
- **Alembic** 1.12.1 - міграції
- **Pydantic** 2.12.4 - валідація даних

## Швидкий старт

### 1. Встановлення залежностей

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

### 2. Запуск PostgreSQL

```bash
docker run --name library-postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=library \
  -p 5432:5432 -d postgres:15
```

### 3. Застосування міграцій

```bash
alembic upgrade head
```

### 4. Запуск сервера

```bash
uvicorn app.main:app --reload --port 8001
```

## Документація

- **Swagger UI:** http://localhost:8001/docs
- **ReDoc:** http://localhost:8001/redoc
- **Повна документація:** [lab-3.md](lab-3.md)

## API Endpoints

### Authors
- `POST /api/authors/` - створити автора
- `GET /api/authors/` - список авторів
- `GET /api/authors/{id}` - отримати автора
- `PUT /api/authors/{id}` - оновити автора
- `DELETE /api/authors/{id}` - видалити автора

### Books
- `POST /api/books/` - створити книгу
- `GET /api/books/` - список книг (з фільтром available_only)
- `GET /api/books/{id}` - отримати книгу
- `GET /api/books/author/{author_id}` - книги автора
- `PUT /api/books/{id}` - оновити книгу
- `DELETE /api/books/{id}` - видалити книгу

### Users
- `POST /api/users/` - створити користувача
- `GET /api/users/` - список користувачів
- `GET /api/users/{id}` - отримати користувача
- `PUT /api/users/{id}` - оновити користувача
- `DELETE /api/users/{id}` - видалити користувача

## Структура проєкту

```
lab-3/
├── alembic/              # Міграції бази даних
├── app/
│   ├── models/           # SQLAlchemy моделі
│   ├── schemas/          # Pydantic схеми
│   ├── repositories/     # Repository Pattern
│   ├── routers/          # API ендпоінти
│   ├── config.py         # Конфігурація
│   ├── database.py       # Підключення до БД
│   └── main.py           # Головний файл
├── requirements.txt      # Залежності
├── .env                  # Змінні оточення
└── lab-3.md             # Детальна документація
```

## Repository Pattern

Проєкт використовує Repository Pattern для абстракції роботи з базою даних:

- `BaseRepository` - generic базовий клас з CRUD операціями
- `AuthorRepository` - репозиторій для авторів
- `BookRepository` - репозиторій для книг з додатковими методами
- `UserRepository` - репозиторій для користувачів

## Особливості реалізації

✅ Асинхронна робота з PostgreSQL через asyncpg
✅ Repository Pattern з Generic типізацією
✅ Валідація даних через Pydantic
✅ Міграції Alembic з підтримкою async
✅ Eager loading для оптимізації запитів
✅ Proper HTTP status codes та обробка помилок
✅ Dependency Injection для сесій БД
✅ Індексація таблиць для продуктивності
