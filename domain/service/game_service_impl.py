"""
Модуль содержит конкретную реализацию бизнес-логики игры в "Крестики-нолики". 
Класс GameServiceImpl реализует интерфейс GameService и содержит всю логику, 
включая алгоритм Minimax для определения хода компьютера, проверку состояния игры 
и валидацию ходов игрока.
"""

from domain.service.game_service import GameService
from domain.model.board import Board
from typing import Tuple

class GameServiceImpl(GameService):
    """
    Реализация сервиса игры, использующая алгоритм Minimax для определения хода.
    
    Назначение:
    Конкретный класс, который предоставляет реализацию всех методов, объявленных 
    в интерфейсе GameService. Он является основным контейнером для бизнес-логики приложения.
    """

    def __init__(self, repository=None):
        """
        Инициализирует сервис.
        
        Аргументы:
            repository (GameRepository, опционально): Репозиторий, который может быть 
                использован для доступа к данным. В текущей реализации не используется напрямую 
                в методах бизнес-логики, но может быть задан.
        """
        self.repository = repository

    def get_next_move(self, board: Board) -> Tuple[int, int]:
        """
        Определяет следующий ход для компьютера на основе текущего состояния доски.

        Перебирает все возможные ходы компьютера, оценивает их с помощью алгоритма _minimax 
        и выбирает ход с наивысшей оценкой.
        
        Аргументы:
            board (Board): Объект модели доски, представляющий текущее состояние игры.

        Возвращает:
            Tuple[int, int]: Кортеж с координатами (строка, столбец) лучшего хода. 
                Если ходов нет, возвращает (0, 0) по умолчанию.
        """
        best_score = float('-inf')
        best_move = None
        current_state = board.state

        for i in range(3):
            for j in range(3):
                if current_state[i][j] == 0:
                    current_state[i][j] = 2  # Ход компьютера (O)
                    score = self._minimax(current_state, 0, False)
                    current_state[i][j] = 0  # Отмена хода
                    if score > best_score:
                        best_score = score
                        best_move = (i, j)

        return best_move or (0, 0)

    
    def _minimax(self, state, depth, is_maximizing):
        """
        Рекурсивный алгоритм Minimax для оценки ходов.

        Аргументы:
            state (list[list[int]]): Текущее состояние игровой доски.
            depth (int): Глубина рекурсии (используется для оценки ближайших побед/поражений).
            is_maximizing (bool): Флаг, указывающий, ходит ли компьютер (максимизирует оценку).

        Возвращает:
            int: Оценка текущего состояния доски.
        """
        if self._check_winner(state) == 2:
            return 10 - depth
        if self._check_winner(state) == 1:
            return depth - 10
        if all(cell != 0 for row in state for cell in row):
            return 0

        if is_maximizing:
            best_score = float('-inf')
            for i in range(3):
                for j in range(3):
                    if state[i][j] == 0:
                        state[i][j] = 2
                        score = self._minimax(state, depth + 1, False)
                        state[i][j] = 0
                        best_score = max(score, best_score)
            return best_score
        else:
            best_score = float('inf')
            for i in range(3):
                for j in range(3):
                    if state[i][j] == 0:
                        state[i][j] = 1
                        score = self._minimax(state, depth + 1, True)
                        state[i][j] = 0
                        best_score = min(score, best_score)
            return best_score

    def _check_winner(self, state):
        """
        Проверяет, есть ли победитель на доске.

        Победитель определяется по заполнению линии (строка, столбец, диагональ) одним символом.
        
        Аргументы:
            state (list[list[int]]): Состояние доски.

        Возвращает:
            int: 1 если выиграл игрок (X), 2 если выиграл компьютер (O), 0 если нет победителя.
        """
        lines = [
            # Rows
            [state[0][0], state[0][1], state[0][2]],
            [state[1][0], state[1][1], state[1][2]],
            [state[2][0], state[2][1], state[2][2]],
            # Columns
            [state[0][0], state[1][0], state[2][0]],
            [state[0][1], state[1][1], state[2][1]],
            [state[0][2], state[1][2], state[2][2]],
            # Diagonals
            [state[0][0], state[1][1], state[2][2]],
            [state[0][2], state[1][1], state[2][0]]
        ]
        for line in lines:
            if line[0] == line[1] == line[2] and line[0] != 0:
                return line[0]
        return 0

    def is_game_over(self, board: Board) -> bool:
        """
        Проверяет, завершена ли игра.

        Игра завершена, если есть победитель или все ячейки заполнены (ничья).
        
        Аргументы:
            board (Board): Объект модели доски.

        Возвращает:
            bool: True, если игра завершена, иначе False.
        """
        state = board.state
        return (self._check_winner(state) != 0) or all(cell != 0 for row in state for cell in row)
    
    def validate_board(self, current_board: Board, previous_board: Board, player_mark: int = 1) -> bool:
        """
        Проверяет корректность хода, сделанного игроком.

        Проверяет, что игрок поставил свой символ (X для игрока 1, O для игрока 2) в пустую ячейку,
        и не менял уже заполненные ячейки.
        
        Аргументы:
            current_board (Board): Текущее состояние доски после хода игрока.
            previous_board (Board): Состояние доски до хода игрока.
            player_mark (int): Маркер игрока (1 для X, 2 для O).

        Возвращает:
            bool: True, если ход корректен (игрок поставил свой символ в пустую ячейку), иначе False.
        """
        current_state = current_board.state
        previous_state = previous_board.state
        player_moves = 0
        for i in range(3):
            for j in range(3):
                if previous_state[i][j] == 0 and current_state[i][j] == player_mark:
                    # Игрок поставил свой символ в пустую ячейку
                    player_moves += 1
                elif previous_state[i][j] == 0 and current_state[i][j] != 0:
                    # Кто-то поставил символ в пустую ячейку, но это не наш ход
                    # Это может быть ход компьютера или другого игрока
                    pass
                elif previous_state[i][j] != current_state[i][j]:
                    # Изменена занятая клетка
                    return False
        return player_moves == 1  # Игрок должен сделать ровно один ход
