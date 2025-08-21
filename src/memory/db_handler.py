"""
Módulo de manipulação de banco de dados para memória persistente do RPGIA
Sistema de armazenamento e consulta de histórico do jogo no PostgreSQL
"""

import json
import logging
from datetime import datetime
from typing import Dict, List, Optional, Any, Tuple
import psycopg2
from psycopg2.extras import RealDictCursor
from psycopg2.pool import SimpleConnectionPool

logger = logging.getLogger(__name__)

import os
from dotenv import load_dotenv

# Carrega variáveis de ambiente
load_dotenv('config.env')

# Configuração do banco de dados
DB_CONFIG = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'rpgia_db'),
    'user': os.getenv('DB_USER', 'postgres'),
    'password': os.getenv('DB_PASSWORD', ''),
    'port': int(os.getenv('DB_PORT', '5432'))
}

class MemoryHandler:
    """Classe principal para gerenciar a memória persistente do RPGIA"""
    
    def __init__(self, db_config: Optional[Dict] = None):
        """
        Inicializa o handler de memória
        
        Args:
            db_config: Configuração do banco de dados (opcional)
        """
        self.db_config = db_config or DB_CONFIG
        self.pool = None
        self._init_connection_pool()
        self._create_tables()
    
    def _init_connection_pool(self):
        """Inicializa o pool de conexões"""
        try:
            self.pool = SimpleConnectionPool(
                minconn=1,
                maxconn=10,
                **self.db_config
            )
            logger.info("Pool de conexões PostgreSQL inicializado")
        except Exception as e:
            logger.error(f"Erro ao inicializar pool de conexões: {e}")
            raise
    
    def _get_connection(self):
        """Obtém uma conexão do pool"""
        return self.pool.getconn()
    
    def _return_connection(self, conn):
        """Retorna uma conexão ao pool"""
        self.pool.putconn(conn)
    
    def _create_tables(self):
        """Cria as tabelas necessárias se não existirem"""
        conn = self._get_connection()
        try:
            with conn.cursor() as cursor:
                # Tabela de chat
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS chat_history (
                        id SERIAL PRIMARY KEY,
                        player_id VARCHAR(50) NOT NULL,
                        message TEXT NOT NULL,
                        response TEXT NOT NULL,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        session_id VARCHAR(50)
                    )
                """)
                
                # Tabela de ações do jogador
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS player_actions (
                        id SERIAL PRIMARY KEY,
                        player_id VARCHAR(50) NOT NULL,
                        action TEXT NOT NULL,
                        outcome TEXT,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        session_id VARCHAR(50)
                    )
                """)
                
                # Tabela de estado de combate
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS combat_states (
                        id SERIAL PRIMARY KEY,
                        combat_id VARCHAR(50) NOT NULL,
                        monster_status JSONB,
                        player_status JSONB,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        session_id VARCHAR(50)
                    )
                """)
                
                # Tabela de narrativas
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS narratives (
                        id SERIAL PRIMARY KEY,
                        player_id VARCHAR(50) NOT NULL,
                        narrative_type VARCHAR(50),
                        content TEXT NOT NULL,
                        context JSONB,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        session_id VARCHAR(50)
                    )
                """)
                
                # Tabela de mudanças de inventário
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS inventory_changes (
                        id SERIAL PRIMARY KEY,
                        player_id VARCHAR(50) NOT NULL,
                        item_name VARCHAR(100) NOT NULL,
                        change_type VARCHAR(20) NOT NULL, -- 'add', 'remove', 'use'
                        quantity INTEGER DEFAULT 1,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        session_id VARCHAR(50)
                    )
                """)
                
                # Tabela de status de personagens
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS character_status (
                        id SERIAL PRIMARY KEY,
                        player_id VARCHAR(50) NOT NULL,
                        character_data JSONB NOT NULL,
                        timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                        session_id VARCHAR(50)
                    )
                """)
                
                # Tabela do dataset de narrativas
                cursor.execute("""
                    CREATE TABLE IF NOT EXISTS narrative_dataset (
                        id SERIAL PRIMARY KEY,
                        category VARCHAR(50),
                        scenario TEXT NOT NULL,
                        context JSONB,
                        metadata JSONB,
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                """)
                
                # Criar índices para melhor performance
                cursor.execute("""
                    CREATE INDEX IF NOT EXISTS idx_chat_player_id ON chat_history(player_id);
                    CREATE INDEX IF NOT EXISTS idx_chat_timestamp ON chat_history(timestamp);
                    CREATE INDEX IF NOT EXISTS idx_actions_player_id ON player_actions(player_id);
                    CREATE INDEX IF NOT EXISTS idx_combat_combat_id ON combat_states(combat_id);
                    CREATE INDEX IF NOT EXISTS idx_narratives_player_id ON narratives(player_id);
                    CREATE INDEX IF NOT EXISTS idx_inventory_player_id ON inventory_changes(player_id);
                    CREATE INDEX IF NOT EXISTS idx_character_player_id ON character_status(player_id);
                    CREATE INDEX IF NOT EXISTS idx_dataset_category ON narrative_dataset(category);
                """)
                
                conn.commit()
                logger.info("Tabelas criadas/verificadas com sucesso")
                
        except Exception as e:
            logger.error(f"Erro ao criar tabelas: {e}")
            conn.rollback()
            raise
        finally:
            self._return_connection(conn)
    
    def save_chat(self, player_id: str, message: str, response: str, session_id: Optional[str] = None) -> bool:
        """
        Salva uma entrada de chat no banco de dados
        
        Args:
            player_id: ID do jogador
            message: Mensagem do jogador
            response: Resposta da IA
            session_id: ID da sessão (opcional)
            
        Returns:
            bool: True se salvou com sucesso, False caso contrário
        """
        conn = self._get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO chat_history (player_id, message, response, session_id)
                    VALUES (%s, %s, %s, %s)
                """, (player_id, message, response, session_id))
                conn.commit()
                logger.debug(f"Chat salvo para player {player_id}")
                return True
        except Exception as e:
            logger.error(f"Erro ao salvar chat: {e}")
            conn.rollback()
            return False
        finally:
            self._return_connection(conn)
    
    def save_action(self, player_id: str, action: str, outcome: Optional[str] = None, session_id: Optional[str] = None) -> bool:
        """
        Salva uma ação do jogador no banco de dados
        
        Args:
            player_id: ID do jogador
            action: Ação realizada
            outcome: Resultado da ação (opcional)
            session_id: ID da sessão (opcional)
            
        Returns:
            bool: True se salvou com sucesso, False caso contrário
        """
        conn = self._get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO player_actions (player_id, action, outcome, session_id)
                    VALUES (%s, %s, %s, %s)
                """, (player_id, action, outcome, session_id))
                conn.commit()
                logger.debug(f"Ação salva para player {player_id}: {action}")
                return True
        except Exception as e:
            logger.error(f"Erro ao salvar ação: {e}")
            conn.rollback()
            return False
        finally:
            self._return_connection(conn)
    
    def save_combat_state(self, combat_id: str, monster_status: Dict, player_status: Dict, session_id: Optional[str] = None) -> bool:
        """
        Salva o estado de um combate no banco de dados
        
        Args:
            combat_id: ID único do combate
            monster_status: Status dos monstros (JSON)
            player_status: Status do jogador (JSON)
            session_id: ID da sessão (opcional)
            
        Returns:
            bool: True se salvou com sucesso, False caso contrário
        """
        conn = self._get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO combat_states (combat_id, monster_status, player_status, session_id)
                    VALUES (%s, %s, %s, %s)
                """, (combat_id, json.dumps(monster_status), json.dumps(player_status), session_id))
                conn.commit()
                logger.debug(f"Estado de combate salvo: {combat_id}")
                return True
        except Exception as e:
            logger.error(f"Erro ao salvar estado de combate: {e}")
            conn.rollback()
            return False
        finally:
            self._return_connection(conn)
    
    def save_narrative(self, player_id: str, content: str, narrative_type: Optional[str] = None, context: Optional[Dict] = None, session_id: Optional[str] = None) -> bool:
        """
        Salva uma narrativa gerada no banco de dados
        
        Args:
            player_id: ID do jogador
            content: Conteúdo da narrativa
            narrative_type: Tipo da narrativa (opcional)
            context: Contexto adicional (opcional)
            session_id: ID da sessão (opcional)
            
        Returns:
            bool: True se salvou com sucesso, False caso contrário
        """
        conn = self._get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO narratives (player_id, narrative_type, content, context, session_id)
                    VALUES (%s, %s, %s, %s, %s)
                """, (player_id, narrative_type, content, json.dumps(context) if context else None, session_id))
                conn.commit()
                logger.debug(f"Narrativa salva para player {player_id}")
                return True
        except Exception as e:
            logger.error(f"Erro ao salvar narrativa: {e}")
            conn.rollback()
            return False
        finally:
            self._return_connection(conn)
    
    def save_inventory_change(self, player_id: str, item_name: str, change_type: str, quantity: int = 1, session_id: Optional[str] = None) -> bool:
        """
        Salva uma mudança no inventário do jogador
        
        Args:
            player_id: ID do jogador
            item_name: Nome do item
            change_type: Tipo de mudança ('add', 'remove', 'use')
            quantity: Quantidade (padrão: 1)
            session_id: ID da sessão (opcional)
            
        Returns:
            bool: True se salvou com sucesso, False caso contrário
        """
        conn = self._get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO inventory_changes (player_id, item_name, change_type, quantity, session_id)
                    VALUES (%s, %s, %s, %s, %s)
                """, (player_id, item_name, change_type, quantity, session_id))
                conn.commit()
                logger.debug(f"Mudança de inventário salva: {player_id} {change_type} {item_name}")
                return True
        except Exception as e:
            logger.error(f"Erro ao salvar mudança de inventário: {e}")
            conn.rollback()
            return False
        finally:
            self._return_connection(conn)
    
    def save_character_status(self, player_id: str, character_data: Dict, session_id: Optional[str] = None) -> bool:
        """
        Salva o status atual de um personagem
        
        Args:
            player_id: ID do jogador
            character_data: Dados do personagem (JSON)
            session_id: ID da sessão (opcional)
            
        Returns:
            bool: True se salvou com sucesso, False caso contrário
        """
        conn = self._get_connection()
        try:
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO character_status (player_id, character_data, session_id)
                    VALUES (%s, %s, %s)
                """, (player_id, json.dumps(character_data), session_id))
                conn.commit()
                logger.debug(f"Status de personagem salvo: {player_id}")
                return True
        except Exception as e:
            logger.error(f"Erro ao salvar status de personagem: {e}")
            conn.rollback()
            return False
        finally:
            self._return_connection(conn)
    
    def fetch_chat_history(self, player_id: str, last_n: int = 20) -> List[Dict]:
        """
        Busca o histórico de chat de um jogador
        
        Args:
            player_id: ID do jogador
            last_n: Número de mensagens mais recentes (padrão: 20)
            
        Returns:
            List[Dict]: Lista de mensagens de chat
        """
        conn = self._get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT message, response, timestamp, session_id
                    FROM chat_history
                    WHERE player_id = %s
                    ORDER BY timestamp DESC
                    LIMIT %s
                """, (player_id, last_n))
                results = cursor.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Erro ao buscar histórico de chat: {e}")
            return []
        finally:
            self._return_connection(conn)
    
    def fetch_dataset_scenario(self, category: Optional[str] = None, limit: int = 5) -> List[Dict]:
        """
        Busca cenários do dataset de narrativas
        
        Args:
            category: Categoria específica (opcional)
            limit: Limite de resultados (padrão: 5)
            
        Returns:
            List[Dict]: Lista de cenários
        """
        conn = self._get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                if category:
                    cursor.execute("""
                        SELECT category, scenario, context, metadata
                        FROM narrative_dataset
                        WHERE category = %s
                        ORDER BY created_at DESC
                        LIMIT %s
                    """, (category, limit))
                else:
                    cursor.execute("""
                        SELECT category, scenario, context, metadata
                        FROM narrative_dataset
                        ORDER BY created_at DESC
                        LIMIT %s
                    """, (limit,))
                results = cursor.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Erro ao buscar cenários do dataset: {e}")
            return []
        finally:
            self._return_connection(conn)
    
    def fetch_player_actions(self, player_id: str, last_n: int = 20) -> List[Dict]:
        """
        Busca as ações recentes de um jogador
        
        Args:
            player_id: ID do jogador
            last_n: Número de ações mais recentes (padrão: 20)
            
        Returns:
            List[Dict]: Lista de ações do jogador
        """
        conn = self._get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT action, outcome, timestamp, session_id
                    FROM player_actions
                    WHERE player_id = %s
                    ORDER BY timestamp DESC
                    LIMIT %s
                """, (player_id, last_n))
                results = cursor.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Erro ao buscar ações do jogador: {e}")
            return []
        finally:
            self._return_connection(conn)
    
    def fetch_combat_history(self, combat_id: str) -> List[Dict]:
        """
        Busca o histórico de um combate específico
        
        Args:
            combat_id: ID do combate
            
        Returns:
            List[Dict]: Lista de estados do combate
        """
        conn = self._get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT monster_status, player_status, timestamp, session_id
                    FROM combat_states
                    WHERE combat_id = %s
                    ORDER BY timestamp ASC
                """, (combat_id,))
                results = cursor.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Erro ao buscar histórico de combate: {e}")
            return []
        finally:
            self._return_connection(conn)
    
    def fetch_character_status(self, player_id: str, last_n: int = 5) -> List[Dict]:
        """
        Busca o histórico de status de um personagem
        
        Args:
            player_id: ID do jogador
            last_n: Número de registros mais recentes (padrão: 5)
            
        Returns:
            List[Dict]: Lista de status do personagem
        """
        conn = self._get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT character_data, timestamp, session_id
                    FROM character_status
                    WHERE player_id = %s
                    ORDER BY timestamp DESC
                    LIMIT %s
                """, (player_id, last_n))
                results = cursor.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Erro ao buscar status do personagem: {e}")
            return []
        finally:
            self._return_connection(conn)
    
    def fetch_inventory_history(self, player_id: str, last_n: int = 20) -> List[Dict]:
        """
        Busca o histórico de mudanças no inventário
        
        Args:
            player_id: ID do jogador
            last_n: Número de mudanças mais recentes (padrão: 20)
            
        Returns:
            List[Dict]: Lista de mudanças no inventário
        """
        conn = self._get_connection()
        try:
            with conn.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute("""
                    SELECT item_name, change_type, quantity, timestamp, session_id
                    FROM inventory_changes
                    WHERE player_id = %s
                    ORDER BY timestamp DESC
                    LIMIT %s
                """, (player_id, last_n))
                results = cursor.fetchall()
                return [dict(row) for row in results]
        except Exception as e:
            logger.error(f"Erro ao buscar histórico de inventário: {e}")
            return []
        finally:
            self._return_connection(conn)
    
    def insert_dataset_data(self, dataset_data: List[Dict]) -> bool:
        """
        Insere dados do dataset de narrativas no banco
        
        Args:
            dataset_data: Lista de dados do dataset
            
        Returns:
            bool: True se inseriu com sucesso, False caso contrário
        """
        conn = self._get_connection()
        try:
            with conn.cursor() as cursor:
                for item in dataset_data:
                    cursor.execute("""
                        INSERT INTO narrative_dataset (category, scenario, context, metadata)
                        VALUES (%s, %s, %s, %s)
                    """, (
                        item.get('category'),
                        item.get('scenario'),
                        json.dumps(item.get('context', {})),
                        json.dumps(item.get('metadata', {}))
                    ))
                conn.commit()
                logger.info(f"Dataset inserido: {len(dataset_data)} itens")
                return True
        except Exception as e:
            logger.error(f"Erro ao inserir dataset: {e}")
            conn.rollback()
            return False
        finally:
            self._return_connection(conn)
    
    def close(self):
        """Fecha o pool de conexões"""
        if self.pool:
            self.pool.closeall()
            logger.info("Pool de conexões fechado")

# Instância global do handler
_memory_handler = None

def get_memory_handler() -> MemoryHandler:
    """Retorna a instância global do handler de memória"""
    global _memory_handler
    if _memory_handler is None:
        _memory_handler = MemoryHandler()
    return _memory_handler

# Funções de conveniência para uso direto
def save_chat(player_id: str, message: str, response: str, session_id: Optional[str] = None) -> bool:
    """Salva uma entrada de chat"""
    return get_memory_handler().save_chat(player_id, message, response, session_id)

def save_action(player_id: str, action: str, outcome: Optional[str] = None, session_id: Optional[str] = None) -> bool:
    """Salva uma ação do jogador"""
    return get_memory_handler().save_action(player_id, action, outcome, session_id)

def save_combat_state(combat_id: str, monster_status: Dict, player_status: Dict, session_id: Optional[str] = None) -> bool:
    """Salva o estado de um combate"""
    return get_memory_handler().save_combat_state(combat_id, monster_status, player_status, session_id)

def save_narrative(player_id: str, content: str, narrative_type: Optional[str] = None, context: Optional[Dict] = None, session_id: Optional[str] = None) -> bool:
    """Salva uma narrativa"""
    return get_memory_handler().save_narrative(player_id, content, narrative_type, context, session_id)

def save_inventory_change(player_id: str, item_name: str, change_type: str, quantity: int = 1, session_id: Optional[str] = None) -> bool:
    """Salva uma mudança no inventário"""
    return get_memory_handler().save_inventory_change(player_id, item_name, change_type, quantity, session_id)

def save_character_status(player_id: str, character_data: Dict, session_id: Optional[str] = None) -> bool:
    """Salva o status de um personagem"""
    return get_memory_handler().save_character_status(player_id, character_data, session_id)

def fetch_chat_history(player_id: str, last_n: int = 20) -> List[Dict]:
    """Busca histórico de chat"""
    return get_memory_handler().fetch_chat_history(player_id, last_n)

def fetch_dataset_scenario(category: Optional[str] = None, limit: int = 5) -> List[Dict]:
    """Busca cenários do dataset"""
    return get_memory_handler().fetch_dataset_scenario(category, limit)

def fetch_player_actions(player_id: str, last_n: int = 20) -> List[Dict]:
    """Busca ações do jogador"""
    return get_memory_handler().fetch_player_actions(player_id, last_n)

def fetch_combat_history(combat_id: str) -> List[Dict]:
    """Busca histórico de combate"""
    return get_memory_handler().fetch_combat_history(combat_id)

def fetch_character_status(player_id: str, last_n: int = 5) -> List[Dict]:
    """Busca status do personagem"""
    return get_memory_handler().fetch_character_status(player_id, last_n)

def fetch_inventory_history(player_id: str, last_n: int = 20) -> List[Dict]:
    """Busca histórico de inventário"""
    return get_memory_handler().fetch_inventory_history(player_id, last_n)
