"""
Pydantic схеми для валідації даних API
Описують структуру даних для запитів та відповідей
"""

from pydantic import BaseModel, Field
from typing import Optional


class TaskBase(BaseModel):
    """
    Базова схема для завдання
    Містить спільні поля для всіх операцій
    """
    title: str = Field(
        ...,
        min_length=1,
        max_length=100,
        description="Назва завдання"
    )
    description: str = Field(
        ...,
        min_length=1,
        max_length=500,
        description="Опис завдання"
    )
    completed: bool = Field(
        default=False,
        description="Статус виконання завдання"
    )


class TaskCreate(TaskBase):
    """
    Схема для створення нового завдання
    Клієнт надсилає ці дані при POST запиті
    """
    pass


class TaskUpdate(BaseModel):
    """
    Схема для оновлення завдання
    Всі поля є опціональними - можна оновити тільки окремі поля
    """
    title: Optional[str] = Field(
        None,
        min_length=1,
        max_length=100,
        description="Нова назва завдання"
    )
    description: Optional[str] = Field(
        None,
        min_length=1,
        max_length=500,
        description="Новий опис завдання"
    )
    completed: Optional[bool] = Field(
        None,
        description="Новий статус виконання"
    )


class Task(TaskBase):
    """
    Повна схема завдання для відповідей API
    Включає автоматично згенерований ідентифікатор
    """
    id: int = Field(
        ...,
        description="Унікальний ідентифікатор завдання"
    )

    class Config:
        """
        Конфігурація Pydantic моделі
        json_schema_extra містить приклади для автоматичної документації
        """
        json_schema_extra = {
            "example": {
                "id": 1,
                "title": "Вивчити FastAPI",
                "description": "Пройти базовий курс FastAPI та створити перший проєкт",
                "completed": False
            }
        }
