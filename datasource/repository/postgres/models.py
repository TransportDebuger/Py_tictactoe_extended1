from sqlalchemy import Column, Integer, String, ARRAY, ForeignKey, TIMESTAMP, text
from sqlalchemy.dialects.postgresql import UUID as PG_UUID
from sqlalchemy.orm import relationship
from .alchemy_base import Base
import uuid


class UserEntity(Base):
    """
    Модель SQLAlchemy для таблицы пользователей.
    """
    __tablename__ = 'users'

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("gen_random_uuid()"))
    login = Column(String(255), unique=True, nullable=False)
    password_hash = Column(String(255), nullable=False)
    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP"))

    # Связь один-ко-многим: один пользователь может иметь несколько игр
    games_as_player1 = relationship("GameEntity", foreign_keys="[GameEntity.player1_id]", back_populates="player1")


class GameEntity(Base):
    """
    Модель SQLAlchemy для таблицы игр.
    """
    __tablename__ = 'games'

    id = Column(PG_UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, server_default=text("gen_random_uuid()"))
    state = Column(ARRAY(Integer, dimensions=2), nullable=False, server_default=text("'{{0,0,0},{0,0,0},{0,0,0}}'"))
    current_turn = Column(PG_UUID(as_uuid=True), nullable=True) # UUID пользователя, который сейчас ходит
    status = Column(String(50), nullable=False, server_default='waiting') # 'waiting', 'playing', 'draw', 'player1_win', 'player2_win'
    
    # Связи с таблицей users
    player1_id = Column(PG_UUID(as_uuid=True), ForeignKey('users.id'), nullable=True)
    player2_id = Column(String(255), nullable=True)  # UUID игрока или 'computer' (строка для компьютера)
    winner_id = Column(PG_UUID(as_uuid=True), nullable=True)  # UUID победителя

    created_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP"))
    updated_at = Column(TIMESTAMP(timezone=True), nullable=False, server_default=text("CURRENT_TIMESTAMP"))

    # Определение обратных связей
    player1 = relationship("UserEntity", foreign_keys=[player1_id], back_populates="games_as_player1")
