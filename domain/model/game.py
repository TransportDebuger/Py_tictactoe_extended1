"""
Модуль game.py (domain)

Назначение:
Этот модуль содержит модель игры, которая является центральной сущностью 
бизнес-логики приложения. Она объединяет уникальный идентификатор игры 
с текущим состоянием игрового поля.
"""

import uuid
from enum import Enum
from typing import Optional
from .board import Board

class GameState(Enum):
    WAITING = "waiting"
    PLAYER_TURN = "player_turn"
    COMPUTER_TURN = "computer_turn"
    DRAW = "draw"
    VICTORY = "victory"

class Game:
    """
    Модель текущей игры, включающая уникальный идентификатор и игровое поле.
    
    Назначение:
    Класс представляет одну игровую сессию. Он инкапсулирует идентификатор игры 
    и объект доски, предоставляя методы для доступа к ним. Этот класс используется 
    как в слое domain, так и передается в другие слои через мапперы.
    """

    def __init__(self, game_id=None, board=None, player1_id: str = None, player2_id: str = None, current_turn: str = None, status: GameState = GameState.WAITING, winner_id: str = None):
        """
        Инициализирует модель игры.

        Если идентификатор не указан, генерируется новый UUID.

        Если доска не указана, создается новая пустая доска.

        Если статус не указан, устанавливается WAITING.

        Аргументы:
            game_id (str, опционально): Уникальный идентификатор игры. Если None, генерируется новый.
            board (Board, опционально): Объект доски. Если None, создается новая.
            player1_id (str, опционально): UUID первого игрока.
            player2_id (str, опционально): UUID второго игрока.
            current_turn (str, опционально): UUID игрока, который должен сделать следующий ход.
            status (GameState): Текущее состояние игры (ожидание, ход игрока и т.д.).
        """
        self.game_id = game_id or str(uuid.uuid4())
        self.board = board or Board()
        self.player1_id = player1_id
        self.player2_id = player2_id
        self.current_turn = current_turn
        self.status = status
        self.winner_id = winner_id

    
    def get_id(self):
        """
        Получает уникальный идентификатор игры.

        Возвращает:
            str: UUID игры в виде строки.
        """
        return self.game_id

    def get_board(self):
        """
        Получает объект модели игровой доски.

        Возвращает:
            Board: Объект доски, представляющий текущее состояние игры.
        """
        return self.board
    
    def get_player1_id(self) -> Optional[str]:
        """
        Получает UUID первого игрока.

        Возвращает:
            str or None: UUID первого игрока.
        """
        return self.player1_id
    
    def get_player2_id(self) -> Optional[str]:
        """
        Получает UUID второго игрока.

        Возвращает:
            str or None: UUID второго игрока.
        """
        return self.player2_id
    
    def get_current_turn(self) -> Optional[str]:
        """
        Получает UUID игрока, который должен сделать следующий ход.

        Возвращает:
            str or None: UUID игрока.
        """
        return self.current_turn
    
    def get_status(self) -> GameState:
        """
        Получает текущее состояние игры.

        Возвращает:
            GameState: Текущее состояние игры.
        """
        return self.status
    
    def set_status(self, status: GameState):
        """
        Устанавливает текущее состояние игры.

        Аргументы:
            status (GameState): Новое состояние игры.
        """
        self.status = status
    
    def set_current_turn(self, player_id: str):
        """
        Устанавливает игрока, который должен сделать следующий ход.

        Аргументы:
            player_id (str): UUID игрока.
        """
        self.current_turn = player_id
    
    def set_winner_id(self, winner_id: str):
        """
        Устанавливает UUID победителя игры.

        Аргументы:
            winner_id (str): UUID победителя.
        """
        self.winner_id = winner_id
    
    def get_winner_id(self) -> Optional[str]:
        """
        Получает UUID победителя игры.

        Возвращает:
            str or None: UUID победителя.
        """
        return self.winner_id

    def __str__(self):
        """
        Возвращает строковое представление игры.

        Используется для отладки.

        Возвращает:
            str: Строковое представление игры, включая ID, состояние доски и текущий статус.
        """
        return f"Game({self.game_id}): {self.status}\n{self.board}"
    
    def copy(self):
        """
        Создает копию игры с тем же UUID.

        Возвращает:
            Game: Новая копия игры с тем же UUID.
        """
        new_game = Game(
            game_id=self.game_id,
            board=self.board.copy(),
            player1_id=self.player1_id,
            player2_id=self.player2_id,
            current_turn=self.current_turn,
            status=self.status,
            winner_id=self.winner_id
        )
        return new_game
