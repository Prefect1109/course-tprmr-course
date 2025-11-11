"""
Pydantic схеми для моделі Book
"""
from typing import Optional
from pydantic import BaseModel, Field


class BookBase(BaseModel):
    """Базова схема книги - спільні поля"""
    title: str = Field(..., min_length=1, max_length=200, description="Назва книги")
    isbn: str = Field(..., min_length=10, max_length=13, description="ISBN код")
    publication_year: int = Field(..., ge=1000, le=2100, description="Рік публікації")
    is_available: bool = Field(default=True, description="Чи доступна книга")
    author_id: int = Field(..., gt=0, description="ID автора")


class BookCreate(BookBase):
    """Схема для створення книги"""
    pass


class BookUpdate(BaseModel):
    """Схема для оновлення книги - всі поля опціональні"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    isbn: Optional[str] = Field(None, min_length=10, max_length=13)
    publication_year: Optional[int] = Field(None, ge=1000, le=2100)
    is_available: Optional[bool] = None
    author_id: Optional[int] = Field(None, gt=0)


class BookResponse(BookBase):
    """Схема для відповіді API - включає id"""
    id: int

    class Config:
        from_attributes = True  # Дозволяє створювати з ORM об'єктів
