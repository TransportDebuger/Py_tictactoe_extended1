"""
Модуль game_mapper.py (web)

Назначение:
Этот модуль содержит класс GameMapper, который отвечает за преобразование (маппинг) 
данных между моделью игры в слое домена (domain) и моделью игры в веб-слое (web). 
Поскольку модель игры содержит вложенный объект доски, данный маппер 
использует BoardMapper для преобразования вложенной структуры.
"""

from web.model.game import Game as WebGame
from domain.model.game import Game as DomainGame, GameState
from .board_mapper import BoardMapper

class GameMapper:
    """
    Маппер для преобразования между domain и web моделями игры.
    
    Назначение:
    Класс предоставляет статические методы для конвертации объектов игры из одной 
    модели в другую. При выполнении преобразования он делегирует преобразование 
    вложенного объекта доски (board) классу BoardMapper.
    """

    @staticmethod
    def to_domain(web_game: WebGame) -> DomainGame:
        """
        Преобразует модель игры из веб-слоя в модель игры из слоя domain.

        При преобразовании также преобразует вложенную модель доски с помощью BoardMapper.

        
        Аргументы:
            web_game (WebGame): Объект модели игры из веб-слоя.

        Возвращает:
            DomainGame: Новый объект модели игры из слоя domain со вложенной преобразованной доской.
        """
        domain_board = BoardMapper.to_domain(web_game.board)
        return DomainGame(
            game_id=web_game.game_id,
            board=domain_board,
            player1_id=web_game.player1_id,
            player2_id=web_game.player2_id,
            current_turn=web_game.current_turn,
            status=web_game.status,
            winner_id=web_game.winner if web_game.winner != 0 else None
        )

    
    @staticmethod
    def to_web(domain_game: DomainGame) -> WebGame:
        """
        Преобразует модель игры из слоя domain в модель игры из веб-слоя.

        При преобразовании также преобразует вложенную модель доски с помощью BoardMapper.

        Аргументы:
            domain_game (DomainGame): Объект модели игры из слоя domain.

        
        Возвращает:
            WebGame: Новый объект модели игры из веб-слоя со вложенной преобразованной доской.
        """
        web_board = BoardMapper.to_web(domain_game.get_board())
        
        # Определяем статус игры
        status = domain_game.get_status()
        game_over = False
        winner = 0
        
        if status == GameState.VICTORY or status == GameState.DRAW:
            game_over = True
            # Используем winner_id для определения победителя
            winner_id = domain_game.get_winner_id()
            if winner_id is not None:
                if domain_game.get_player1_id() and winner_id == domain_game.get_player1_id():
                    winner = 1  # Победил игрок 1 (X)
                elif domain_game.get_player2_id() and winner_id == domain_game.get_player2_id():
                    winner = 2  # Победил игрок 2 (O)
                else:
                    winner = 0  # Ничья или неизвестный победитель
            elif status == GameState.DRAW:
                winner = 0  # Ничья
        else:
            game_over = False
            winner = 0
        
        return WebGame(
            game_id=domain_game.get_id(),
            board=web_board,
            player1_id=domain_game.get_player1_id(),
            player2_id=domain_game.get_player2_id(),
            current_turn=domain_game.get_current_turn(),
            status=domain_game.get_status().value if hasattr(domain_game.get_status(), 'value') else domain_game.get_status(),
            game_over=game_over,
            winner=winner
        )
