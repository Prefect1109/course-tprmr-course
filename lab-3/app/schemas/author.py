"""
Pydantic схеми для моделі Author
"""
from datetime import date
from typing import Optional
from pydantic import BaseModel, Field


class AuthorBase(BaseModel):
    """Базова схема автора - спільні поля"""
    first_name: str = Field(..., min_length=1, max_length=100, description="Ім'я автора")
    last_name: str = Field(..., min_length=1, max_length=100, description="Прізвище автора")
    birth_date: Optional[date] = Field(None, description="Дата народження")
    biography: Optional[str] = Field(None, description="Біографія автора")


class AuthorCreate(AuthorBase):
    """Схема для створення автора"""
    pass


class AuthorUpdate(BaseModel):
    """Схема для оновлення автора - всі поля опціональні"""
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    birth_date: Optional[date] = None
    biography: Optional[str] = None


class AuthorResponse(AuthorBase):
    """Схема для відповіді API - включає id"""
    id: int

    class Config:
        from_attributes = True  # Дозволяє створювати з ORM об'єктів
