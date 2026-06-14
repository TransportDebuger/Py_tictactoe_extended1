"""
Модуль содержит класс BoardMapper, который отвечает за преобразование (маппинг) 
данных между моделью доски в слое домена (domain) и моделью доски в слое источника данных 
(datasource). Это необходимо для обеспечения изоляции слоев: слой datasource работает 
со своими моделями, а слой domain — со своими, и маппер служит адаптером между ними.
"""

from domain.model.board import Board as DomainBoard
from datasource.model.board import Board as DsBoard

class BoardMapper:
    """
    Маппер для преобразования между domain и datasource моделями доски.
    
    Назначение:
    Класс предоставляет статические методы для конвертации объектов доски из одной 
    модели в другую. Это позволяет хранить данные в формате, удобном для хранения, 
    и использовать их в бизнес-логике в другом формате.
    """

    @staticmethod
    def to_domain(ds_board: DsBoard) -> DomainBoard:
        """
        Преобразует модель доски из слоя datasource в модель доски из слоя domain.

        
        Аргументы:
            ds_board (DsBoard): Объект модели доски из слоя datasource.

        Возвращает:
            DomainBoard: Новый объект модели доски из слоя domain.
        """
        return DomainBoard(state=ds_board.state)


    @staticmethod
    def to_datasource(domain_board: DomainBoard) -> DsBoard:
        """
        Преобразует модель доски из слоя domain в модель доски из слоя datasource.

        Аргументы:
            domain_board (DomainBoard): Объект модели доски из слоя domain.

        
        Возвращает:
            DsBoard: Новый объект модели доски из слоя datasource.
        """
        return DsBoard(state=domain_board.state)