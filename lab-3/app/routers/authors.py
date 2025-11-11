"""
API ендпоінти для роботи з авторами
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.author import Author
from app.schemas.author import AuthorCreate, AuthorUpdate, AuthorResponse
from app.repositories.author import AuthorRepository

router = APIRouter(
    prefix="/authors",
    tags=["authors"],
)


@router.post("/", response_model=AuthorResponse, status_code=status.HTTP_201_CREATED)
async def create_author(
    author_data: AuthorCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Створити нового автора

    Args:
        author_data: Дані нового автора
        db: Сесія бази даних

    Returns:
        Створений автор

    Raises:
        HTTPException: 400 якщо автор з таким іменем вже існує
    """
    repo = AuthorRepository(db)

    # Перевірка на дублікат
    existing_author = await repo.get_by_name(
        author_data.first_name,
        author_data.last_name
    )
    if existing_author:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Автор {author_data.first_name} {author_data.last_name} вже існує"
        )

    # Створення нового автора
    author = Author(**author_data.model_dump())
    return await repo.create(author)


@router.get("/", response_model=List[AuthorResponse])
async def get_authors(
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """
    Отримати список авторів з пагінацією

    Args:
        skip: Кількість записів для пропуску
        limit: Максимальна кількість записів
        db: Сесія бази даних

    Returns:
        Список авторів
    """
    repo = AuthorRepository(db)
    return await repo.get_all(skip=skip, limit=limit)


@router.get("/{author_id}", response_model=AuthorResponse)
async def get_author(
    author_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Отримати автора за ID

    Args:
        author_id: ID автора
        db: Сесія бази даних

    Returns:
        Автор

    Raises:
        HTTPException: 404 якщо автор не знайдений
    """
    repo = AuthorRepository(db)
    author = await repo.get_by_id(author_id)
    if not author:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Автор з ID {author_id} не знайдений"
        )
    return author


@router.put("/{author_id}", response_model=AuthorResponse)
async def update_author(
    author_id: int,
    author_data: AuthorUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Оновити дані автора

    Args:
        author_id: ID автора
        author_data: Нові дані автора
        db: Сесія бази даних

    Returns:
        Оновлений автор

    Raises:
        HTTPException: 404 якщо автор не знайдений
    """
    repo = AuthorRepository(db)
    author = await repo.get_by_id(author_id)
    if not author:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Автор з ID {author_id} не знайдений"
        )

    # Оновлення полів
    update_data = author_data.model_dump(exclude_unset=True)
    for field, value in update_data.items():
        setattr(author, field, value)

    return await repo.update(author)


@router.delete("/{author_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_author(
    author_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Видалити автора

    Args:
        author_id: ID автора
        db: Сесія бази даних

    Raises:
        HTTPException: 404 якщо автор не знайдений
    """
    repo = AuthorRepository(db)
    deleted = await repo.delete(author_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Автор з ID {author_id} не знайдений"
        )
