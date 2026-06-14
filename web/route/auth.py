"""
Модуль содержит роуты для регистрации и аутентификации пользователей.
"""

from flask import Blueprint, request, jsonify
import base64
from binascii import Error as BinasciiError
from dependency_injector.wiring import inject, Provide
from di.container import Container
from domain.service.user_service import UserService
from web.model.sign_up_request import SignUpRequest

bp = Blueprint('auth', __name__, url_prefix='/auth')


@bp.route('/signup', methods=['POST'])
@inject
def signup(user_service: UserService = Provide[Container.user_service]):
    """
    Эндпоинт для регистрации нового пользователя.
    """
    try:
        # Парсим и валидируем тело запроса
        data = request.get_json()
        sign_up_request = SignUpRequest(**data)
        
        # Регистрируем пользователя
        success = user_service.register(sign_up_request.login, sign_up_request.password)
        
        if not success:
            return jsonify({'error': 'User with this login already exists'}), 400
        
        return jsonify({'message': 'User registered successfully'}), 201
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@bp.route('/login', methods=['POST'])
@inject
def login(user_service: UserService = Provide[Container.user_service]):
    """
    Эндпоинт для входа пользователя в систему.
    Возвращает UUID пользователя.
    """
    try:
        # Извлекаем заголовок Authorization
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Basic '):
            return jsonify({'error': 'Authorization header is missing'}), 401

        # Извлекаем закодированную часть
        auth_parts = auth_header.split(' ', 1)
        if len(auth_parts) != 2 or not auth_parts[1].strip():
            return jsonify({'error': 'Invalid authorization header format'}), 401

        auth_encoded = auth_parts[1]
        
        # Декодируем Base64
        try:
            auth_decoded = base64.b64decode(auth_encoded).decode('utf-8')
        except BinasciiError:
            return jsonify({'error': 'Invalid base64 encoding'}), 401
        
        # Разбираем логин:пароль
        login_password_parts = auth_decoded.split(':', 1)
        if len(login_password_parts) != 2:
            return jsonify({'error': 'Invalid authorization header format'}), 401
        
        login, password = login_password_parts

        # Аутентифицируем пользователя
        user_id = user_service.authenticate(login, password)
        if user_id is None:
            return jsonify({'error': 'Invalid credentials'}), 401
        
        # Возвращаем UUID
        return jsonify({'user_id': user_id}), 200
    
    except Exception as e:
        return jsonify({'error': str(e)}), 500
