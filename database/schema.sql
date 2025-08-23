-- =====================================================
-- SCHEMA INICIAL PARA RPGIA - SISTEMA DE RPG SOLO
-- =====================================================

-- Criação do banco de dados (executar como superuser)
-- CREATE DATABASE rpgia_db;
-- \c rpgia_db;

-- Extensões necessárias
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- =====================================================
-- TABELAS PRINCIPAIS
-- =====================================================

-- Tabela de personagens do jogador
CREATE TABLE characters (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    class VARCHAR(50) NOT NULL,
    level INTEGER DEFAULT 1,
    experience INTEGER DEFAULT 0,
    
    -- Atributos básicos
    strength INTEGER DEFAULT 10,
    dexterity INTEGER DEFAULT 10,
    constitution INTEGER DEFAULT 10,
    intelligence INTEGER DEFAULT 10,
    wisdom INTEGER DEFAULT 10,
    charisma INTEGER DEFAULT 10,
    
    -- Atributos derivados
    max_hp INTEGER DEFAULT 10,
    current_hp INTEGER DEFAULT 10,
    armor_class INTEGER DEFAULT 10,
    initiative INTEGER DEFAULT 0,
    
    -- Informações adicionais
    background TEXT,
    personality_traits TEXT,
    ideals TEXT,
    bonds TEXT,
    flaws TEXT,
    
    -- Metadados
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Tabela de NPCs (Non-Player Characters)
CREATE TABLE npcs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50) NOT NULL, -- 'ally', 'enemy', 'neutral', 'quest_giver'
    location_id UUID,
    
    -- Atributos (simplificados para NPCs)
    level INTEGER DEFAULT 1,
    max_hp INTEGER DEFAULT 10,
    current_hp INTEGER DEFAULT 10,
    armor_class INTEGER DEFAULT 10,
    
    -- Características
    personality TEXT,
    background TEXT,
    motivations TEXT,
    relationships TEXT, -- JSON string com relacionamentos
    
    -- Metadados
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Tabela de locações/cenários
CREATE TABLE locations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50) NOT NULL, -- 'city', 'dungeon', 'forest', 'tavern', etc.
    description TEXT,
    
    -- Coordenadas do mundo (para futuras expansões)
    x_coordinate INTEGER,
    y_coordinate INTEGER,
    
    -- Conexões com outras locações
    connected_locations TEXT, -- JSON array de UUIDs
    
    -- Metadados
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Tabela de histórico de jogo
CREATE TABLE game_history (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    character_id UUID REFERENCES characters(id),
    session_id UUID,
    
    -- Informações da ação
    action_type VARCHAR(50) NOT NULL, -- 'combat', 'exploration', 'social', 'rest'
    action_description TEXT,
    
    -- Resultados
    dice_rolls TEXT, -- JSON array com rolagens
    outcomes TEXT, -- JSON com resultados
    
    -- Contexto narrativo
    narrative_context TEXT,
    llm_generated_narrative TEXT,
    
    -- Metadados
    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    location_id UUID REFERENCES locations(id)
);

-- Tabela de sessões de jogo
CREATE TABLE game_sessions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    character_id UUID REFERENCES characters(id),
    session_name VARCHAR(100),
    
    -- Estado da sessão
    current_location_id UUID REFERENCES locations(id),
    session_state TEXT, -- JSON com estado atual
    
    -- Metadados
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    ended_at TIMESTAMP,
    is_active BOOLEAN DEFAULT TRUE
);

-- Tabela de itens/equipamentos
CREATE TABLE items (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(100) NOT NULL,
    type VARCHAR(50) NOT NULL, -- 'weapon', 'armor', 'consumable', 'tool'
    rarity VARCHAR(20) DEFAULT 'common',
    
    -- Propriedades
    description TEXT,
    properties TEXT, -- JSON com propriedades específicas
    weight DECIMAL(5,2) DEFAULT 0,
    value INTEGER DEFAULT 0,
    
    -- Metadados
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de inventário (relacionamento many-to-many)
CREATE TABLE character_inventory (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    character_id UUID REFERENCES characters(id),
    item_id UUID REFERENCES items(id),
    quantity INTEGER DEFAULT 1,
    equipped BOOLEAN DEFAULT FALSE,
    
    -- Metadados
    acquired_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de quests/missões
CREATE TABLE quests (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title VARCHAR(200) NOT NULL,
    description TEXT,
    quest_giver_id UUID REFERENCES npcs(id),
    
    -- Estado da quest
    status VARCHAR(20) DEFAULT 'available', -- 'available', 'active', 'completed', 'failed'
    difficulty INTEGER DEFAULT 1,
    
    -- Objetivos
    objectives TEXT, -- JSON array com objetivos
    rewards TEXT, -- JSON com recompensas
    
    -- Metadados
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Tabela de progresso de quests
CREATE TABLE quest_progress (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    quest_id UUID REFERENCES quests(id),
    character_id UUID REFERENCES characters(id),
    
    -- Progresso
    current_objective INTEGER DEFAULT 0,
    objectives_completed TEXT, -- JSON array com objetivos completados
    
    -- Metadados
    started_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    completed_at TIMESTAMP
);

-- =====================================================
-- ÍNDICES PARA PERFORMANCE
-- =====================================================

-- Índices para consultas frequentes
CREATE INDEX idx_characters_name ON characters(name);
CREATE INDEX idx_characters_active ON characters(is_active);
CREATE INDEX idx_npcs_type ON npcs(type);
CREATE INDEX idx_npcs_location ON npcs(location_id);
CREATE INDEX idx_locations_type ON locations(type);
CREATE INDEX idx_game_history_character ON game_history(character_id);
CREATE INDEX idx_game_history_timestamp ON game_history(timestamp);
CREATE INDEX idx_game_sessions_active ON game_sessions(is_active);
CREATE INDEX idx_quests_status ON quests(status);

-- =====================================================
-- FUNÇÕES E TRIGGERS
-- =====================================================

-- Função para atualizar timestamp de updated_at
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- Triggers para atualizar updated_at automaticamente
CREATE TRIGGER update_characters_updated_at BEFORE UPDATE ON characters
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_npcs_updated_at BEFORE UPDATE ON npcs
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_locations_updated_at BEFORE UPDATE ON locations
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_items_updated_at BEFORE UPDATE ON items
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_quests_updated_at BEFORE UPDATE ON quests
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- =====================================================
-- DADOS INICIAIS
-- =====================================================

-- Inserir locação inicial (Taverna do Dragão Dourado)
INSERT INTO locations (name, type, description, x_coordinate, y_coordinate) VALUES
('Taverna do Dragão Dourado', 'tavern', 'Uma taverna aconchegante no centro da cidade. O cheiro de cerveja e comida caseira enche o ar. Vários aventureiros se reúnem aqui para trocar histórias e procurar trabalho.', 0, 0);

-- Inserir NPC inicial (Taverneiro)
INSERT INTO npcs (name, type, location_id, personality, background) VALUES
('Gareth, o Taverneiro', 'ally', (SELECT id FROM locations WHERE name = 'Taverna do Dragão Dourado'), 
'Gareth é um homem robusto de meia-idade com uma barba bem cuidada. Ele é amigável e sempre tem uma história para contar sobre aventureiros que passaram por sua taverna.', 
'Gareth herdou a taverna de seu pai e tem servido aventureiros por mais de 20 anos. Ele conhece todos os rumores da cidade e pode ser uma fonte valiosa de informações.');

-- Inserir alguns itens básicos
INSERT INTO items (name, type, rarity, description, weight, value) VALUES
('Espada Curta', 'weapon', 'common', 'Uma espada curta bem equilibrada, perfeita para combate corpo a corpo.', 2.0, 10),
('Armadura de Couro', 'armor', 'common', 'Armadura leve feita de couro tratado, oferece proteção básica sem comprometer a mobilidade.', 5.0, 15),
('Poção de Cura Menor', 'consumable', 'common', 'Uma poção vermelha que restaura uma pequena quantidade de pontos de vida.', 0.5, 25);

-- =====================================================
-- COMENTÁRIOS FINAIS
-- =====================================================

-- Este schema fornece a base para:
-- 1. Gerenciamento completo de personagens
-- 2. Sistema de NPCs dinâmicos
-- 3. Mapa de locações interconectadas
-- 4. Histórico detalhado de todas as ações
-- 5. Sistema de quests e progressão
-- 6. Inventário e equipamentos
-- 7. Sessões de jogo persistentes

-- Para expandir o sistema, considere adicionar:
-- - Tabelas para magias e habilidades
-- - Sistema de crafting
-- - Economia e comércio
-- - Sistema de reputação
-- - Eventos aleatórios
-- - Sistema de clima e tempo

