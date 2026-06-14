"""
Модуль содержит маппер UserMapper для преобразования между доменной моделью и моделью данных.
"""

from domain.model.user import User as DomainUser
from datasource.model.user import User as DsUser


class UserMapper:
    """
    Маппер для преобразования пользователей.
    """

    @staticmethod
    def to_domain(ds_user: DsUser) -> DomainUser:
        """
        Преобразует модель данных в доменную модель.

        Аргументы:
            ds_user (User): Модель данных пользователя.

        Возвращает:
            User: Доменная модель пользователя.
        """
        return DomainUser(user_id=ds_user.user_id if hasattr(ds_user, 'user_id') else ds_user.id, login=ds_user.login, password_hash=ds_user.password_hash)

    @staticmethod
    def to_datasource(domain_user: DomainUser) -> DsUser:
        """
        Преобразует доменную модель в модель данных.

        Аргументы:
            domain_user (User): Доменная модель пользователя.

        Возвращает:
            User: Модель данных пользователя.
        """
        return DsUser(user_id=domain_user.get_id(), login=domain_user.get_login(), password_hash=domain_user.get_password_hash())
