"""
Модуль содержит класс Container, который является центральным компонентом системы 
внедрения зависимостей (Dependency Injection) для приложения "Крестики-нолики". 
Он определяет, как и в каком порядке создаются и связываются между собой различные 
компоненты приложения (хранилища, репозитории, сервисы), обеспечивая гибкость и 
тестируемость кода.
"""

from dependency_injector import containers, providers
from datasource.repository.game_repository import GameRepository
from datasource.repository.user_repository import UserRepository
from domain.service.game_service_impl import GameServiceImpl
from domain.service.user_service_impl import UserServiceImpl

class Container(containers.DeclarativeContainer):
    """
    Контейнер зависимостей для всего приложения.

    Назначение:
    Класс Container наследуется от DeclarativeContainer и служит для декларативного 
    описания графа зависимостей. Он определяет, какие компоненты создаются и как они зависят друг от друга.
    """

    wiring_config = containers.WiringConfiguration(modules=["web.route.game", "web.route.auth"])
    """Конфигурация для автоматической привязки (wiring) зависимостей к указанным модулям."""

    game_repository = providers.Factory(GameRepository)
    """Провайдер, который создает новый экземпляр GameRepository."""
    
    game_service = providers.Factory(GameServiceImpl, repository=game_repository)
    """Провайдер, который создает новый экземпляр GameServiceImpl, инжектируя в него экземпляр game_repository."""
    
    user_repository = providers.Factory(UserRepository)
    """Провайдер, который создает новый экземпляр UserRepository."""
    
    user_service = providers.Factory(UserServiceImpl, user_repository=user_repository)
    """Провайдер, который создает новый экземпляр UserServiceImpl, инжектируя в него экземпляр user_repository."""
