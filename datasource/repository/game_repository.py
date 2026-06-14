"""
Модуль содержит репозиторий GameRepository, который предоставляет интерфейс 
для работы с хранилищем игр (GameStorage). Он отвечает за сохранение и извлечение 
игровых сессий, преобразуя данные между доменной моделью и моделью источника данных 
с помощью мапперов.
"""

import uuid
import logging
from datasource.repository.postgres.models import GameEntity, UserEntity
from datasource.repository.postgres.alchemy_base import Session
from sqlalchemy.exc import SQLAlchemyError
from sqlalchemy import or_
from ..mapper.game_mapper import GameMapper
from domain.model.game import Game as DomainGame

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class GameRepository:
    """
    Репозиторий для работы с хранилищем игр.
    
    Назначение:
    Класс реализует шаблон проектирования "Репозиторий". Он абстрагирует детали 
    хранения данных и предоставляет чистый API для слоя домена. Репозиторий использует 
    маппер для преобразования доменных объектов в объекты, пригодные для хранения, и наоборот.
    """

    def __init__(self):
        """
        Инициализирует репозиторий.
        Не требует передачи storage, так как использует сессию SQLAlchemy напрямую.
        """
        self.mapper = GameMapper()    
        
    def _get_session(self):
        """
        Возвращает потокобезопасную сессию SQLAlchemy.
        """
        return Session()

    def save_game(self, domain_game: DomainGame):
        """
        Сохраняет доменную модель игры в базу данных.

        Преобразует доменную модель в сущность SQLAlchemy и сохраняет в сессию.

        Аргументы:
            domain_game (DomainGame): Объект доменной модели игры для сохранения.
        """
        session = self._get_session()
        try:
            # Сначала пытаемся найти существующую игру по ID
            db_game = session.query(GameEntity).filter(GameEntity.id == domain_game.get_id()).first()
            
            if db_game:
                # Обновляем существующую игру
                db_game.state = domain_game.board.state
                # Преобразуем UUID-строки в объекты uuid.UUID для полей, которые ожидают PG_UUID
                if domain_game.current_turn:
                    db_game.current_turn = uuid.UUID(domain_game.current_turn)
                else:
                    db_game.current_turn = None
                db_game.status = domain_game.status.value
                if domain_game.winner_id:
                    db_game.winner_id = uuid.UUID(domain_game.winner_id)
                else:
                    db_game.winner_id = None
                # player1_id также должен быть UUID
                if domain_game.player1_id:
                    db_game.player1_id = uuid.UUID(domain_game.player1_id)
                else:
                    db_game.player1_id = None
                db_game.player2_id = domain_game.player2_id  # player2_id это String
            else:
                # Создаем новую игру
                domain_game_id = domain_game.get_id()
                logger.info(f"Creating new GameEntity: game_id={domain_game_id}, current_turn={domain_game.current_turn}, player1_id={domain_game.player1_id}, player2_id={domain_game.player2_id}, status={domain_game.status}")
                db_game = GameEntity(
                    id=uuid.UUID(domain_game_id) if domain_game_id else None,
                    state=domain_game.board.state,
                    # Преобразуем UUID-строки в объекты uuid.UUID
                    current_turn=uuid.UUID(domain_game.current_turn) if domain_game.current_turn else None,
                    status=domain_game.status.value,
                    player1_id=uuid.UUID(domain_game.player1_id) if domain_game.player1_id else None,
                    player2_id=domain_game.player2_id  # player2_id это String
                )
                session.add(db_game)
                logger.info(f"GameEntity created: current_turn_db={db_game.current_turn}")
            
            session.commit()
        except SQLAlchemyError as e:
            session.rollback()
            raise e
        finally:
            session.close()

    def get_game(self, game_id: str) -> DomainGame:
        """
        Извлекает доменную модель игры из базы данных по ее идентификатору.

        Аргументы:
            game_id (str): Уникальный идентификатор (UUID) игры.

        Возвращает:
            DomainGame or None: Объект доменной модели игры, если найден, иначе None.
        """
        session = self._get_session()
        try:
            db_game = session.query(GameEntity).filter(GameEntity.id == game_id).first()
            if db_game is None:
                logger.info(f"Game not found: game_id={game_id}")
                return None
            domain_game = self.mapper.to_domain(db_game)
            logger.info(f"Game loaded: game_id={game_id}, current_turn={domain_game.get_current_turn()}, player1_id={domain_game.get_player1_id()}, player2_id={domain_game.get_player2_id()}, status={domain_game.get_status()}")
            return domain_game
        except SQLAlchemyError as e:
            raise e
        finally:
            session.close()

    def get_empty_board(self):
        """
        Создаёт новую пустую доску 3x3.
    
        Возвращает:
            Board: Объект доски со всеми клетками = 0
        """
        from domain.model.board import Board
        return Board(state=[[0, 0, 0], [0, 0, 0], [0, 0, 0]])
    
    def get_games_by_status(self, status):
        """Получает список игр с определённым статусом"""
        session = self._get_session()  # ← ВАЖНО: не self.session!
        try:
            from datasource.repository.postgres.models import GameEntity
        
            status_value = status.value if hasattr(status, 'value') else str(status)
        
            games_models = session.query(GameEntity).filter(
                GameEntity.status == status_value
            ).all()
        
            domain_games = []
            for game_model in games_models:
                try:
                    domain_game = self.mapper.to_domain(game_model)
                    domain_games.append(domain_game)
                except Exception as e:
                    print(f"[WARNING] Пропуск игры {game_model.id}: {e}")
        
            return domain_games
        
        except Exception as e:
            print(f"[ERROR] Ошибка: {e}")
            import traceback
            traceback.print_exc()
            return []
        finally:
            session.close()
    
    def get_games_by_player(self, player_id: str) -> list:
        """
        Получает список игр, в которых участвует указанный игрок (как player1 или player2).
        
        Аргументы:
            player_id (str): UUID игрока в виде строки.
        
        Возвращает:
            list: Список доменных моделей игр, в которых участвует игрок.
        """
        session = self._get_session()
        try:
            from datasource.repository.postgres.models import GameEntity
            
            # Ищем игры, где игрок является player1 или player2
            games_models = session.query(GameEntity).filter(
                or_(
                    GameEntity.player1_id == uuid.UUID(player_id),
                    GameEntity.player2_id == player_id
                )
            ).all()
            
            domain_games = []
            for game_model in games_models:
                try:
                    domain_game = self.mapper.to_domain(game_model)
                    domain_games.append(domain_game)
                except Exception as e:
                    print(f"[WARNING] Пропуск игры {game_model.id}: {e}")
            
            return domain_games
        
        except Exception as e:
            print(f"[ERROR] Ошибка при получении игр игрока {player_id}: {e}")
            import traceback
            traceback.print_exc()
            return []
        finally:
            session.close()
