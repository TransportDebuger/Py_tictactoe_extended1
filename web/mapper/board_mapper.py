"""
Модуль board_mapper.py (web)

Назначение:
Этот модуль содержит класс BoardMapper, который отвечает за преобразование (маппинг) 
данных между моделью доски в слое домена (domain) и моделью доски в веб-слое (web). 
Это необходимо для обеспечения изоляции бизнес-логики от деталей API.
"""

from web.model.board import Board as WebBoard
from domain.model.board import Board as DomainBoard

class BoardMapper:
    """
    Маппер для преобразования между domain и web моделями доски.
    
    Назначение:
    Класс предоставляет статические методы для конвертации объектов доски из одной 
    модели в другую. Это позволяет веб-слою использовать свои модели для валидации 
    JSON, а слою domain — свои модели для бизнес-логики.
    """

    @staticmethod
    def to_domain(web_board: WebBoard) -> DomainBoard:
        """
        Преобразует модель доски из веб-слоя в модель доски из слоя domain.

        Аргументы:
            web_board (WebBoard): Объект модели доски из веб-слоя.

        Возвращает:
            DomainBoard: Новый объект модели доски из слоя domain.
        """
        return DomainBoard(state=web_board.state)

    
    @staticmethod
    def to_web(domain_board: DomainBoard) -> WebBoard:
        """
        Преобразует модель доски из слоя domain в модель доски из веб-слоя.

        Аргументы:
            domain_board (DomainBoard): Объект модели доски из слоя domain.

        
        Возвращает:
            WebBoard: Новый объект модели доски из веб-слоя.
        """
        return WebBoard(state=domain_board.state)