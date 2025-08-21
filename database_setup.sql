-- Script de configuração do banco de dados PostgreSQL para RPGIA
-- Sistema de memória persistente

-- 1. Criar banco de dados
CREATE DATABASE rpgia_db;

-- 2. Criar usuário
CREATE USER rpgia_user WITH PASSWORD 'rpgia_password';

-- 3. Conceder privilégios
GRANT ALL PRIVILEGES ON DATABASE rpgia_db TO rpgia_user;

-- 4. Conectar ao banco rpgia_db
\c rpgia_db;

-- 5. Conceder privilégios no schema public
GRANT ALL ON SCHEMA public TO rpgia_user;
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO rpgia_user;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO rpgia_user;

-- 6. Configurar extensões necessárias
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- 7. Criar tabelas (serão criadas automaticamente pelo Python, mas aqui está a estrutura)

-- Tabela de histórico de chat
CREATE TABLE IF NOT EXISTS chat_history (
    id SERIAL PRIMARY KEY,
    player_id VARCHAR(50) NOT NULL,
    message TEXT NOT NULL,
    response TEXT NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    session_id VARCHAR(50)
);

-- Tabela de ações do jogador
CREATE TABLE IF NOT EXISTS player_actions (
    id SERIAL PRIMARY KEY,
    player_id VARCHAR(50) NOT NULL,
    action TEXT NOT NULL,
    outcome TEXT,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    session_id VARCHAR(50)
);

-- Tabela de estado de combate
CREATE TABLE IF NOT EXISTS combat_states (
    id SERIAL PRIMARY KEY,
    combat_id VARCHAR(50) NOT NULL,
    monster_status JSONB,
    player_status JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    session_id VARCHAR(50)
);

-- Tabela de narrativas
CREATE TABLE IF NOT EXISTS narratives (
    id SERIAL PRIMARY KEY,
    player_id VARCHAR(50) NOT NULL,
    narrative_type VARCHAR(50),
    content TEXT NOT NULL,
    context JSONB,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    session_id VARCHAR(50)
);

-- Tabela de mudanças de inventário
CREATE TABLE IF NOT EXISTS inventory_changes (
    id SERIAL PRIMARY KEY,
    player_id VARCHAR(50) NOT NULL,
    item_name VARCHAR(100) NOT NULL,
    change_type VARCHAR(20) NOT NULL, -- 'add', 'remove', 'use'
    quantity INTEGER DEFAULT 1,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    session_id VARCHAR(50)
);

-- Tabela de status de personagens
CREATE TABLE IF NOT EXISTS character_status (
    id SERIAL PRIMARY KEY,
    player_id VARCHAR(50) NOT NULL,
    character_data JSONB NOT NULL,
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    session_id VARCHAR(50)
);

-- Tabela do dataset de narrativas
CREATE TABLE IF NOT EXISTS narrative_dataset (
    id SERIAL PRIMARY KEY,
    category VARCHAR(50),
    scenario TEXT NOT NULL,
    context JSONB,
    metadata JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- 8. Criar índices para melhor performance
CREATE INDEX IF NOT EXISTS idx_chat_player_id ON chat_history(player_id);
CREATE INDEX IF NOT EXISTS idx_chat_timestamp ON chat_history(timestamp);
CREATE INDEX IF NOT EXISTS idx_actions_player_id ON player_actions(player_id);
CREATE INDEX IF NOT EXISTS idx_combat_combat_id ON combat_states(combat_id);
CREATE INDEX IF NOT EXISTS idx_narratives_player_id ON narratives(player_id);
CREATE INDEX IF NOT EXISTS idx_inventory_player_id ON inventory_changes(player_id);
CREATE INDEX IF NOT EXISTS idx_character_player_id ON character_status(player_id);
CREATE INDEX IF NOT EXISTS idx_dataset_category ON narrative_dataset(category);

-- 9. Conceder privilégios nas tabelas
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO rpgia_user;
GRANT USAGE, SELECT ON ALL SEQUENCES IN SCHEMA public TO rpgia_user;

-- 10. Verificar configuração
SELECT 
    table_name, 
    table_type 
FROM information_schema.tables 
WHERE table_schema = 'public' 
ORDER BY table_name;

-- 11. Mostrar estatísticas
SELECT 
    schemaname,
    tablename,
    attname,
    n_distinct,
    correlation
FROM pg_stats 
WHERE schemaname = 'public' 
ORDER BY tablename, attname;
