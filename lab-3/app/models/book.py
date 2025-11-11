"""
Модель Book - Книга
"""
from sqlalchemy import Column, Integer, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from app.database import Base


class Book(Base):
    """
    Модель книги

    Attributes:
        id: Унікальний ідентифікатор книги
        title: Назва книги
        isbn: Міжнародний стандартний книжковий номер (унікальний)
        publication_year: Рік публікації
        author_id: ID автора книги (зовнішній ключ)
        is_available: Чи доступна книга для видачі
        author: Зв'язок з автором книги
    """
    __tablename__ = "books"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False, index=True)
    isbn = Column(String(13), unique=True, nullable=False, index=True)
    publication_year = Column(Integer, nullable=False)
    is_available = Column(Boolean, default=True, nullable=False)
    author_id = Column(Integer, ForeignKey("authors.id", ondelete="CASCADE"), nullable=False)

    # Relationship з Author моделлю
    author = relationship("Author", back_populates="books")

    def __repr__(self):
        return f"<Book(id={self.id}, title='{self.title}', isbn='{self.isbn}')>"
