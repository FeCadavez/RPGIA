-- =====================================================
-- SCRIPT DE INICIALIZAÇÃO DO BANCO DE DADOS RPGIA
-- =====================================================
-- Execute este script como superuser (postgres) no PostgreSQL

-- Criação do banco de dados
CREATE DATABASE rpgia_db
    WITH 
    OWNER = postgres
    ENCODING = 'UTF8'
    LC_COLLATE = 'Portuguese_Brazil.1252'
    LC_CTYPE = 'Portuguese_Brazil.1252'
    TABLESPACE = pg_default
    CONNECTION LIMIT = -1;

-- Conectar ao banco criado
\c rpgia_db;

-- Executar o schema principal
\i schema.sql;

-- Verificar se tudo foi criado corretamente
\dt;

-- Mostrar as tabelas criadas
SELECT table_name, table_type 
FROM information_schema.tables 
WHERE table_schema = 'public' 
ORDER BY table_name;

-- Verificar dados iniciais
SELECT 'Locations:' as info;
SELECT name, type FROM locations;

SELECT 'NPCs:' as info;
SELECT name, type FROM npcs;

SELECT 'Items:' as info;
SELECT name, type, rarity FROM items;

-- Mensagem de sucesso
\echo '========================================='
\echo 'BANCO DE DADOS RPGIA CRIADO COM SUCESSO!'
\echo '========================================='
\echo 'Tabelas criadas:'
\echo '- characters (personagens do jogador)'
\echo '- npcs (personagens não-jogador)'
\echo '- locations (locações/cenários)'
\echo '- game_history (histórico de jogo)'
\echo '- game_sessions (sessões de jogo)'
\echo '- items (itens/equipamentos)'
\echo '- character_inventory (inventário)'
\echo '- quests (missões)'
\echo '- quest_progress (progresso de missões)'
\echo ''
\echo 'Dados iniciais inseridos:'
\echo '- 1 locação (Taverna do Dragão Dourado)'
\echo '- 1 NPC (Gareth, o Taverneiro)'
\echo '- 3 itens básicos'
\echo ''
\echo 'Próximo passo: Configure as variáveis de ambiente'
\echo 'e execute o sistema Python!'

