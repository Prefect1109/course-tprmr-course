"""
Репозиторій для роботи з моделлю User
"""
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.user import User
from app.repositories.base import BaseRepository


class UserRepository(BaseRepository[User]):
    """
    Репозиторій для роботи з користувачами
    Наслідує базові CRUD операції та додає спеціалізовані методи
    """

    def __init__(self, db: AsyncSession):
        """
        Ініціалізація репозиторію користувачів

        Args:
            db: Асинхронна сесія бази даних
        """
        super().__init__(User, db)

    async def get_by_email(self, email: str) -> Optional[User]:
        """
        Знайти користувача за email

        Args:
            email: Email користувача

        Returns:
            Об'єкт User або None
        """
        result = await self.db.execute(
            select(User).where(User.email == email)
        )
        return result.scalar_one_or_none()
