"""
Модуль содержит Pydantic-модель User для валидации данных пользователей в API.
"""

from pydantic import BaseModel

class User(BaseModel):
    """
    Модель пользователя для API.
    """
    user_id: str
    login: str