"""
Базовий репозиторій з Generic типізацією
Реалізує основні CRUD операції для всіх моделей
"""
from typing import Generic, TypeVar, Type, Optional, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from sqlalchemy.orm import DeclarativeMeta

# TypeVar для Generic типізації моделей
ModelType = TypeVar("ModelType", bound=DeclarativeMeta)


class BaseRepository(Generic[ModelType]):
    """
    Базовий репозиторій з основними CRUD операціями

    Attributes:
        model: SQLAlchemy модель
        db: Асинхронна сесія бази даних
    """

    def __init__(self, model: Type[ModelType], db: AsyncSession):
        """
        Ініціалізація репозиторію

        Args:
            model: Клас моделі SQLAlchemy
            db: Асинхронна сесія бази даних
        """
        self.model = model
        self.db = db

    async def get_by_id(self, id: int) -> Optional[ModelType]:
        """
        Отримати об'єкт за ID

        Args:
            id: Ідентифікатор об'єкта

        Returns:
            Об'єкт моделі або None
        """
        result = await self.db.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> List[ModelType]:
        """
        Отримати список об'єктів з пагінацією

        Args:
            skip: Кількість записів для пропуску
            limit: Максимальна кількість записів

        Returns:
            Список об'єктів моделі
        """
        result = await self.db.execute(
            select(self.model).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, obj: ModelType) -> ModelType:
        """
        Створити новий об'єкт

        Args:
            obj: Об'єкт для створення

        Returns:
            Створений об'єкт
        """
        self.db.add(obj)
        await self.db.commit()
        await self.db.refresh(obj)
        return obj

    async def update(self, obj: ModelType) -> ModelType:
        """
        Оновити існуючий об'єкт

        Args:
            obj: Об'єкт для оновлення

        Returns:
            Оновлений об'єкт
        """
        self.db.add(obj)
        await self.db.commit()
        await self.db.refresh(obj)
        return obj

    async def delete(self, id: int) -> bool:
        """
        Видалити об'єкт за ID

        Args:
            id: Ідентифікатор об'єкта для видалення

        Returns:
            True якщо об'єкт видалено, False якщо не знайдено
        """
        obj = await self.get_by_id(id)
        if obj:
            await self.db.delete(obj)
            await self.db.commit()
            return True
        return False
