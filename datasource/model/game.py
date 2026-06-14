"""
Модуль содержит модель данных игры, используемую в слое источника данных 
(datasource). Она представляет собой DTO (Data Transfer Object) для хранения и передачи 
полной информации об игре, включая уникальный идентификатор и состояние игровой доски.
"""

from enum import Enum
from .board import Board

# Копия GameState из domain.model.game для избежания циклических зависимостей
class GameState(str, Enum):
    WAITING = "waiting"
    PLAYER_TURN = "player_turn"
    COMPUTER_TURN = "computer_turn"
    DRAW = "draw"
    VICTORY = "victory"

class Game:
    """
    Модель игры на уровне данных.
    
    Назначение:
    Класс представляет полную информацию об одной игровой сессии. Он используется 
    для передачи данных между репозиторием, хранилищем и другими компонентами слоя datasource. 
    Класс агрегирует идентификатор игры и модель доски.
    """

    def __init__(self, game_id, board=None, player1_id: str = None, player2_id: str = None, current_turn: str = None, status: str = "waiting", winner_id: str = None):
        """
        Инициализирует модель игры.

        Аргументы:
            game_id (str): Уникальный идентификатор игры (UUID).
            board (Board, опционально): Объект модели доски. Если не указан, создается новая пустая доска.
            player1_id (str, опционально): UUID первого игрока.
            player2_id (str, опционально): UUID второго игрока.
            current_turn (str, опционально): UUID игрока, который должен сделать следующий ход.
            status (str): Текущее состояние игры (должно быть значением из GameState).
            winner_id (str, опционально): UUID победителя игры.
        """
        self.game_id = game_id
        self.board = board or Board()
        self.player1_id = player1_id
        self.player2_id = player2_id
        self.current_turn = current_turn
        self.status = status
        self.winner_id = winner_id

    def to_dict(self):
        """
        Преобразует модель игры в словарь.

        Используется для сериализации объекта игры, включая его идентификатор, 
        состояние доски и другие поля.
        
        Возвращает:
            dict: Словарь с ключами "game_id", "board", "player1_id", "player2_id", "current_turn", "status".
        """
        return {
            "game_id": self.game_id,
            "board": self.board.to_dict(),
            "player1_id": self.player1_id,
            "player2_id": self.player2_id,
            "current_turn": self.current_turn,
            "status": self.status,
            "winner_id": self.winner_id
        }

    @classmethod
    def from_dict(cls, data):
        """
        Создает экземпляр модели игры из словаря.

        Это фабричный метод, который позволяет реконструировать объект Game 
        из сериализованных данных. Он автоматически создает объект Board из вложенного словаря.
        Также извлекает поля player1_id, player2_id, current_turn, status и winner_id.

        Аргументы:
            data (dict): Словарь, содержащий ключи "game_id", "board", "player1_id", "player2_id", "current_turn", "status", "winner_id".

        Возвращает:
            Game: Новый экземпляр класса Game.
        """
        board = Board.from_dict(data.get("board", {}))
        return cls(
            game_id=data["game_id"], 
            board=board,
            player1_id=data.get("player1_id"),
            player2_id=data.get("player2_id"),
            current_turn=data.get("current_turn"),
            status=data.get("status", "waiting"),
            winner_id=data.get("winner_id")
        )
