"""
Модуль содержит модель данных User для слоя источника данных.
"""

class User:
    """
    Модель данных пользователя на уровне источника данных.
    
    Назначение:
    DTO для представления пользователя при взаимодействии с базой данных.
    """

    def __init__(self, user_id: str = None, login: str = None, password_hash: str = None):
        """
        Инициализирует модель пользователя.

        Аргументы:
            user_id (str): Уникальный идентификатор пользователя.
            login (str): Логин пользователя.
            password_hash (str): Хэш пароля пользователя.
        """
        self.user_id = user_id
        self.login = login
        self.password_hash = password_hash

    def to_dict(self) -> dict:
        """
        Преобразует модель в словарь.

        Возвращает:
            dict: Словарь с полями user_id, login, password_hash.
        """
        return {
            "user_id": self.user_id,
            "login": self.login,
            "password_hash": self.password_hash
        }

    @classmethod
    def from_dict(cls, data: dict):
        """
        Создает экземпляр из словаря.

        Аргументы:
            data (dict): Словарь с полями user_id, login, password_hash.

        Возвращает:
            User: Новый экземпляр класса.
        """
        return cls(
            user_id=data.get("user_id"),
            login=data.get("login"),
            password_hash=data.get("password_hash")
        )