"""
Репозиторій для роботи з моделлю Book
"""
from typing import Optional, List
from sqlalchemy import select
from sqlalchemy.orm import selectinload
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.book import Book
from app.repositories.base import BaseRepository


class BookRepository(BaseRepository[Book]):
    """
    Репозиторій для роботи з книгами
    Наслідує базові CRUD операції та додає спеціалізовані методи
    """

    def __init__(self, db: AsyncSession):
        """
        Ініціалізація репозиторію книг

        Args:
            db: Асинхронна сесія бази даних
        """
        super().__init__(Book, db)

    async def get_by_isbn(self, isbn: str) -> Optional[Book]:
        """
        Знайти книгу за ISBN кодом

        Args:
            isbn: ISBN код книги

        Returns:
            Об'єкт Book або None
        """
        result = await self.db.execute(
            select(Book).where(Book.isbn == isbn)
        )
        return result.scalar_one_or_none()

    async def get_available_books(self, skip: int = 0, limit: int = 100) -> List[Book]:
        """
        Отримати список доступних книг

        Args:
            skip: Кількість записів для пропуску
            limit: Максимальна кількість записів

        Returns:
            Список доступних книг
        """
        result = await self.db.execute(
            select(Book)
            .where(Book.is_available == True)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())

    async def get_books_by_author(self, author_id: int, skip: int = 0, limit: int = 100) -> List[Book]:
        """
        Отримати книги конкретного автора з eager loading

        Args:
            author_id: ID автора
            skip: Кількість записів для пропуску
            limit: Максимальна кількість записів

        Returns:
            Список книг автора
        """
        result = await self.db.execute(
            select(Book)
            .options(selectinload(Book.author))  # Eager loading автора
            .where(Book.author_id == author_id)
            .offset(skip)
            .limit(limit)
        )
        return list(result.scalars().all())
