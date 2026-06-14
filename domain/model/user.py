"""
Модуль содержит доменную модель User, представляющую пользователя системы.
"""

import uuid

class User:
    """
    Доменная модель пользователя.
    
    Назначение:
    Класс представляет сущность пользователя с его уникальным идентификатором, логином и хэшем пароля.
    """

    def __init__(self, user_id: str = None, login: str = None, password_hash: str = None):
        """
        Инициализирует пользователя.

        Аргументы:
            user_id (str): Уникальный идентификатор пользователя (UUID). Если None, генерируется новый.
            login (str): Логин пользователя.
            password_hash (str): Хэш пароля пользователя.
        """
        self.user_id = user_id or str(uuid.uuid4())
        self.login = login
        self.password_hash = password_hash

    def get_id(self) -> str:
        """
        Возвращает уникальный идентификатор пользователя.

        Возвращает:
            str: UUID пользователя.
        """
        return self.user_id

    def get_login(self) -> str:
        """
        Возвращает логин пользователя.

        Возвращает:
            str: Логин пользователя.
        """
        return self.login

    def get_password_hash(self) -> str:
        """
        Возвращает хэш пароля пользователя.

        Возвращает:
            str: Хэш пароля.
        """
        return self.password_hash