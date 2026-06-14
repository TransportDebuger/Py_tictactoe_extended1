-- init.sql
-- Скрипт для инициализации базы данных PostgreSQL для проекта Tic-Tac-Toe

-- Важно:
-- В Docker-контейнере база данных создаётся на основе переменной окружения POSTGRES_DB.
-- Этот скрипт предполагает, что он выполняется внутри уже выбранной базы данных.
-- Команды CREATE DATABASE / \c нужны только при ручном запуске через psql вне Docker.
-- CREATE DATABASE tictactoe_db WITH OWNER tictactoe_user;

-- Подключение к базе данных (в psql: \c tictactoe_db)
-- \c tictactoe_db

-- Создание пользователя для приложения
CREATE USER gameuser WITH PASSWORD 'gamepass';

-- Предоставление прав доступа к базе данных
GRANT ALL PRIVILEGES ON DATABASE tictactoe_db TO gameuser;

-- Предоставление прав на схему public
GRANT ALL PRIVILEGES ON SCHEMA public TO gameuser;

-- Предоставление прав на все таблицы
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO gameuser;

-- Предоставление прав на все последовательности (для AUTO_INCREMENT)
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO gameuser;

-- Установка прав по умолчанию для будущих объектов
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON TABLES TO gameuser;
ALTER DEFAULT PRIVILEGES IN SCHEMA public GRANT ALL ON SEQUENCES TO gameuser;

-- Создание таблицы пользователей
CREATE TABLE IF NOT EXISTS users (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    login VARCHAR(255) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Создание таблицы игр
CREATE TABLE IF NOT EXISTS games (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    state INTEGER[3][3] NOT NULL DEFAULT '{{0,0,0},{0,0,0},{0,0,0}}', -- 0: пусто, 1: игрок1, 2: игрок2
    current_turn UUID, -- UUID игрока, который должен сделать следующий ход
    status VARCHAR(50) NOT NULL DEFAULT 'waiting', -- 'waiting', 'playing', 'draw', 'player1_win', 'player2_win'
    player1_id UUID REFERENCES users(id) ON DELETE SET NULL,
    player2_id VARCHAR(255),  -- UUID игрока или 'computer' (строка для компьютера)
    winner_id UUID REFERENCES users(id) ON DELETE SET NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Создание индекса для ускорения поиска активных игр
CREATE INDEX IF NOT EXISTS idx_games_status ON games(status) WHERE status = 'waiting';

-- Создание функции для автоматического обновления поля updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Привязка функции к таблице games
CREATE TRIGGER update_games_updated_at BEFORE UPDATE ON games
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- Создание расширения для генерации UUID (обычно уже включено)
-- CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
