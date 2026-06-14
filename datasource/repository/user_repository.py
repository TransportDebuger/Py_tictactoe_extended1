"""
Модуль содержит репозиторий UserRepository для работы с пользователями в базе данных.
"""

from sqlalchemy.exc import SQLAlchemyError
from datasource.repository.postgres.alchemy_base import Session
from datasource.repository.postgres.models import UserEntity
from datasource.model.user import User as DsUser
from datasource.mapper.user_mapper import UserMapper

class UserRepository:
    """
    Репозиторий для операций с пользователями.
    """

    def __init__(self):
        """
        Инициализирует репозиторий.
        """
        self.mapper = UserMapper()

    def _get_session(self):
        """
        Возвращает сессию SQLAlchemy.
        """
        return Session()

    def save_user(self, domain_user: 'domain.model.user.User'):
        """
        Сохраняет пользователя в базу данных.

        Аргументы:
            domain_user (User): Доменная модель пользователя.
        """
        session = self._get_session()
        try:
            ds_user = self.mapper.to_datasource(domain_user)
            db_user = UserEntity(id=ds_user.user_id, login=ds_user.login, password_hash=ds_user.password_hash)
            session.add(db_user)
            session.commit()
        except SQLAlchemyError as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def find_by_login(self, login: str) -> 'domain.model.user.User':
        """
        Находит пользователя по логину.

        Аргументы:
            login (str): Логин пользователя.

        Возвращает:
            User or None: Доменная модель пользователя, если найден.
        """
        session = self._get_session()
        try:
            db_user = session.query(UserEntity).filter(UserEntity.login == login).first()
            if db_user is None:
                return None
            return self.mapper.to_domain(db_user)
        except SQLAlchemyError as e:
            raise e
        finally:
            session.close()

    def find_by_id(self, user_id: str) -> 'domain.model.user.User':
        """
        Находит пользователя по его UUID.

        Аргументы:
            user_id (str): UUID пользователя.

        Возвращает:
            User or None: Доменная модель пользователя, если найден.
        """
        session = self._get_session()
        try:
            db_user = session.query(UserEntity).filter(UserEntity.id == user_id).first()
            if db_user is None:
                return None
            return self.mapper.to_domain(db_user)
        except SQLAlchemyError as e:
            raise e
        finally:
            session.close()
