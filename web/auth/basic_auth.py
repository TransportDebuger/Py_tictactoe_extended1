"""
Модуль содержит декоратор для реализации Basic Authentication в Flask.
"""

import base64
from binascii import Error as BinasciiError
from functools import wraps
from flask import request, jsonify
from dependency_injector.wiring import inject, Provide
from di.container import Container

def require_basic_auth(f):
    """
    Декоратор для защиты Flask-роутов с помощью Basic Auth.

    Извлекает и проверяет логин и пароль из заголовка Authorization.
    Аутентифицирует пользователя через UserService и добавляет user_id в объект запроса.

    Успешная аутентификация добавляет user_id в объект запроса.
    """
    @wraps(f)
    @inject
    def decorated_function(*args, user_service: 'UserService' = Provide[Container.user_service], **kwargs):
        # Извлекаем заголовок Authorization
        auth_header = request.headers.get('Authorization')
        if not auth_header or not auth_header.startswith('Basic '):
            return jsonify({'error': 'Authorization header is missing or invalid'}), 401

        try:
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
        except Exception as e:
            return jsonify({'error': 'Invalid authorization header format'}), 401

        # Аутентифицируем пользователя
        user_id = user_service.authenticate(login, password)
        if user_id is None:
            return jsonify({'error': 'Invalid credentials'}), 401

        # Добавляем user_id в запрос для использования в роуте
        request.user_id = user_id
        return f(*args, **kwargs)
    
    return decorated_function
