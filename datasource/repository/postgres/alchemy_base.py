from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, scoped_session
import os
from dotenv import load_dotenv

# Загружаем переменные окружения из .env файла
# Ищем файл .env в корневой директории проекта (три уровня вверх от alchemy_base.py)
current_dir = os.path.dirname(os.path.abspath(__file__))
# alchemy_base.py находится в src/datasource/repository/postgres/
# Корень проекта: src/../../../ = Core course/AP1_Py_T04B.ID_1421508-1
project_dir = os.path.abspath(os.path.join(current_dir, '..', '..', '..', '..'))
env_path = os.path.join(project_dir, '.env')
load_dotenv(env_path)

# Формируем строку подключения из переменных окружения
DATABASE_URL = f"postgresql://{os.getenv('DB_USER')}:{os.getenv('DB_PASS')}@{os.getenv('DB_HOST')}:{os.getenv('DB_PORT')}/{os.getenv('DB_NAME')}"

# Создаем базовый класс для моделей SQLAlchemy
Base = declarative_base()

# Создаем engine
engine = create_engine(DATABASE_URL, pool_pre_ping=True)

# Создаем фабрику сессий
session_factory = sessionmaker(bind=engine)

# Создаем потокобезопасную сессию
Session = scoped_session(session_factory)

# Закомментированный пример для использования в контейнере
# def get_db_session():
#     """
#     Зависимость для FastAPI. Создает сессию SQLAlchemy и закрывает ее после использования.
#     """
#     db = Session()
#     try:
#         yield db
#     finally:
#         db.close()
