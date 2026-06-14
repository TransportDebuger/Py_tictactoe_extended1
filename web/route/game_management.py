"""
Модуль game_management.py

Назначение:
Этот модуль содержит веб-роутер (Blueprint) для операций управления игровыми сессиями. 
Он объединяет эндпоинты для создания новой игры, присоединения к игре, 
а также для получения списка доступных игр и состояния конкретной игры.
"""

from flask import Blueprint, request, jsonify
from flasgger import swag_from
from dependency_injector.wiring import inject, Provide
from di.container import Container
from domain.model.game import Game as DomainGame, GameState
from datasource.repository.game_repository import GameRepository
from domain.service.game_service import GameService
from web.auth.basic_auth import require_basic_auth
import os
import uuid
import logging

# Настройка логирования
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Создаем Blueprint для управления играми
game_management_bp = Blueprint('game_management', __name__, url_prefix='/game')

# Пути к спецификациям Swagger
current_dir = os.path.dirname(os.path.abspath(__file__))
create_game_spec_path = os.path.join(current_dir, 'specs', 'create_game.yml')
join_game_spec_path = os.path.join(current_dir, 'specs', 'join_game.yml')
get_games_spec_path = os.path.join(current_dir, 'specs', 'get_games.yml')
get_game_spec_path = os.path.join(current_dir, 'specs', 'get_game.yml')

# Константа для идентификатора компьютера
COMPUTER_PLAYER_ID = uuid.UUID('00000000-0000-0000-0000-000000000001')

def validate_uuid(uuid_value):
    """
    Вспомогательная функция для валидации строки или объекта как UUID.
    
    Аргументы:
        uuid_value (str or UUID): Значение для проверки.

    Возвращает:
        bool: True, если значение является валидным UUID, иначе False.
    """
    try:
        # Если это объект uuid.UUID, преобразуем его в строку
        if isinstance(uuid_value, uuid.UUID):
            uuid.UUID(str(uuid_value))
        else:
            uuid.UUID(uuid_value)
        return True
    except (ValueError, TypeError):
        return False

@game_management_bp.route('', methods=['POST'])
@require_basic_auth
@inject
@swag_from(create_game_spec_path)
def create_game(game_repository: GameRepository = Provide[Container.game_repository],
            game_service: GameService = Provide[Container.game_service]):
    """
    Обработчик POST-запроса для создания новой игры.
    
    Позволяет создать игру с оппонентом "computer" или "player".
    Если оппонент "player", игра создается в статусе "waiting".
    
    Параметры (инжектируются через DI):
        game_repository (GameRepository): Репозиторий для сохранения игры.
        game_service (GameService): Сервис для бизнес-логики игры.

    Возвращает:
        Response: JSON-ответ с game_id и кодом 201 (Created) в случае успеха,
                или сообщение об ошибке с соответствующим кодом.
    """
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400
        
        opponent_type = data.get('opponent', 'computer').lower()
        
        if opponent_type not in ['computer', 'player']:
            return jsonify({'error': 'Invalid opponent type. Use "computer" or "player"'}), 400
        
        # Создаем новую пустую доску
        board = game_service.repository.get_empty_board()
        
        # Получаем ID текущего пользователя из request.user_id (устанавливается декоратором require_basic_auth)
        current_user_id = request.user_id if hasattr(request, 'user_id') else None
        
        if not current_user_id or not validate_uuid(current_user_id):
            return jsonify({'error': 'Invalid or missing user ID in authorization'}), 400
        
        # Преобразуем UUID в строку перед передачей в DomainGame
        current_user_id_str = str(current_user_id)
        
        # Определяем player2_id
        player2_id = None
        if opponent_type == 'computer':
            player2_id = str(COMPUTER_PLAYER_ID)
        
        # Создаем доменную модель игры
        domain_game = DomainGame(
            board=board,
            player1_id=current_user_id_str,
            player2_id=player2_id,
            status=GameState.WAITING if opponent_type == 'player' else GameState.PLAYER_TURN
        )
        
        # Если игра с компьютером, устанавливаем текущий ход на игрока 1 и статус PLAYER_TURN
        if opponent_type == 'computer':
            domain_game.set_current_turn(current_user_id_str)
            domain_game.set_status(GameState.PLAYER_TURN)
            logger.info(f"After set_current_turn for computer: current_turn = {domain_game.get_current_turn()}, status = {domain_game.get_status()}")
        elif opponent_type == 'player':
            # Для игры с другим игроком (в статусе WAITING) также устанавливаем ход на игрока 1
            domain_game.set_current_turn(current_user_id_str)
            domain_game.set_status(GameState.WAITING)
            logger.info(f"After set_current_turn for player: current_turn = {domain_game.get_current_turn()}, status = {domain_game.get_status()}")

        # Сохраняем игру в репозитории
        game_repository.save_game(domain_game)
        
        # Возвращаем game_id новой игры
        return jsonify({
            'game_id': str(domain_game.get_id()),
            'opponent': opponent_type,
            'message': f'New game created successfully against {opponent_type}'
        }), 201
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@game_management_bp.route('/<uuid:game_id>/join', methods=['POST'])
@require_basic_auth
@inject
@swag_from(join_game_spec_path)
def join_game(game_id, 
           game_repository: GameRepository = Provide[Container.game_repository],
           game_service: GameService = Provide[Container.game_service]):
    """
    Обработчик POST-запроса для присоединения к существующей игре.
    
    Позволяет пользователю присоединиться к игре, которая находится в статусе "waiting".
    После присоединения статус игры меняется на "player_turn", а current_turn устанавливается на первого игрока (который создал игру).
    
    Аргументы:
        game_id (UUID): Уникальный идентификатор игры, к которой нужно присоединиться.
        game_repository (GameRepository): Репозиторий для получения и обновления игры.
        game_service (GameService): Сервис для бизнес-логики игры.

    Возвращает:
        Response: JSON-ответ с подтверждением и кодом 200 в случае успеха,
                или сообщение об ошибке с соответствующим кодом.
    """
    try:
        game_id_str = str(game_id)
        
        # Получаем игру из репозитория
        domain_game = game_repository.get_game(game_id_str)
        if not domain_game:
            return jsonify({'error': 'Game not found'}), 404
        
        # Проверяем, что игра еще в статусе ожидания
        if domain_game.get_status() != GameState.WAITING:
            return jsonify({'error': 'Game is not in waiting state'}), 400
        
        # Получаем ID текущего пользователя из request.user_id (устанавливается декоратором require_basic_auth)
        current_user_id = request.user_id if hasattr(request, 'user_id') else None
        
        if not current_user_id or not validate_uuid(current_user_id):
            return jsonify({'error': 'Invalid or missing user ID in authorization'}), 400
        
        # Преобразуем UUID в строку
        current_user_id_str = str(current_user_id)
        
        # Проверяем, что пользователь не пытается присоединиться к своей же игре
        if domain_game.get_player1_id() == current_user_id_str:
            return jsonify({'error': 'You cannot join your own game'}), 400
        
        # Устанавливаем второго игрока и обновляем статус
        domain_game.player2_id = current_user_id_str
        # После присоединения второго игрока, ход переходит к первому игроку (он создал игру)
        domain_game.set_status(GameState.PLAYER_TURN)
        domain_game.set_current_turn(domain_game.get_player1_id())
        
        # Сохраняем обновленную игру
        game_repository.save_game(domain_game)
        
        return jsonify({
            'game_id': game_id_str,
            'message': 'Successfully joined the game',
            'status': domain_game.get_status().value
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@game_management_bp.route('', methods=['GET'])
@require_basic_auth
@inject
@swag_from(get_games_spec_path)
def get_available_games(game_repository: GameRepository = Provide[Container.game_repository]):
    """
    Обработчик GET-запроса для получения списка доступных игр.
    
    Возвращает список игр, в которых участвует текущий пользователь (как player1 или player2),
    а также список игр в статусе "waiting", к которым можно присоединиться.
    
    Параметры (инжектируются через DI):
        game_repository (GameRepository): Репозиторий для получения списка игр.

    Возвращает:
        Response: JSON-ответ со списком игр и кодом 200 в случае успеха,
                или сообщение об ошибке с кодом 500.
    """
    try:
        # Получаем ID текущего пользователя из request.user_id (устанавливается декоратором require_basic_auth)
        current_user_id = request.user_id if hasattr(request, 'user_id') else None
        
        if not current_user_id or not validate_uuid(current_user_id):
            return jsonify({'error': 'Invalid or missing user ID in authorization'}), 400
        
        current_user_id_str = str(current_user_id)
        
        # Получаем все игры, в которых участвует текущий пользователь (в любом статусе)
        # Это включает игры против компьютера и игры против других игроков
        user_games = game_repository.get_games_by_player(current_user_id_str)
        
        # Получаем все игры в статусе ожидания (к которым можно присоединиться)
        waiting_games = game_repository.get_games_by_status(GameState.WAITING)
        
        # Формируем список для ответа
        # Используем множество для уникальности (чтобы не дублировать игры, в которых пользователь участвует и которые в статусе WAITING)
        games_dict = {}
        
        # Добавляем игры пользователя (все статусы)
        for game in user_games:
            game_id = game.get_id()
            if game_id not in games_dict:
                games_dict[game_id] = {
                    'game_id': game_id,
                    'player1_id': game.get_player1_id(),
                    'player2_id': game.get_player2_id(),
                    'status': game.get_status().value,
                    'created_at': "2026-05-19T10:00:00Z"  # Заглушка, в реальности берется из модели
                }
        
        # Добавляем игры в ожидании (кроме тех, что уже добавлены - они уже в списке игр пользователя)
        for game in waiting_games:
            game_id = game.get_id()
            if game_id not in games_dict:
                games_dict[game_id] = {
                    'game_id': game_id,
                    'player1_id': game.get_player1_id(),
                    'player2_id': game.get_player2_id(),
                    'status': game.get_status().value,
                    'created_at': "2026-05-19T10:00:00Z"  # Заглушка, в реальности берется из модели
                }
        
        return jsonify(list(games_dict.values())), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@game_management_bp.route('/<uuid:game_id>', methods=['GET'])
@require_basic_auth
@inject
@swag_from(get_game_spec_path)
def get_game_state(game_id, game_repository: GameRepository = Provide[Container.game_repository]):
    """
    Обработчик GET-запроса для получения состояния конкретной игры.
    
    Возвращает полное состояние игры по ее уникальному идентификатору.
    
    Аргументы:
        game_id (UUID): Уникальный идентификатор игры.
        game_repository (GameRepository): Репозиторий для получения игры.

    Возвращает:
        Response: JSON-ответ с состоянием игры и кодом 200 в случае успеха,
                или сообщение об ошибке с соответствующим кодом.
    """
    try:
        game_id_str = str(game_id)
        
        # Получаем игру из репозитория
        domain_game = game_repository.get_game(game_id_str)
        if not domain_game:
            return jsonify({'error': 'Game not found'}), 404
        
        # Преобразуем состояние игры в словарь
        game_data = {
            'game_id': domain_game.get_id(),
            'board': domain_game.get_board().state,
            'player1_id': domain_game.get_player1_id(),
            'player2_id': domain_game.get_player2_id(),
            'current_turn': domain_game.get_current_turn(),
            'status': domain_game.get_status().value
        }
        
        return jsonify(game_data), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500
