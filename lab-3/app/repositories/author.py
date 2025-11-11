"""
Репозиторій для роботи з моделлю Author
"""
from typing import Optional
from sqlalchemy import select, and_
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.author import Author
from app.repositories.base import BaseRepository


class AuthorRepository(BaseRepository[Author]):
    """
    Репозиторій для роботи з авторами
    Наслідує базові CRUD операції та додає спеціалізовані методи
    """

    def __init__(self, db: AsyncSession):
        """
        Ініціалізація репозиторію авторів

        Args:
            db: Асинхронна сесія бази даних
        """
        super().__init__(Author, db)

    async def get_by_name(self, first_name: str, last_name: str) -> Optional[Author]:
        """
        Знайти автора за ім'ям та прізвищем

        Args:
            first_name: Ім'я автора
            last_name: Прізвище автора

        Returns:
            Об'єкт Author або None
        """
        result = await self.db.execute(
            select(Author).where(
                and_(
                    Author.first_name == first_name,
                    Author.last_name == last_name
                )
            )
        )
        return result.scalar_one_or_none()
