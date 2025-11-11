"""
API ендпоінти для роботи з книгами
"""
from typing import List
from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession

from app.database import get_db
from app.models.book import Book
from app.schemas.book import BookCreate, BookUpdate, BookResponse
from app.repositories.book import BookRepository
from app.repositories.author import AuthorRepository

router = APIRouter(
    prefix="/books",
    tags=["books"],
)


@router.post("/", response_model=BookResponse, status_code=status.HTTP_201_CREATED)
async def create_book(
    book_data: BookCreate,
    db: AsyncSession = Depends(get_db)
):
    """
    Створити нову книгу

    Args:
        book_data: Дані нової книги
        db: Сесія бази даних

    Returns:
        Створена книга

    Raises:
        HTTPException: 400 якщо книга з таким ISBN вже існує або автор не існує
    """
    repo = BookRepository(db)
    author_repo = AuthorRepository(db)

    # Перевірка існування автора
    author = await author_repo.get_by_id(book_data.author_id)
    if not author:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Автор з ID {book_data.author_id} не знайдений"
        )

    # Перевірка унікальності ISBN
    existing_book = await repo.get_by_isbn(book_data.isbn)
    if existing_book:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Книга з ISBN {book_data.isbn} вже існує"
        )

    # Створення нової книги
    book = Book(**book_data.model_dump())
    return await repo.create(book)


@router.get("/", response_model=List[BookResponse])
async def get_books(
    skip: int = 0,
    limit: int = 100,
    available_only: bool = Query(False, description="Показати тільки доступні книги"),
    db: AsyncSession = Depends(get_db)
):
    """
    Отримати список книг з пагінацією та фільтрацією

    Args:
        skip: Кількість записів для пропуску
        limit: Максимальна кількість записів
        available_only: Фільтр для доступних книг
        db: Сесія бази даних

    Returns:
        Список книг
    """
    repo = BookRepository(db)
    if available_only:
        return await repo.get_available_books(skip=skip, limit=limit)
    return await repo.get_all(skip=skip, limit=limit)


@router.get("/{book_id}", response_model=BookResponse)
async def get_book(
    book_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Отримати книгу за ID

    Args:
        book_id: ID книги
        db: Сесія бази даних

    Returns:
        Книга

    Raises:
        HTTPException: 404 якщо книга не знайдена
    """
    repo = BookRepository(db)
    book = await repo.get_by_id(book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Книга з ID {book_id} не знайдена"
        )
    return book


@router.get("/author/{author_id}", response_model=List[BookResponse])
async def get_books_by_author(
    author_id: int,
    skip: int = 0,
    limit: int = 100,
    db: AsyncSession = Depends(get_db)
):
    """
    Отримати книги конкретного автора

    Args:
        author_id: ID автора
        skip: Кількість записів для пропуску
        limit: Максимальна кількість записів
        db: Сесія бази даних

    Returns:
        Список книг автора

    Raises:
        HTTPException: 404 якщо автор не знайдений
    """
    author_repo = AuthorRepository(db)
    author = await author_repo.get_by_id(author_id)
    if not author:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Автор з ID {author_id} не знайдений"
        )

    repo = BookRepository(db)
    return await repo.get_books_by_author(author_id, skip=skip, limit=limit)


@router.put("/{book_id}", response_model=BookResponse)
async def update_book(
    book_id: int,
    book_data: BookUpdate,
    db: AsyncSession = Depends(get_db)
):
    """
    Оновити дані книги

    Args:
        book_id: ID книги
        book_data: Нові дані книги
        db: Сесія бази даних

    Returns:
        Оновлена книга

    Raises:
        HTTPException: 404 якщо книга не знайдена, 400 якщо ISBN вже існує
    """
    repo = BookRepository(db)
    book = await repo.get_by_id(book_id)
    if not book:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Книга з ID {book_id} не знайдена"
        )

    # Перевірка ISBN при оновленні
    update_data = book_data.model_dump(exclude_unset=True)
    if "isbn" in update_data:
        existing_book = await repo.get_by_isbn(update_data["isbn"])
        if existing_book and existing_book.id != book_id:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Книга з ISBN {update_data['isbn']} вже існує"
            )

    # Перевірка існування автора при оновленні
    if "author_id" in update_data:
        author_repo = AuthorRepository(db)
        author = await author_repo.get_by_id(update_data["author_id"])
        if not author:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Автор з ID {update_data['author_id']} не знайдений"
            )

    # Оновлення полів
    for field, value in update_data.items():
        setattr(book, field, value)

    return await repo.update(book)


@router.delete("/{book_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_book(
    book_id: int,
    db: AsyncSession = Depends(get_db)
):
    """
    Видалити книгу

    Args:
        book_id: ID книги
        db: Сесія бази даних

    Raises:
        HTTPException: 404 якщо книга не знайдена
    """
    repo = BookRepository(db)
    deleted = await repo.delete(book_id)
    if not deleted:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Книга з ID {book_id} не знайдена"
        )
