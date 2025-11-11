"""
Pydantic схеми для моделі User
"""
from typing import Optional
from pydantic import BaseModel, Field, EmailStr


class UserBase(BaseModel):
    """Базова схема користувача - спільні поля"""
    email: EmailStr = Field(..., description="Email користувача")
    first_name: str = Field(..., min_length=1, max_length=100, description="Ім'я користувача")
    last_name: str = Field(..., min_length=1, max_length=100, description="Прізвище користувача")
    is_active: bool = Field(default=True, description="Чи активний користувач")


class UserCreate(UserBase):
    """Схема для створення користувача"""
    pass


class UserUpdate(BaseModel):
    """Схема для оновлення користувача - всі поля опціональні"""
    email: Optional[EmailStr] = None
    first_name: Optional[str] = Field(None, min_length=1, max_length=100)
    last_name: Optional[str] = Field(None, min_length=1, max_length=100)
    is_active: Optional[bool] = None


class UserResponse(UserBase):
    """Схема для відповіді API - включає id"""
    id: int

    class Config:
        from_attributes = True  # Дозволяє створювати з ORM об'єктів
