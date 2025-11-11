"""
Library API - Головний файл застосунку
Бібліотечна система з підтримкою авторів, книг та користувачів

Лабораторна робота 3
Студент: Ткачук Богдан
Група: КНІТ-63
"""
from fastapi import FastAPI
from app.routers import authors, books, users

# Створення FastAPI застосунку
app = FastAPI(
    title="Library API",
    description="API для управління бібліотечною системою з підтримкою авторів, книг та користувачів",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# Підключення роутерів
app.include_router(authors.router, prefix="/api")
app.include_router(books.router, prefix="/api")
app.include_router(users.router, prefix="/api")


@app.get("/")
async def root():
    """
    Головна сторінка API

    Returns:
        Привітальне повідомлення
    """
    return {
        "message": "Library API - Бібліотечна система",
        "version": "1.0.0",
        "docs": "/docs",
        "endpoints": {
            "authors": "/api/authors",
            "books": "/api/books",
            "users": "/api/users"
        }
    }


@app.get("/health")
async def health_check():
    """
    Перевірка стану сервера

    Returns:
        Статус здоров'я сервера
    """
    return {
        "status": "healthy",
        "service": "Library API"
    }
