import os
import time
import logging
from sqlalchemy import create_engine
from sqlalchemy.exc import SQLAlchemyError

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

# Получение переменных окружения
DB_HOST = os.getenv('DB_HOST', 'db')
DB_PORT = int(os.getenv('DB_PORT', 5432))
DB_NAME = os.getenv('DB_NAME', 'tic_tac_toe')
DB_USER = os.getenv('DB_USER', 'tic_user')
DB_PASS = os.getenv('DB_PASS', 'tic_password')

# Формирование строки подключения
DATABASE_URL = f"postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}"

# Параметры подключения
MAX_RETRIES = 30  # Максимальное количество попыток (30 * 2с = 60с)
RETRY_INTERVAL = 2  # Интервал между попытками в секундах


def check_db_connection():
    """Проверяет подключение к базе данных PostgreSQL."""
    engine = None
    for attempt in range(MAX_RETRIES):
        try:
            logger.info(f"Попытка подключения к базе данных {DB_HOST}:{DB_PORT} (попытка {attempt + 1}/{MAX_RETRIES})...")
            
            # Создаем движок SQLAlchemy
            engine = create_engine(DATABASE_URL, connect_args={'connect_timeout': 10})
            
            # Пытаемся установить соединение
            with engine.connect() as conn:
                logger.info("Соединение с базой данных установлено успешно.")
                return True
        
        except SQLAlchemyError as e:
            logger.warning(f"Ошибка подключения к базе данных: {e}")
            if attempt < MAX_RETRIES - 1:
                logger.info(f"Повторная попытка через {RETRY_INTERVAL} секунд...")
                time.sleep(RETRY_INTERVAL)
            else:
                logger.error("Превышено максимальное количество попыток подключения.")
                return False
        
        except Exception as e:
            logger.error(f"Неожиданная ошибка: {e}")
            return False
        
        finally:
            # Закрываем движок, если он был создан
            if engine:
                engine.dispose()

    return False


if __name__ == "__main__":
    if check_db_connection():
        logger.info("Готово. Запускаем основное приложение...")
        # Запускаем основное приложение
        os.execvp("python3", ["python3", "main.py"])
    else:
        logger.error("Не удалось подключиться к базе данных. Запуск приложения отменен.")
        exit(1)