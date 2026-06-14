"""
Модуль содержит интерфейс UserService для бизнес-логики, связанной с пользователями.
"""

from abc import ABC, abstractmethod
from domain.model.user import User

class UserService(ABC):
    """
    Абстрактный интерфейс для сервиса пользователей.
    """

    @abstractmethod
    def register(self, login: str, password: str) -> bool:
        """
        Регистрирует нового пользователя.

        Аргументы:
            login (str): Логин пользователя.
            password (str): Пароль пользователя.

        Возвращает:
            bool: True, если регистрация успешна.
        """
        pass

{"text": "    @abstractmethod\n    def authenticate(self, login: str, password: str) -> str:\n        \"\"\"\n        Аутентифицирует пользователя по логину и паролю.\n\n        Аргументы:\n            login (str): Логин пользователя.\n            password (str): Пароль пользователя.\n\n        Возвращает:\n            str: UUID пользователя, если аутентификация успешна, иначе None.\n        \"\"\"\n        pass\n\n    @abstractmethod\n    def get_user_by_id(self, user_id: str):\n        \"\"\"\n        Получает пользователя по его UUID.\n\n        Аргументы:\n            user_id (str): UUID пользователя.\n\n        Возвращает:\n            User или None: Доменная модель пользователя, если найден, иначе None.\n        \"\"\"\n        pass"}