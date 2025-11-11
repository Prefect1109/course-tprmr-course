"""
Головний файл FastAPI застосунку
Містить всі API ендпоінти для управління завданнями
"""

from typing import Optional
from fastapi import FastAPI, HTTPException, Query, status
from app.schemas import Task, TaskCreate, TaskUpdate
from app.models import db

# Створення FastAPI застосунку з метаданими для документації
app = FastAPI(
    title="Task Manager API",
    description="RESTful API для управління завданнями. Створено в рамках лабораторної роботи №2.",
    version="1.0.0",
    contact={
        "name": "Ткачук Богдан",
        "email": "student@example.com",
    },
)


@app.get(
    "/",
    tags=["Root"],
    summary="Коренева сторінка",
    description="Повертає інформацію про API та посилання на документацію"
)
async def root():
    """
    Кореневий ендпоінт
    Надає базову інформацію про API
    """
    return {
        "message": "Ласкаво просимо до Task Manager API",
        "version": "1.0.0",
        "author": "Ткачук Богдан, КНІТ-63",
        "docs": "/docs",
        "redoc": "/redoc",
        "endpoints": {
            "create_task": "POST /tasks/",
            "get_tasks": "GET /tasks/",
            "get_task": "GET /tasks/{task_id}",
            "update_task": "PUT /tasks/{task_id}",
            "delete_task": "DELETE /tasks/{task_id}",
            "search_tasks": "GET /tasks/search",
            "statistics": "GET /tasks/stats/summary"
        }
    }


@app.post(
    "/tasks/",
    response_model=Task,
    status_code=status.HTTP_201_CREATED,
    tags=["Tasks"],
    summary="Створити нове завдання",
    description="Створює нове завдання з вказаними параметрами та повертає його з присвоєним ID"
)
async def create_task(task: TaskCreate):
    """
    Створити нове завдання

    Args:
        task: дані для створення завдання (title, description, completed)

    Returns:
        Task: створене завдання з унікальним ID

    HTTP статус коди:
        - 201: завдання успішно створено
        - 422: помилка валідації даних
    """
    new_task = db.create(
        title=task.title,
        description=task.description,
        completed=task.completed
    )
    return new_task


@app.get(
    "/tasks/",
    response_model=list[Task],
    tags=["Tasks"],
    summary="Отримати список завдань",
    description="Повертає список всіх завдань з можливістю фільтрації за статусом та пагінації"
)
async def get_tasks(
    skip: int = Query(
        default=0,
        ge=0,
        description="Кількість завдань для пропуску (для пагінації)"
    ),
    limit: int = Query(
        default=100,
        ge=1,
        le=100,
        description="Максимальна кількість завдань у відповіді"
    ),
    completed: Optional[bool] = Query(
        default=None,
        description="Фільтр за статусом виконання (true/false/null для всіх)"
    )
):
    """
    Отримати список завдань

    Args:
        skip: скільки завдань пропустити (пагінація)
        limit: максимальна кількість завдань
        completed: фільтр за статусом (None = всі завдання)

    Returns:
        list[Task]: список завдань

    HTTP статус коди:
        - 200: успішно отримано список
        - 422: невалідні параметри запиту

    Приклади:
        - GET /tasks/ - всі завдання
        - GET /tasks/?completed=true - тільки виконані
        - GET /tasks/?completed=false&limit=10 - перші 10 невиконаних
    """
    tasks = db.get_all(skip=skip, limit=limit, completed=completed)
    return tasks


@app.get(
    "/tasks/search",
    response_model=list[Task],
    tags=["Tasks"],
    summary="Пошук завдань",
    description="Шукає завдання за текстом у назві або описі (без урахування регістру)"
)
async def search_tasks(
    q: str = Query(
        ...,
        min_length=1,
        description="Текст для пошуку в назві або описі завдання"
    )
):
    """
    Пошук завдань за текстом

    Args:
        q: пошуковий запит (мінімум 1 символ)

    Returns:
        list[Task]: список знайдених завдань

    HTTP статус коди:
        - 200: успішний пошук (може повернути порожній список)
        - 422: невалідний пошуковий запит

    Примітка:
        Пошук відбувається за назвою та описом завдання, без урахування регістру

    Приклади:
        - GET /tasks/search?q=FastAPI
        - GET /tasks/search?q=вивчити
    """
    results = db.search(q)
    return results


@app.get(
    "/tasks/{task_id}",
    response_model=Task,
    tags=["Tasks"],
    summary="Отримати завдання за ID",
    description="Повертає конкретне завдання за його унікальним ідентифікатором"
)
async def get_task(task_id: int):
    """
    Отримати завдання за ID

    Args:
        task_id: унікальний ідентифікатор завдання

    Returns:
        Task: знайдене завдання

    Raises:
        HTTPException 404: якщо завдання не знайдено

    HTTP статус коди:
        - 200: завдання знайдено
        - 404: завдання не існує
    """
    task = db.get(task_id)
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Завдання з ID {task_id} не знайдено"
        )
    return task


@app.put(
    "/tasks/{task_id}",
    response_model=Task,
    tags=["Tasks"],
    summary="Оновити завдання",
    description="Оновлює існуюче завдання. Можна оновити як всі поля, так і окремі"
)
async def update_task(task_id: int, task_update: TaskUpdate):
    """
    Оновити завдання

    Args:
        task_id: ID завдання для оновлення
        task_update: нові дані (всі поля опціональні)

    Returns:
        Task: оновлене завдання

    Raises:
        HTTPException 404: якщо завдання не знайдено

    HTTP статус коди:
        - 200: завдання успішно оновлено
        - 404: завдання не існує
        - 422: помилка валідації даних

    Примітка:
        Можна оновити тільки окремі поля, надіславши лише ті, які потрібно змінити
    """
    task = db.update(
        task_id=task_id,
        title=task_update.title,
        description=task_update.description,
        completed=task_update.completed
    )
    if not task:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Завдання з ID {task_id} не знайдено"
        )
    return task


@app.delete(
    "/tasks/{task_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    tags=["Tasks"],
    summary="Видалити завдання",
    description="Видаляє завдання за його ідентифікатором"
)
async def delete_task(task_id: int):
    """
    Видалити завдання

    Args:
        task_id: ID завдання для видалення

    Returns:
        None (статус 204)

    Raises:
        HTTPException 404: якщо завдання не знайдено

    HTTP статус коди:
        - 204: завдання успішно видалено (без тіла відповіді)
        - 404: завдання не існує

    Примітка:
        При успішному видаленні повертається порожня відповідь зі статусом 204
    """
    success = db.delete(task_id)
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Завдання з ID {task_id} не знайдено"
        )
    return None


@app.get(
    "/tasks/stats/summary",
    tags=["Statistics"],
    summary="Отримати статистику завдань",
    description="Повертає статистику: загальна кількість, виконані, невиконані, відсоток виконання"
)
async def get_statistics():
    """
    Отримати статистику завдань

    Returns:
        dict: статистика з наступними полями:
            - total: загальна кількість завдань
            - completed: кількість виконаних завдань
            - pending: кількість невиконаних завдань
            - completion_rate: відсоток виконання (0-100)

    HTTP статус коди:
        - 200: статистика успішно отримана

    Примітка:
        Корисно для відображення загального прогресу виконання завдань
    """
    all_tasks = db.get_all()
    completed_tasks = [task for task in all_tasks if task.completed]
    pending_tasks = [task for task in all_tasks if not task.completed]

    completion_rate = (
        (len(completed_tasks) / len(all_tasks) * 100)
        if all_tasks
        else 0
    )

    return {
        "total": len(all_tasks),
        "completed": len(completed_tasks),
        "pending": len(pending_tasks),
        "completion_rate": round(completion_rate, 2)
    }
