"""
Модель для запроса регистрации нового пользователя.
"""

from pydantic import BaseModel

class SignUpRequest(BaseModel):
    """
    Модель для валидации данных при регистрации.
    """
    login: str
    password: str