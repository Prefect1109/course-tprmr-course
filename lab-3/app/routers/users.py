"""
API ендпоінти для роботи з користувачами
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.user import User
from app.schemas.user import UserCreate, UserUpdate, UserResponse
from app.repositories.user import UserRepository

router = APIRouter(
    prefix="/users",
    tags=["users"],
)


@router.post("/", response_model=UserResponse, status_code=status.HTTP_201_CREATED)
async def create_user(
    user_data: UserCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Створити нового користувача

    Args:
        user_data: Дані нового користувача
        db: Сесія бази даних

    Returns:
        Створений користувач

    Raises:
        HTTPException: 400 якщо користувач з таким email вже існує
    """
    repo = UserRepository(db)

    # Перевірка унікальності email
    existing_user = await repo.get_by_email(user_data.email)
    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Користувач з email {user_data.email} вже існує"
        )

    # Створення нового користувача
    user = User(**user_data.model_dump())
    return await repo.create(user)


@router.get("/", response_model=List[UserResponse])
async def get_users(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """
    Отримати список користувачів з пагінацією

    Args:
        skip: Кількість записів для пропуску
        limit: Максимальна кількість записів
        db: Сесія бази даних

    Returns:
        Список користувачів
    """
    repo = UserRepository(db)
    return await repo.get_all(skip=skip, limit=limit)


@router.get("/{user_id}", response_model=UserResponse)
async def get_user(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Отримати користувача за ID

    Args:
        user_id: ID користувача
        db: Сесія бази даних

    Returns:
        Користувач

    Raises:
        HTTPException: 404 якщо користувач не знайдений
    """
    repo = UserRepository(db)
    user = await repo.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Користувач з ID {user_id} не знайдений"
        )
    return user


@router.put("/{user_id}", response_model=UserResponse)
async def update_user(
    user_id: int,
    user_data: UserUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Оновити дані користувача

    Args:
        user_id: ID користувача
        user_data: Нові дані користувача
        db: Сесія бази даних

    Returns:
        Оновлений користувач

    Raises:
        HTTPException: 404 якщо користувач не знайдений, 400 якщо email вже існує
    """
    repo = UserRepository(db)
    user = await repo.get_by_id(user_id)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Користувач з ID {user_id} не знайдений"
        )

    # Перевірка email при оновленні
    update_data = user_data.model_dump(exclude_unset=True)
    if "email" in update_data:
        existing_user = await repo.get_by_email(update_data["email"])
        if existing_user and existing_user.id != user_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Користувач з email {update_data['email']} вже існує"
            )

    # Оновлення полів
    for field, value in update_data.items():
        setattr(user, field, value)

    return await repo.update(user)


@router.delete("/{user_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_user(
    user_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Видалити користувача

    Args:
        user_id: ID користувача
        db: Сесія бази даних

    Raises:
        HTTPException: 404 якщо користувач не знайдений
    """
    repo = UserRepository(db)
    deleted = await repo.delete(user_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Користувач з ID {user_id} не знайдений"
        )
