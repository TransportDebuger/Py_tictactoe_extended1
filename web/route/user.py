"""
Модуль user.py

Назначение:
Этот модуль содержит веб-роутер (Blueprint) для операций, связанных с пользователем. 
Он определяет эндпоинт API для получения информации о пользователе по его идентификатору.
"""

from flask import Blueprint, jsonify
from flasgger import swag_from
from dependency_injector.wiring import inject, Provide
from di.container import Container
from domain.service.user_service import UserService
import os
import uuid

# Создаем Blueprint для операций с пользователем
user_bp = Blueprint('user', __name__, url_prefix='/user')

# Путь к спецификации Swagger
current_dir = os.path.dirname(os.path.abspath(__file__))
spec_path = os.path.join(current_dir, 'specs', 'get_user.yml')

def validate_uuid(uuid_string):
    """
    Вспомогательная функция для валидации строки как UUID.
    
    Аргументы:
        uuid_string (str): Строка для проверки.

    Возвращает:
        bool: True, если строка является валидным UUID, иначе False.
    """
    try:
        uuid.UUID(uuid_string)
        return True
    except ValueError:
        return False

@user_bp.route('/<uuid:user_id>', methods=['GET'])
@inject
@swag_from(spec_path)
def get_user(user_id, user_service: UserService = Provide[Container.user_service]):
    """
    Обработчик GET-запроса для получения информации о пользователе по его UUID.
    
    Параметры (инжектируются через DI):
        user_id (UUID): Уникальный идентификатор пользователя.
        user_service (UserService): Сервис для бизнес-логики, отвечающий за пользователей.

    Возвращает:
        Response: JSON-ответ с информацией о пользователе и кодом 200 (OK) в случае успеха,
                или сообщение об ошибке с соответствующим кодом.
    """
    try:
        user_id_str = str(user_id)
        
        # Проверяем валидность UUID
        if not validate_uuid(user_id_str):
            return jsonify({'error': 'Invalid user ID format'}), 400
        
        # Получаем пользователя из сервиса
        user = user_service.get_user_by_id(user_id_str)
        if not user:
            return jsonify({'error': 'User not found'}), 404
        
        # Возвращаем информацию о пользователе
        return jsonify({
            'user_id': user.get_id(),
            'login': user.get_login()
            # Поле password не возвращается по соображениям безопасности
        }), 200
        
    except Exception as e:
        return jsonify({'error': str(e)}), 500