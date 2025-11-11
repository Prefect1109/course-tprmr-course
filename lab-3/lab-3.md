# Лабораторна робота №3: Інтеграція PostgreSQL з FastAPI

---

## 📋 Зміст

1. [Опис проєкту](#опис-проєкту)
2. [Технології](#технології)
3. [Структура проєкту](#структура-проєкту)
4. [Структура бази даних](#структура-бази-даних)
5. [Repository Pattern](#repository-pattern)
6. [Встановлення та запуск](#встановлення-та-запуск)
7. [API Endpoints](#api-endpoints)
8. [Міграції Alembic](#міграції-alembic)
9. [Приклади використання](#приклади-використання)
10. [Висновки](#висновки)

---

## Опис проєкту

**Library API** - це REST API для управління бібліотечною системою, яка підтримує роботу з авторами, книгами та користувачами.

### Основні можливості:
- Управління авторами (CRUD операції)
- Управління книгами з перевіркою унікальності ISBN
- Управління користувачами з валідацією email
- Пошук книг за автором
- Фільтрація доступних книг
- Асинхронна робота з базою даних
- Автоматична валідація даних через Pydantic
- Міграції бази даних через Alembic

### Предметна область:
Бібліотечна система з трьома основними сутностями:
- **Authors** (Автори) - інформація про авторів книг
- **Books** (Книги) - каталог книг з прив'язкою до авторів
- **Users** (Користувачі) - користувачі бібліотечної системи

---

## Технології

### Основні бібліотеки:

| Бібліотека | Версія | Призначення |
|------------|--------|-------------|
| FastAPI | 0.121.0 | Веб-фреймворк для створення API |
| Uvicorn | 0.38.0 | ASGI сервер для FastAPI |
| SQLAlchemy | 2.0.23 | Асинхронний ORM для роботи з БД |
| AsyncPG | 0.29.0 | Асинхронний драйвер PostgreSQL |
| Alembic | 1.12.1 | Інструмент для міграцій БД |
| Pydantic | 2.12.4 | Валідація даних та схеми |
| Pydantic-Settings | 2.1.0 | Управління конфігурацією |
| Email-Validator | 2.3.0 | Валідація email адрес |
| Greenlet | 3.2.4 | Підтримка асинхронності |
| PostgreSQL | 15 | Реляційна база даних |
| Docker | - | Контейнеризація PostgreSQL |

---

## Структура проєкту

```
lab-3/
├── alembic/                    # Директорія міграцій Alembic
│   ├── versions/               # Файли міграцій
│   │   └── d6fc9d0f54cd_create_initial_tables.py
│   ├── env.py                  # Налаштування Alembic
│   ├── README                  # Документація Alembic
│   └── script.py.mako          # Шаблон для міграцій
├── app/                        # Основний код застосунку
│   ├── models/                 # SQLAlchemy моделі
│   │   ├── __init__.py
│   │   ├── author.py           # Модель Author
│   │   ├── book.py             # Модель Book
│   │   └── user.py             # Модель User
│   ├── schemas/                # Pydantic схеми
│   │   ├── __init__.py
│   │   ├── author.py           # Схеми для Author
│   │   ├── book.py             # Схеми для Book
│   │   └── user.py             # Схеми для User
│   ├── repositories/           # Repository Pattern
│   │   ├── __init__.py
│   │   ├── base.py             # Базовий репозиторій
│   │   ├── author.py           # AuthorRepository
│   │   ├── book.py             # BookRepository
│   │   └── user.py             # UserRepository
│   ├── routers/                # API роутери
│   │   ├── __init__.py
│   │   ├── authors.py          # Ендпоінти для авторів
│   │   ├── books.py            # Ендпоінти для книг
│   │   └── users.py            # Ендпоінти для користувачів
│   ├── __init__.py
│   ├── config.py               # Конфігурація (Settings)
│   ├── database.py             # Налаштування бази даних
│   └── main.py                 # Головний файл FastAPI
├── venv/                       # Віртуальне середовище
├── .env                        # Змінні оточення
├── .gitignore                  # Git ignore файл
├── alembic.ini                 # Конфігурація Alembic
├── requirements.txt            # Залежності Python
└── lab-3.md                    # Документація (цей файл)
```

---

## Структура бази даних

### ER-діаграма

```
┌─────────────────┐         ┌─────────────────┐
│    AUTHORS      │         │      USERS      │
├─────────────────┤         ├─────────────────┤
│ id (PK)         │         │ id (PK)         │
│ first_name      │         │ email (UNIQUE)  │
│ last_name       │         │ first_name      │
│ birth_date      │         │ last_name       │
│ biography       │         │ is_active       │
└────────┬────────┘         └─────────────────┘
         │
         │ 1
         │
         │ N
┌────────┴────────┐
│      BOOKS      │
├─────────────────┤
│ id (PK)         │
│ title           │
│ isbn (UNIQUE)   │
│ publication_year│
│ is_available    │
│ author_id (FK)  │
└─────────────────┘
```

### Таблиці та поля

#### 1. Authors (Автори)
| Поле | Тип | Обмеження | Опис |
|------|-----|-----------|------|
| id | INTEGER | PRIMARY KEY, AUTO INCREMENT | Унікальний ідентифікатор |
| first_name | VARCHAR(100) | NOT NULL, INDEX | Ім'я автора |
| last_name | VARCHAR(100) | NOT NULL, INDEX | Прізвище автора |
| birth_date | DATE | NULLABLE | Дата народження |
| biography | TEXT | NULLABLE | Біографія автора |

**Індекси:**
- `ix_authors_id` (id)
- `ix_authors_first_name` (first_name)
- `ix_authors_last_name` (last_name)

#### 2. Books (Книги)
| Поле | Тип | Обмеження | Опис |
|------|-----|-----------|------|
| id | INTEGER | PRIMARY KEY, AUTO INCREMENT | Унікальний ідентифікатор |
| title | VARCHAR(200) | NOT NULL, INDEX | Назва книги |
| isbn | VARCHAR(13) | UNIQUE, NOT NULL, INDEX | ISBN код |
| publication_year | INTEGER | NOT NULL | Рік публікації |
| is_available | BOOLEAN | NOT NULL, DEFAULT TRUE | Доступність книги |
| author_id | INTEGER | FOREIGN KEY (authors.id), NOT NULL | Посилання на автора |

**Індекси:**
- `ix_books_id` (id)
- `ix_books_title` (title)
- `ix_books_isbn` (isbn)

**Зовнішні ключі:**
- `author_id` → `authors.id` (CASCADE DELETE)

#### 3. Users (Користувачі)
| Поле | Тип | Обмеження | Опис |
|------|-----|-----------|------|
| id | INTEGER | PRIMARY KEY, AUTO INCREMENT | Унікальний ідентифікатор |
| email | VARCHAR(255) | UNIQUE, NOT NULL, INDEX | Email користувача |
| first_name | VARCHAR(100) | NOT NULL | Ім'я користувача |
| last_name | VARCHAR(100) | NOT NULL | Прізвище користувача |
| is_active | BOOLEAN | NOT NULL, DEFAULT TRUE | Статус активності |

**Індекси:**
- `ix_users_id` (id)
- `ix_users_email` (email)

### Зв'язки між таблицями:
- **Authors → Books**: Один-до-багатьох (One-to-Many)
  - Один автор може мати багато книг
  - При видаленні автора, всі його книги також видаляються (CASCADE)

---

## Repository Pattern

### Що таке Repository Pattern?

**Repository Pattern** - це патерн проектування, який надає абстракцію для доступу до даних. Він інкапсулює логіку роботи з базою даних та надає чистий інтерфейс для бізнес-логіки.

### Переваги Repository Pattern:

1. **Розділення відповідальностей (Separation of Concerns)**
   - Бізнес-логіка відокремлена від логіки доступу до даних
   - Роутери не знають про деталі роботи з БД

2. **Повторне використання коду (Code Reusability)**
   - Базові CRUD операції реалізовані один раз у BaseRepository
   - Спеціалізовані методи додаються тільки там, де потрібно

3. **Тестування (Testability)**
   - Легко створити mock-репозиторії для тестування
   - Можна тестувати бізнес-логіку без БД

4. **Підтримка (Maintainability)**
   - Зміни в логіці БД локалізовані в репозиторіях
   - Легко змінити ORM або тип БД

5. **Типізація (Type Safety)**
   - Generic типізація забезпечує безпеку типів
   - IDE надає автодоповнення

### Структура репозиторіїв:

#### BaseRepository (Generic)

```python
class BaseRepository(Generic[ModelType]):
    def __init__(self, model: Type[ModelType], db: AsyncSession)

    # Базові CRUD операції:
    async def get_by_id(id: int) -> Optional[ModelType]
    async def get_all(skip: int, limit: int) -> List[ModelType]
    async def create(obj: ModelType) -> ModelType
    async def update(obj: ModelType) -> ModelType
    async def delete(id: int) -> bool
```

#### AuthorRepository

Наслідує `BaseRepository[Author]` та додає:
- `get_by_name(first_name, last_name)` - пошук автора за іменем

#### BookRepository

Наслідує `BaseRepository[Book]` та додає:
- `get_by_isbn(isbn)` - пошук книги за ISBN
- `get_available_books(skip, limit)` - тільки доступні книги
- `get_books_by_author(author_id)` - книги конкретного автора з eager loading

#### UserRepository

Наслідує `BaseRepository[User]` та додає:
- `get_by_email(email)` - пошук користувача за email

### Використання в роутерах:

```python
@router.post("/authors/")
async def create_author(
    author_data: AuthorCreate,
    db: AsyncSession = Depends(get_db)
):
    repo = AuthorRepository(db)  # Створення репозиторію

    # Використання спеціального методу
    existing = await repo.get_by_name(
        author_data.first_name,
        author_data.last_name
    )

    # Використання базового методу
    author = Author(**author_data.model_dump())
    return await repo.create(author)
```

---

## Встановлення та запуск

### Крок 1: Клонування репозиторію

```bash
git clone <repository-url>
cd lab-3
```

### Крок 2: Створення віртуального середовища

```bash
python3 -m venv venv
source venv/bin/activate  # Linux/Mac
# або
venv\Scripts\activate     # Windows
```

### Крок 3: Встановлення залежностей

```bash
pip install -r requirements.txt
```

### Крок 4: Запуск PostgreSQL через Docker

```bash
docker run --name library-postgres \
  -e POSTGRES_PASSWORD=postgres \
  -e POSTGRES_DB=library \
  -p 5432:5432 \
  -d postgres:15
```

Перевірка статусу:
```bash
docker ps | grep library-postgres
```

### Крок 5: Застосування міграцій

```bash
# Створення міграції (якщо потрібно)
alembic revision --autogenerate -m "Create initial tables"

# Застосування міграцій
alembic upgrade head
```

Перевірка таблиць:
```bash
docker exec -it library-postgres psql -U postgres -d library -c "\dt"
```

### Крок 6: Запуск сервера

```bash
uvicorn app.main:app --reload --port 8001
```

Сервер буде доступний за адресою:
- API: http://localhost:8001
- Swagger UI: http://localhost:8001/docs
- ReDoc: http://localhost:8001/redoc

---

## API Endpoints

### Загальні ендпоінти

| Метод | URL | Опис |
|-------|-----|------|
| GET | `/` | Головна сторінка API |
| GET | `/health` | Перевірка стану сервера |

### Authors (Автори)

| Метод | URL | Опис | Статус код |
|-------|-----|------|------------|
| POST | `/api/authors/` | Створити автора | 201 |
| GET | `/api/authors/` | Список авторів (пагінація) | 200 |
| GET | `/api/authors/{id}` | Отримати автора за ID | 200, 404 |
| PUT | `/api/authors/{id}` | Оновити автора | 200, 404 |
| DELETE | `/api/authors/{id}` | Видалити автора | 204, 404 |

**Query параметри для GET /api/authors/**:
- `skip` (int, default=0) - кількість записів для пропуску
- `limit` (int, default=100) - максимальна кількість записів

### Books (Книги)

| Метод | URL | Опис | Статус код |
|-------|-----|------|------------|
| POST | `/api/books/` | Створити книгу | 201, 400 |
| GET | `/api/books/` | Список книг (пагінація + фільтр) | 200 |
| GET | `/api/books/{id}` | Отримати книгу за ID | 200, 404 |
| GET | `/api/books/author/{author_id}` | Книги автора | 200, 404 |
| PUT | `/api/books/{id}` | Оновити книгу | 200, 404, 400 |
| DELETE | `/api/books/{id}` | Видалити книгу | 204, 404 |

**Query параметри для GET /api/books/**:
- `skip` (int, default=0) - кількість записів для пропуску
- `limit` (int, default=100) - максимальна кількість записів
- `available_only` (bool, default=false) - показати тільки доступні книги

### Users (Користувачі)

| Метод | URL | Опис | Статус код |
|-------|-----|------|------------|
| POST | `/api/users/` | Створити користувача | 201, 400 |
| GET | `/api/users/` | Список користувачів (пагінація) | 200 |
| GET | `/api/users/{id}` | Отримати користувача за ID | 200, 404 |
| PUT | `/api/users/{id}` | Оновити користувача | 200, 404, 400 |
| DELETE | `/api/users/{id}` | Видалити користувача | 204, 404 |

**Query параметри для GET /api/users/**:
- `skip` (int, default=0) - кількість записів для пропуску
- `limit` (int, default=100) - максимальна кількість записів

### Коди відповідей

| Код | Опис |
|-----|------|
| 200 | OK - Успішний запит |
| 201 | Created - Об'єкт створено |
| 204 | No Content - Об'єкт видалено |
| 400 | Bad Request - Невірні дані (дублікат, невірний формат) |
| 404 | Not Found - Об'єкт не знайдено |
| 422 | Validation Error - Помилка валідації Pydantic |

---

## Міграції Alembic

### Що таке Alembic?

**Alembic** - це інструмент для управління міграціями бази даних, який працює з SQLAlchemy. Він дозволяє:
- Автоматично генерувати міграції на основі змін у моделях
- Застосовувати та відкочувати міграції
- Підтримувати версіонування схеми БД
- Працювати з командою (всі мають однакову схему БД)

### Основні команди:

#### Ініціалізація Alembic
```bash
alembic init alembic
```

#### Створення нової міграції (автогенерація)
```bash
alembic revision --autogenerate -m "Опис змін"
```

#### Застосування міграцій
```bash
# Застосувати всі міграції
alembic upgrade head

# Застосувати до конкретної версії
alembic upgrade <revision_id>

# Застосувати наступну міграцію
alembic upgrade +1
```

#### Відкат міграцій
```bash
# Відкотити до попередньої версії
alembic downgrade -1

# Відкотити до конкретної версії
alembic downgrade <revision_id>

# Відкотити всі міграції
alembic downgrade base
```

#### Перегляд історії міграцій
```bash
# Поточна версія
alembic current

# Історія міграцій
alembic history

# Детальна історія
alembic history --verbose
```

### Налаштування для асинхронної роботи

Файл `alembic/env.py` налаштовано для роботи з асинхронним SQLAlchemy:

```python
async def run_async_migrations():
    connectable = async_engine_from_config(
        config.get_section(config.config_ini_section, {}),
        prefix="sqlalchemy.",
        poolclass=pool.NullPool,
    )

    async with connectable.connect() as connection:
        await connection.run_sync(do_run_migrations)

    await connectable.dispose()
```

### Створені міграції

Файл: `alembic/versions/d6fc9d0f54cd_create_initial_tables.py`

Ця міграція створює:
- Таблицю `authors` з індексами
- Таблицю `users` з індексами та unique constraint на email
- Таблицю `books` з індексами, unique constraint на ISBN та FK на authors

---

## Приклади використання

### 1. Створення автора

**Request:**
```bash
curl -X POST "http://localhost:8001/api/authors/" \
  -H "Content-Type: application/json" \
  -d '{
    "first_name": "Тарас",
    "last_name": "Шевченко",
    "birth_date": "1814-03-09",
    "biography": "Український поет, письменник, художник"
  }'
```

**Response (201 Created):**
```json
{
  "first_name": "Тарас",
  "last_name": "Шевченко",
  "birth_date": "1814-03-09",
  "biography": "Український поет, письменник, художник",
  "id": 1
}
```

### 2. Отримання списку авторів

**Request:**
```bash
curl "http://localhost:8001/api/authors/?skip=0&limit=10"
```

**Response (200 OK):**
```json
[
  {
    "first_name": "Тарас",
    "last_name": "Шевченко",
    "birth_date": "1814-03-09",
    "biography": "Український поет, письменник, художник",
    "id": 1
  },
  {
    "first_name": "Леся",
    "last_name": "Українка",
    "birth_date": "1871-02-25",
    "biography": "Українська письменниця, поетеса",
    "id": 2
  }
]
```

### 3. Створення книги

**Request:**
```bash
curl -X POST "http://localhost:8001/api/books/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Кобзар",
    "isbn": "9780123456789",
    "publication_year": 1840,
    "is_available": true,
    "author_id": 1
  }'
```

**Response (201 Created):**
```json
{
  "title": "Кобзар",
  "isbn": "9780123456789",
  "publication_year": 1840,
  "is_available": true,
  "author_id": 1,
  "id": 1
}
```

### 4. Отримання книг конкретного автора

**Request:**
```bash
curl "http://localhost:8001/api/books/author/1"
```

**Response (200 OK):**
```json
[
  {
    "title": "Кобзар",
    "isbn": "9780123456789",
    "publication_year": 1840,
    "is_available": true,
    "author_id": 1,
    "id": 1
  }
]
```

### 5. Фільтрація доступних книг

**Request:**
```bash
curl "http://localhost:8001/api/books/?available_only=true"
```

### 6. Створення користувача

**Request:**
```bash
curl -X POST "http://localhost:8001/api/users/" \
  -H "Content-Type: application/json" \
  -d '{
    "email": "bohdan@example.com",
    "first_name": "Богдан",
    "last_name": "Ткачук",
    "is_active": true
  }'
```

**Response (201 Created):**
```json
{
  "email": "bohdan@example.com",
  "first_name": "Богдан",
  "last_name": "Ткачук",
  "is_active": true,
  "id": 1
}
```

### 7. Оновлення автора

**Request:**
```bash
curl -X PUT "http://localhost:8001/api/authors/1" \
  -H "Content-Type: application/json" \
  -d '{
    "biography": "Український поет, письменник, художник, громадський діяч"
  }'
```

### 8. Видалення книги

**Request:**
```bash
curl -X DELETE "http://localhost:8001/api/books/1"
```

**Response (204 No Content)**

### 9. Помилка: Дублікат ISBN

**Request:**
```bash
curl -X POST "http://localhost:8001/api/books/" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Інша книга",
    "isbn": "9780123456789",
    "publication_year": 2020,
    "author_id": 1
  }'
```

**Response (400 Bad Request):**
```json
{
  "detail": "Книга з ISBN 9780123456789 вже існує"
}
```

### 10. Помилка: Автор не знайдений

**Request:**
```bash
curl "http://localhost:8001/api/authors/999"
```

**Response (404 Not Found):**
```json
{
  "detail": "Автор з ID 999 не знайдений"
}
```

---

## Висновки

У цій лабораторній роботі реалізовано REST API для бібліотечної системи з використанням FastAPI та PostgreSQL. Проєкт включає асинхронну роботу з базою даних через SQLAlchemy 2.0, систему міграцій Alembic, та Repository Pattern для абстракції роботи з даними.

Основні технічні рішення:
- Асинхронний підхід забезпечує високу продуктивність та масштабованість
- Repository Pattern дозволяє легко розширювати функціональність
- Pydantic схеми гарантують валідацію даних на рівні API
- Міграції Alembic забезпечують контрольоване управління схемою БД
- Dependency Injection спрощує тестування та підтримку коду

Проєкт демонструє професійні підходи до розробки веб-застосунків та може використовуватись як основа для реальних систем.

---

## Контрольні питання та відповіді

### 1. Що таке ORM і навіщо воно потрібне?

**ORM (Object-Relational Mapping)** - це техніка програмування, яка дозволяє працювати з базою даних використовуючи об'єкти замість SQL запитів.

**Навіщо потрібно:**
- Абстракція від конкретної БД (легко змінити PostgreSQL на MySQL)
- Зменшення boilerplate коду
- Безпека від SQL injection
- Автоматична типізація
- Зручна робота з відношеннями

**Приклад без ORM:**
```python
cursor.execute("SELECT * FROM authors WHERE id = %s", (author_id,))
result = cursor.fetchone()
author = {"id": result[0], "first_name": result[1], ...}
```

**Приклад з ORM (SQLAlchemy):**
```python
author = await session.execute(select(Author).where(Author.id == author_id))
```

### 2. Чим відрізняється async від sync підходу в роботі з БД?

**Synchronous (блокуючий):**
- Кожен запит до БД блокує thread
- Низька concurrency (10-100 одночасних запитів)
- Прості моделі розробки

**Asynchronous (неблокуючий):**
- Запити не блокують event loop
- Висока concurrency (1000+ одночасних запитів)
- Ефективніше використання ресурсів

**Порівняння:**
```python
# Sync - блокує на 100ms
def get_author(id):
    author = session.query(Author).filter_by(id=id).first()  # Блокує
    return author

# Async - не блокує event loop
async def get_author(id):
    result = await session.execute(select(Author).where(Author.id == id))
    return result.scalar_one_or_none()  # Інші запити можуть виконуватись
```

### 3. Що таке міграції і навіщо вони потрібні?

**Міграції** - це версіоновані зміни схеми бази даних.

**Навіщо потрібні:**
1. **Версіонування схеми** - кожна зміна записується
2. **Командна робота** - всі мають однакову схему
3. **Rollback** - можна відкотити зміни
4. **Production deployment** - безпечне оновлення БД
5. **Історія змін** - видно еволюцію схеми

**Без міграцій:** Кожен розробник вручну змінює БД, виникають конфлікти

**З міграціями:**
```bash
# Developer 1
alembic revision --autogenerate -m "Add biography field"
alembic upgrade head

# Developer 2 (на іншій машині)
git pull
alembic upgrade head  # Автоматично застосує зміни
```

### 4. Що таке Repository Pattern і його переваги?

**Repository Pattern** - патерн, який інкапсулює логіку доступу до даних.

**Переваги:**
1. **Separation of Concerns** - роутери не знають про БД
2. **Reusability** - один раз написали, багато разів використовуємо
3. **Testability** - легко створити mock репозиторії
4. **Flexibility** - легко змінити тип БД

**Без Repository:**
```python
@router.get("/authors/{id}")
async def get_author(id: int, db: AsyncSession = Depends(get_db)):
    # Бізнес-логіка змішана з логікою БД
    result = await db.execute(select(Author).where(Author.id == id))
    author = result.scalar_one_or_none()
    if not author:
        raise HTTPException(404)
    return author
```

**З Repository:**
```python
@router.get("/authors/{id}")
async def get_author(id: int, db: AsyncSession = Depends(get_db)):
    # Чиста бізнес-логіка
    repo = AuthorRepository(db)
    author = await repo.get_by_id(id)
    if not author:
        raise HTTPException(404)
    return author
```

### 5. Чому важлива валідація даних через Pydantic?

**Pydantic** автоматично валідує та перетворює дані.

**Переваги:**
1. **Безпека** - невірні дані не потраплять у БД
2. **Автодокументація** - Swagger автоматично показує схеми
3. **Типізація** - IDE підказує поля та типи
4. **Перетворення** - автоматичне приведення типів
5. **Помилки** - зрозумілі повідомлення про помилки

**Приклад:**
```python
class UserCreate(BaseModel):
    email: EmailStr  # Автоматична валідація email
    first_name: str = Field(min_length=1, max_length=100)
    age: int = Field(ge=0, le=150)

# Спроба створити невірного користувача:
user = UserCreate(
    email="invalid-email",  # ❌ Помилка валідації
    first_name="",          # ❌ Занадто коротке
    age=200                 # ❌ Занадто велике
)
```

---