"""
Модуль содержит класс GameMapper, который отвечает за преобразование (маппинг) 
данных между моделью игры в слое домена (domain) и моделью игры в слое источника данных 
(datasource). Поскольку модель игры содержит вложенный объект доски, данный маппер 
использует BoardMapper для преобразования вложенной структуры.
"""

import uuid
from domain.model.game import Game as DomainGame, GameState
from datasource.model.game import Game as DsGame
from datasource.model.board import Board as DsBoard
from .board_mapper import BoardMapper


class GameMapper:
    """
    Маппер для преобразования между domain и datasource моделями игры.
    
    Назначение:
    Класс предоставляет статические методы для конвертации объектов игры из одной 
    модели в другую. При выполнении преобразования он делегирует преобразование 
    вложенного объекта доски (board) классу BoardMapper.
    """

    @staticmethod
    def to_domain(ds_game: DsGame | dict) -> DomainGame:
        """
        Преобразует модель игры из слоя datasource в модель игры из слоя domain.

        При преобразовании также преобразует вложенную модель доски с помощью BoardMapper.
        
        Аргументы:
            ds_game (DsGame | dict): Объект модели игры из слоя datasource или словарь (для GameEntity).

        Возвращает:
            DomainGame: Новый объект модели игры из слоя domain со вложенной преобразованной доской.
        """
        # Если это GameEntity (dict с state) или DsGame (с board)
        if hasattr(ds_game, 'board') and ds_game.board is not None:
            domain_board = BoardMapper.to_domain(ds_game.board)
        elif hasattr(ds_game, 'state') and ds_game.state is not None:
            # Для GameEntity — state хранится напрямую
            domain_board = BoardMapper.to_domain(DsBoard(state=ds_game.state))
        else:
            domain_board = BoardMapper.to_domain(DsBoard())
        
        # Преобразуем статус в Enum GameState (если это строка)
        status_value = ds_game.status
        if isinstance(status_value, str):
            status_value = GameState(status_value)
        
        # Преобразуем UUID поля - если это uuid.UUID объект, преобразуем в строку
        # Если это уже строка, оставляем как есть
        player1_id = ds_game.player1_id
        if player1_id is not None and not isinstance(player1_id, str):
            player1_id = str(player1_id)
        
        player2_id = ds_game.player2_id
        if player2_id is not None and not isinstance(player2_id, str):
            player2_id = str(player2_id)
        
        current_turn = ds_game.current_turn
        if current_turn is not None and not isinstance(current_turn, str):
            current_turn = str(current_turn)
        
        winner_id = ds_game.winner_id
        if winner_id is not None and not isinstance(winner_id, str):
            winner_id = str(winner_id)
        
        return DomainGame(
            game_id=str(ds_game.game_id) if hasattr(ds_game, 'game_id') else str(ds_game.id),
            board=domain_board,
            player1_id=player1_id,
            player2_id=player2_id,
            current_turn=current_turn,
            status=status_value,
            winner_id=winner_id
        )

    
    @staticmethod
    def to_datasource(domain_game: DomainGame) -> DsGame:
        """
        Преобразует модель игры из слоя domain в модель игры из слоя datasource.

        При преобразовании также преобразует вложенную модель доски с помощью BoardMapper.
        Аргументы:
            domain_game (DomainGame): Объект модели игры из слоя domain.
        
        Возвращает:
            DsGame: Новый объект модели игры из слоя datasource со вложенной преобразованной доской.
        """
        ds_board = BoardMapper.to_datasource(domain_game.get_board())
        
        # Преобразуем UUID в строки для datasource модели
        player1_id = domain_game.get_player1_id()
        if player1_id is not None and not isinstance(player1_id, str):
            player1_id = str(player1_id)
        
        player2_id = domain_game.get_player2_id()
        if player2_id is not None and not isinstance(player2_id, str):
            player2_id = str(player2_id)
        
        current_turn = domain_game.get_current_turn()
        if current_turn is not None and not isinstance(current_turn, str):
            current_turn = str(current_turn)
        
        winner_id = domain_game.get_winner_id()
        if winner_id is not None and not isinstance(winner_id, str):
            winner_id = str(winner_id)
        
        return DsGame(
            game_id=domain_game.get_id(), 
            board=ds_board,
            player1_id=player1_id,
            player2_id=player2_id,
            current_turn=current_turn,
            status=domain_game.get_status().value,
            winner_id=winner_id
        )
