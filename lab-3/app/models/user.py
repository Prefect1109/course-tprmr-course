"""
Модель User - Користувач бібліотеки
"""
from sqlalchemy import Column, Integer, String, Boolean
from app.database import Base


class User(Base):
    """
    Модель користувача бібліотеки

    Attributes:
        id: Унікальний ідентифікатор користувача
        email: Email користувача (унікальний)
        first_name: Ім'я користувача
        last_name: Прізвище користувача
        is_active: Чи активний користувач
    """
    __tablename__ = "users"

    id = Column(Integer, primary_key=True, index=True)
    email = Column(String(255), unique=True, nullable=False, index=True)
    first_name = Column(String(100), nullable=False)
    last_name = Column(String(100), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)

    def __repr__(self):
        return f"<User(id={self.id}, email='{self.email}')>"
