"""
Модуль содержит роуты (маршруты) для обработки игрового процесса в веб-приложении. 
Он отвечает за обработку HTTP-запросов, связанных с выполнением ходов игроков 
и возвратом обновленного состояния игры.
"""

from flask import Blueprint, request, jsonify
from flasgger import swag_from
from dependency_injector.wiring import inject, Provide
from di.container import Container
from domain.model.game import GameState
from domain.service.game_service import GameService
from web.model.game import Game as WebGame
from web.mapper.game_mapper import GameMapper
from web.auth.basic_auth import require_basic_auth
import os
import logging

bp = Blueprint('game', __name__, url_prefix='/game')
"""Экземпляр Blueprint для роутов, связанных с игровым процессом. Использует префикс '/game'."""

current_dir = os.path.dirname(os.path.abspath(__file__))
spec_path = os.path.join(current_dir, 'specs', 'play_turn.yml')


@bp.route('/<uuid:game_id>/play_turn', methods=['POST'])
@require_basic_auth
@inject
@swag_from(spec_path)
def play_turn(game_id, game_service: GameService = Provide[Container.game_service]):
    """
    Обрабатывает POST-запрос для выполнения хода в существующей игре.

    Принимает обновленное состояние доски от клиента, валидирует ход игрока,
    проверяет, является ли следующий игрок человеком или компьютером, и возвращает обновленное состояние игры.
    
    Если следующий игрок - человек, то ход просто сохраняется, и ход переходит к нему.
    Если следующий игрок - компьютер, то выполняется его ход с помощью Minimax.
    
    Аргументы:
        game_id (UUID): Уникальный идентификатор игры, извлеченный из URL.
        game_service (GameService): Экземпляр сервиса бизнес-логики, внедренный через DI.

    Возвращает:
        Response: JSON-ответ с обновленным состоянием игры или сообщением об ошибке.

        Успешный ответ: (200) с данными игры.
        Ошибки: (400) за невалидные данные, (403) за неавторизованный доступ, (404) если игра не найдена, (500) за внутреннюю ошибку.
    """
    try:
        game_id_str = str(game_id)
        
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        # Валидируем только позицию, остальные поля будут заполнены сервером
        position = data.get('position')
        if position is None:
            return jsonify({'error': 'Position is required'}), 400

        # Получаем предыдущее состояние игры
        previous_domain_game = game_service.repository.get_game(game_id_str)
        if not previous_domain_game:
            return jsonify({'error': 'Game not found'}), 404

        # Проверяем, что пользователь является участником игры
        current_user_id = str(request.user_id)
        p1_id = previous_domain_game.get_player1_id()
        p2_id = previous_domain_game.get_player2_id()
        # Отладка
        logging.info(f"current_user_id: {current_user_id}, type: {type(current_user_id)}")
        logging.info(f"player1_id: {p1_id}, type: {type(p1_id)}")
        logging.info(f"player2_id: {p2_id}, type: {type(p2_id)}")
        logging.info(f"p1_id match: {current_user_id == p1_id}")
        logging.info(f"p2_id match: {p2_id is not None and current_user_id == p2_id}")
        if current_user_id != p1_id and (p2_id is None or current_user_id != p2_id):
            return jsonify({'error': 'You are not a participant in this game'}), 403

        # Проверяем, что игра не завершена
        status = previous_domain_game.get_status()
        logging.info(f"previous_game_status: {status}, type: {type(status)}")
        logging.info(f"GameState.VICTORY: {GameState.VICTORY}, type: {type(GameState.VICTORY)}")
        logging.info(f"GameState.DRAW: {GameState.DRAW}, type: {type(GameState.DRAW)}")
        logging.info(f"status == GameState.VICTORY: {status == GameState.VICTORY}")
        logging.info(f"status == GameState.DRAW: {status == GameState.DRAW}")
        if status in [GameState.VICTORY, GameState.DRAW]:
            return jsonify({'error': 'Game is already over'}), 400

        # Проверяем, что ход принадлежит текущему игроку
        current_turn = previous_domain_game.get_current_turn()
        status = previous_domain_game.get_status()
        
        # Определяем, является ли игра с компьютером
        is_computer_game = p2_id is not None and p2_id == '00000000-0000-0000-0000-000000000001'
        

        # Если игра с компьютером, проверяем, что ходит игрок 1
        if is_computer_game:
            if current_user_id != p1_id:
                return jsonify({'error': 'Only player 1 can make moves in this game'}), 403
            else:
                # Игра с игроком: проверяем, что текущий пользователь должен ходить
                # Если игра в статусе WAITING, разрешаем игроку 1 делать ходы
                if status == GameState.WAITING:
                    # В статусе WAITING ход у игрока 1 (который создал игру)
                    if current_user_id != p1_id:
                        return jsonify({'error': 'Only player 1 can make moves in waiting game'}), 403
                    elif current_user_id != current_turn:
                        return jsonify({'error': 'It is not your turn'}), 403

        # Создаем новую доску на основе предыдущей и обновленной позиции
        new_board_state = [row.copy() for row in previous_domain_game.get_board().state]
        row = position // 3
        col = position % 3
        if new_board_state[row][col] != 0:
            return jsonify({'error': 'Cell is already occupied'}), 400
        
        # Определяем, какой игрок делает ход
        if current_user_id == p1_id:
            player_mark = 1  # Игрок 1 (X)
        elif p2_id is not None and current_user_id == p2_id:
            player_mark = 2  # Игрок 2 (O)
        else:
            return jsonify({'error': 'Invalid player'}), 400
        
        new_board_state[row][col] = player_mark

        # Создаем новую игру с обновленной доской
        current_domain_game = previous_domain_game.copy()
        current_domain_game.get_board().state = new_board_state

        # Валидируем ход игрока
        logging.info(f"Validating board: previous={previous_domain_game.get_board().state}, current={current_domain_game.get_board().state}")
        if not game_service.validate_board(current_domain_game.get_board(), previous_domain_game.get_board(), player_mark):
            return jsonify({'error': 'Invalid move'}), 400

        # Проверяем, не закончилась ли игра после хода игрока
        if game_service.is_game_over(current_domain_game.get_board()):
            winner = game_service._check_winner(current_domain_game.get_board().state)
            current_domain_game.set_status(GameState.VICTORY)
            # Устанавливаем winner_id
            if winner == 1:
                current_domain_game.set_winner_id(previous_domain_game.get_player1_id())
            elif winner == 2:
                current_domain_game.set_winner_id(previous_domain_game.get_player2_id())
            response_game = GameMapper.to_web(current_domain_game)
            response_game.game_over = True
            response_game.winner = winner
            game_service.repository.save_game(current_domain_game)
            return jsonify(response_game.dict()), 200

        # Если игра с компьютером, выполняем ход компьютера
        if is_computer_game:
            # Выполняем ход компьютера
            logging.info("Executing computer move...")
            row, col = game_service.get_next_move(current_domain_game.get_board())
            logging.info(f"Computer move: row={row}, col={col}")
            current_domain_game.get_board().set_cell(row, col, 2)
            logging.info(f"Board after computer move: {current_domain_game.get_board().state}")
            
            # После хода компьютера, ход снова переходит игроку 1
            # current_turn устанавливается в player1_id, status устанавливается в PLAYER_TURN
            current_domain_game.set_current_turn(current_domain_game.get_player1_id())
            current_domain_game.set_status(GameState.PLAYER_TURN)
            logging.info(f"Computer move completed, current_turn = {current_domain_game.get_current_turn()}, status = {current_domain_game.get_status()}")
            
            # Проверяем, не закончилась ли игра после хода компьютера
            if game_service.is_game_over(current_domain_game.get_board()):
                winner = game_service._check_winner(current_domain_game.get_board().state)
                current_domain_game.set_status(GameState.VICTORY)
                if winner == 1:
                    current_domain_game.set_winner_id(previous_domain_game.get_player1_id())
                elif winner == 2:
                    # Компьютер победил - не сохраняем winner_id (или сохраняем None)
                    current_domain_game.set_winner_id(None)
                else:
                    current_domain_game.set_status(GameState.DRAW)
                    current_domain_game.set_winner_id(None)
                response_game = GameMapper.to_web(current_domain_game)
                response_game.game_over = True
                response_game.winner = winner
                game_service.repository.save_game(current_domain_game)
                return jsonify(response_game.dict()), 200

            # Игра не завершена после хода компьютера - сохраняем и возвращаем ответ
            game_service.repository.save_game(current_domain_game)
            response_game = GameMapper.to_web(current_domain_game)
            response_game.game_over = False
            response_game.winner = 0
            return jsonify(response_game.dict()), 200
        else:
            # Игра с игроком: определяем следующего игрока
            if current_user_id == p1_id:
                next_player_id = p2_id
            elif current_user_id == p2_id:
                next_player_id = p1_id
            else:
                return jsonify({'error': 'Invalid player'}), 400
            
            current_domain_game.set_current_turn(next_player_id)
            current_domain_game.set_status(GameState.PLAYER_TURN)

            # Сохраняем обновленное состояние в репозиторий
            game_service.repository.save_game(current_domain_game)

            # Возвращаем обновленную игру
            response_game = GameMapper.to_web(current_domain_game)
            response_game.game_over = False
            response_game.winner = 0

            return jsonify(response_game.dict()), 200

    except Exception as e:
        logging.error(f"Error in play_turn: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': 'Internal server error'}), 500
