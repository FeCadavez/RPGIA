# Sistema de Memória Persistente - RPGIA

## Visão Geral

O sistema de memória persistente do RPGIA é responsável por armazenar e consultar todo o histórico relevante do jogo em um banco de dados PostgreSQL. Este sistema permite que o modelo GPT-OSS tenha acesso ao contexto completo da sessão de jogo, incluindo chat, ações, combates, inventário e narrativas.

## Arquitetura

### Módulos Principais

- **`src/memory/db_handler.py`**: Classe principal `MemoryHandler` e funções de conveniência
- **`src/memory/__init__.py`**: Interface pública do módulo
- **`database_setup.sql`**: Script de configuração do banco de dados
- **`test_memory_system.py`**: Script de teste e demonstração

### Estrutura do Banco de Dados

O sistema utiliza 7 tabelas principais:

1. **`chat_history`**: Histórico de conversas entre jogador e IA
2. **`player_actions`**: Ações realizadas pelo jogador
3. **`combat_states`**: Estados de combate (vida de monstros e jogador)
4. **`narratives`**: Narrativas geradas pelo sistema
5. **`inventory_changes`**: Mudanças no inventário do jogador
6. **`character_status`**: Status e atributos dos personagens
7. **`narrative_dataset`**: Dataset de cenários e narrativas de referência

## Configuração

### 1. Instalação do PostgreSQL

```bash
# Ubuntu/Debian
sudo apt-get install postgresql postgresql-contrib

# Windows
# Baixar e instalar do site oficial: https://www.postgresql.org/download/windows/

# macOS
brew install postgresql
```

### 2. Configuração do Banco

```bash
# Executar como usuário postgres
sudo -u postgres psql

# Executar o script de configuração
\i database_setup.sql
```

### 3. Configuração do Python

```bash
# Instalar dependências
pip install psycopg2-binary
```

### 4. Configuração de Credenciais

Editar `src/memory/db_handler.py` e ajustar as credenciais:

```python
DB_CONFIG = {
    'host': 'localhost',
    'database': 'rpgia_db',
    'user': 'rpgia_user',
    'password': 'rpgia_password',
    'port': 5432
}
```

## Uso Básico

### Importação

```python
from memory import (
    save_chat, save_action, save_combat_state,
    fetch_chat_history, fetch_player_actions
)
```

### Exemplos de Uso

#### 1. Salvar Interação de Chat

```python
# Salvar mensagem do jogador e resposta da IA
success = save_chat(
    player_id="player_123",
    message="Vou explorar a caverna",
    response="Você adentra a caverna escura. O ar está úmido...",
    session_id="session_001"
)
```

#### 2. Salvar Ação do Jogador

```python
# Salvar ação e resultado
success = save_action(
    player_id="player_123",
    action="Ataque com espada",
    outcome="Dano: 15, Goblin derrotado",
    session_id="session_001"
)
```

#### 3. Salvar Estado de Combate

```python
# Salvar status de monstros e jogador
success = save_combat_state(
    combat_id="battle_001",
    monster_status={
        "name": "Goblin",
        "hp": 5,
        "max_hp": 20,
        "status": "sangrando"
    },
    player_status={
        "hp": 45,
        "max_hp": 50,
        "mana": 30,
        "max_mana": 40,
        "status": "normal"
    },
    session_id="session_001"
)
```

#### 4. Consultar Histórico

```python
# Buscar últimas 10 mensagens de chat
chat_history = fetch_chat_history("player_123", last_n=10)
for chat in chat_history:
    print(f"{chat['timestamp']}: {chat['message']}")

# Buscar ações recentes
actions = fetch_player_actions("player_123", last_n=5)
for action in actions:
    print(f"{action['timestamp']}: {action['action']}")
```

## Funções Disponíveis

### Funções de Salvamento

- `save_chat(player_id, message, response, session_id=None)`
- `save_action(player_id, action, outcome=None, session_id=None)`
- `save_combat_state(combat_id, monster_status, player_status, session_id=None)`
- `save_narrative(player_id, content, narrative_type=None, context=None, session_id=None)`
- `save_inventory_change(player_id, item_name, change_type, quantity=1, session_id=None)`
- `save_character_status(player_id, character_data, session_id=None)`

### Funções de Consulta

- `fetch_chat_history(player_id, last_n=20)`
- `fetch_player_actions(player_id, last_n=20)`
- `fetch_combat_history(combat_id)`
- `fetch_character_status(player_id, last_n=5)`
- `fetch_inventory_history(player_id, last_n=20)`
- `fetch_dataset_scenario(category=None, limit=5)`

## Integração com o Sistema

### 1. Integração com Chat

```python
# No módulo de chat, após gerar resposta da IA
from memory import save_chat

def process_chat_message(player_id, message, ai_response):
    # Salvar no histórico
    save_chat(player_id, message, ai_response)
    
    # Processar resposta
    return ai_response
```

### 2. Integração com Combate

```python
# No módulo de combate, após cada turno
from memory import save_combat_state, save_action

def process_combat_turn(player_id, combat_id, player_action, outcome):
    # Salvar ação
    save_action(player_id, player_action, outcome)
    
    # Salvar estado atual
    save_combat_state(combat_id, monster_status, player_status)
```

### 3. Integração com Narrativa

```python
# No módulo de narrativa, após gerar conteúdo
from memory import save_narrative, fetch_chat_history

def generate_narrative(player_id, context):
    # Buscar contexto do chat
    chat_history = fetch_chat_history(player_id, last_n=5)
    
    # Gerar narrativa baseada no contexto
    narrative = ai_generate_narrative(chat_history, context)
    
    # Salvar narrativa
    save_narrative(player_id, narrative, "exploracao", context)
    
    return narrative
```

## Dataset de Narrativas

O sistema inclui integração com o dataset de narrativas gerado anteriormente:

```python
from memory import MemoryHandler

# Inserir dataset no banco
handler = MemoryHandler()
with open('data/narrative_dataset.json', 'r') as f:
    dataset = json.load(f)

# Preparar dados
dataset_data = []
for example in dataset['narrative_examples']:
    dataset_data.append({
        'category': example['tipo'],
        'scenario': example['cenario'],
        'context': {
            'local': example['local'],
            'npc': example['npc'],
            'clima': example['clima']
        }
    })

# Inserir no banco
handler.insert_dataset_data(dataset_data)
```

## Performance e Otimização

### Índices Criados

O sistema cria automaticamente índices para otimizar consultas:

- `idx_chat_player_id`: Busca por jogador no chat
- `idx_chat_timestamp`: Ordenação por tempo no chat
- `idx_actions_player_id`: Busca por jogador nas ações
- `idx_combat_combat_id`: Busca por combate específico
- `idx_dataset_category`: Busca por categoria no dataset

### Pool de Conexões

O sistema utiliza um pool de conexões PostgreSQL para melhor performance:

```python
# Configuração do pool
pool = SimpleConnectionPool(
    minconn=1,
    maxconn=10,
    **db_config
)
```

## Tratamento de Erros

O sistema inclui tratamento robusto de erros:

```python
try:
    success = save_chat(player_id, message, response)
    if not success:
        logger.error("Falha ao salvar chat")
except Exception as e:
    logger.error(f"Erro no sistema de memória: {e}")
    # Fallback para armazenamento local ou continuar sem salvar
```

## Testes

Execute o script de teste para verificar a funcionalidade:

```bash
python test_memory_system.py
```

O script testa:
- Salvamento de todos os tipos de dados
- Consultas e recuperação de dados
- Integração com dataset
- Performance básica

## Monitoramento

### Logs

O sistema gera logs detalhados:

```python
import logging
logging.basicConfig(level=logging.INFO)

# Logs incluem:
# - Conexões com banco
# - Operações de salvamento
# - Erros e exceções
# - Performance de consultas
```

### Métricas

Monitorar tabelas importantes:

```sql
-- Verificar tamanho das tabelas
SELECT 
    schemaname,
    tablename,
    pg_size_pretty(pg_total_relation_size(schemaname||'.'||tablename)) as size
FROM pg_tables 
WHERE schemaname = 'public'
ORDER BY pg_total_relation_size(schemaname||'.'||tablename) DESC;

-- Verificar crescimento
SELECT 
    table_name,
    COUNT(*) as row_count
FROM information_schema.tables t
JOIN (
    SELECT 'chat_history' as table_name, COUNT(*) as cnt FROM chat_history
    UNION ALL
    SELECT 'player_actions', COUNT(*) FROM player_actions
    UNION ALL
    SELECT 'combat_states', COUNT(*) FROM combat_states
) stats ON t.table_name = stats.table_name
WHERE t.table_schema = 'public'
GROUP BY table_name, cnt;
```

## Manutenção

### Backup

```bash
# Backup completo
pg_dump rpgia_db > rpgia_backup_$(date +%Y%m%d).sql

# Backup apenas dados
pg_dump --data-only rpgia_db > rpgia_data_$(date +%Y%m%d).sql
```

### Limpeza

```sql
-- Limpar dados antigos (exemplo: mais de 30 dias)
DELETE FROM chat_history 
WHERE timestamp < NOW() - INTERVAL '30 days';

DELETE FROM player_actions 
WHERE timestamp < NOW() - INTERVAL '30 days';
```

## Próximos Passos

1. **Integração com UI**: Conectar o sistema de memória aos widgets da interface
2. **Cache Inteligente**: Implementar cache em memória para consultas frequentes
3. **Análise de Dados**: Criar relatórios e análises do comportamento do jogador
4. **Backup Automático**: Implementar backup automático dos dados
5. **Migração de Dados**: Ferramentas para migrar dados de sessões antigas

## Suporte

Para problemas ou dúvidas:

1. Verificar logs do sistema
2. Executar script de teste
3. Verificar conectividade com PostgreSQL
4. Consultar documentação do psycopg2

