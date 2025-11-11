"""
Pydantic схеми для валідації даних
"""
from app.schemas.author import AuthorBase, AuthorCreate, AuthorUpdate, AuthorResponse
from app.schemas.book import BookBase, BookCreate, BookUpdate, BookResponse
from app.schemas.user import UserBase, UserCreate, UserUpdate, UserResponse

__all__ = [
    "AuthorBase", "AuthorCreate", "AuthorUpdate", "AuthorResponse",
    "BookBase", "BookCreate", "BookUpdate", "BookResponse",
    "UserBase", "UserCreate", "UserUpdate", "UserResponse",
]
