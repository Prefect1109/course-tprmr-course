"""
Налаштування асинхронного підключення до бази даних
Використовує SQLAlchemy 2.0 з asyncpg драйвером для PostgreSQL
"""
from sqlalchemy.ext.asyncio import AsyncSession, create_async_engine, async_sessionmaker
from sqlalchemy.orm import declarative_base
from app.config import settings

# Створення асинхронного движка бази даних
# echo=True виводить SQL запити в консоль (корисно для розробки)
# pool_size - кількість постійних з'єднань у пулі
# max_overflow - максимальна кількість додаткових з'єднань
engine = create_async_engine(
    settings.database_url,
    echo=True,
    pool_size=10,
    max_overflow=20,
)

# Фабрика для створення асинхронних сесій
# expire_on_commit=False - об'єкти залишаються доступними після commit
AsyncSessionLocal = async_sessionmaker(
    engine,
    class_=AsyncSession,
    expire_on_commit=False,
)

# Базовий клас для всіх ORM моделей
Base = declarative_base()


async def get_db() -> AsyncSession:
    """
    Dependency Injection функція для отримання сесії бази даних
    Використовується в роутерах через Depends(get_db)

    Yields:
        AsyncSession: Асинхронна сесія бази даних
    """
    async with AsyncSessionLocal() as session:
        try:
            yield session
        finally:
            await session.close()
