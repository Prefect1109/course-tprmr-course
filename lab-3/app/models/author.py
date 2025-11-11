"""
Модель Author - Автор книги
"""
from sqlalchemy import Column, Integer, String, Date, Text
from sqlalchemy.orm import relationship
from app.database import Base


class Author(Base):
    """
    Модель автора книги

    Attributes:
        id: Унікальний ідентифікатор автора
        first_name: Ім'я автора
        last_name: Прізвище автора
        birth_date: Дата народження
        biography: Біографія автора
        books: Зв'язок з книгами цього автора
    """
    __tablename__ = "authors"

    id = Column(Integer, primary_key=True, index=True)
    first_name = Column(String(100), nullable=False, index=True)
    last_name = Column(String(100), nullable=False, index=True)
    birth_date = Column(Date, nullable=True)
    biography = Column(Text, nullable=True)

    # Relationship з Book моделлю
    books = relationship("Book", back_populates="author", cascade="all, delete-orphan")

    def __repr__(self):
        return f"<Author(id={self.id}, name='{self.first_name} {self.last_name}')>"
