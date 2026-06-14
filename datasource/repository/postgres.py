# Этот файл служит для удобства импорта
# from src.datasource.repository.postgres import GameRepository

from .postgres.alchemy_base import Base, engine, Session
from .postgres.models import UserEntity, GameEntity

# Создаем таблицы, если они не существуют
Base.metadata.create_all(bind=engine)