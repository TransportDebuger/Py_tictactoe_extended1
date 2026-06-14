"""
Модуль содержит реализацию UserServiceImpl для бизнес-логики пользователей.
"""

import bcrypt
from domain.service.user_service import UserService
from datasource.repository.user_repository import UserRepository
from domain.model.user import User


class UserServiceImpl(UserService):
    """
    Реализация сервиса пользователей.
    """

    def __init__(self, user_repository: UserRepository):
        """
        Инициализирует сервис.

        Аргументы:
            user_repository (UserRepository): Репозиторий для работы с пользователями.
        """
        self.user_repository = user_repository

    def register(self, login: str, password: str) -> bool:
        """
        Регистрирует нового пользователя. Хэширует пароль с помощью bcrypt.

        Аргументы:
            login (str): Логин пользователя.
            password (str): Пароль пользователя.

        Возвращает:
            bool: True, если регистрация успешна (пользователь создан).
        """
        # Проверяем, существует ли пользователь с таким логином
        existing_user = self.user_repository.find_by_login(login)
        if existing_user is not None:
            return False # Пользователь уже существует

        # Хэшируем пароль
        password_hash = bcrypt.hashpw(password.encode('utf-8'), bcrypt.gensalt()).decode('utf-8')

        # Создаем и сохраняем пользователя
        new_user = User(login=login, password_hash=password_hash)
        self.user_repository.save_user(new_user)
        return True

    def authenticate(self, login: str, password: str) -> str:
        """
        Аутентифицирует пользователя. Проверяет хэш пароля с помощью bcrypt.

        Аргументы:
            login (str): Логин пользователя.
            password (str): Пароль пользователя.

        Возвращает:
            str: UUID пользователя, если аутентификация успешна, иначе None.
        """
        user = self.user_repository.find_by_login(login)
        if user is None:
            return None
        
        # Проверяем хэш пароля
        if bcrypt.checkpw(password.encode('utf-8'), user.get_password_hash().encode('utf-8')):
            return user.get_id()
        return None

    def get_user_by_id(self, user_id: str):
        """
        Получает пользователя по его UUID.

        Аргументы:
            user_id (str): UUID пользователя.

        Возвращает:
            User или None: Доменная модель пользователя, если найден, иначе None.
        """
        return self.user_repository.find_by_id(user_id)
