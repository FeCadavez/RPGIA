"""
Módulo de conexão com banco de dados PostgreSQL
Responsável por estabelecer e gerenciar conexões com o banco
"""

import os
import psycopg2
from psycopg2.extras import RealDictCursor
from dotenv import load_dotenv
from loguru import logger
from typing import Optional, Dict, Any

# Carrega variáveis de ambiente
load_dotenv('config.env')

class DatabaseConnection:
    """
    Classe para gerenciar conexões com o banco PostgreSQL
    """
    
    def __init__(self):
        """Inicializa a conexão com o banco de dados"""
        self.connection = None
        self.connect()
    
    def connect(self) -> bool:
        """
        Estabelece conexão com o banco PostgreSQL
        
        Returns:
            bool: True se conectou com sucesso, False caso contrário
        """
        try:
            # Obtém configurações do ambiente
            db_config = {
                'host': os.getenv('DB_HOST', 'localhost'),
                'port': os.getenv('DB_PORT', '5432'),
                'database': os.getenv('DB_NAME', 'rpgia_db'),
                'user': os.getenv('DB_USER', 'postgres'),
                'password': os.getenv('DB_PASSWORD', ''),
            }
            
            # Estabelece conexão
            self.connection = psycopg2.connect(**db_config)
            self.connection.autocommit = True
            
            logger.info(f"Conectado ao banco PostgreSQL: {db_config['database']} em {db_config['host']}:{db_config['port']}")
            return True
            
        except psycopg2.Error as e:
            logger.error(f"Erro ao conectar ao banco: {e}")
            return False
    
    def execute_query(self, query: str, params: Optional[tuple] = None) -> Optional[list]:
        """
        Executa uma query SQL
        
        Args:
            query (str): Query SQL a ser executada
            params (tuple, optional): Parâmetros para a query
            
        Returns:
            list: Lista de resultados ou None se houver erro
        """
        try:
            if not self.connection or self.connection.closed:
                self.connect()
            
            with self.connection.cursor(cursor_factory=RealDictCursor) as cursor:
                cursor.execute(query, params)
                
                # Se for SELECT, retorna os resultados
                if query.strip().upper().startswith('SELECT'):
                    return cursor.fetchall()
                else:
                    return None
                    
        except psycopg2.Error as e:
            logger.error(f"Erro ao executar query: {e}")
            logger.error(f"Query: {query}")
            if params:
                logger.error(f"Parâmetros: {params}")
            return None
    
    def execute_many(self, query: str, params_list: list) -> bool:
        """
        Executa múltiplas queries com diferentes parâmetros
        
        Args:
            query (str): Query SQL base
            params_list (list): Lista de tuplas de parâmetros
            
        Returns:
            bool: True se executou com sucesso, False caso contrário
        """
        try:
            if not self.connection or self.connection.closed:
                self.connect()
            
            with self.connection.cursor() as cursor:
                cursor.executemany(query, params_list)
                return True
                
        except psycopg2.Error as e:
            logger.error(f"Erro ao executar múltiplas queries: {e}")
            return False
    
    def test_connection(self) -> bool:
        """
        Testa se a conexão está funcionando
        
        Returns:
            bool: True se a conexão está OK, False caso contrário
        """
        try:
            result = self.execute_query("SELECT 1 as test")
            if result and len(result) > 0:
                logger.info("Teste de conexão com banco: OK")
                return True
            else:
                logger.error("Teste de conexão com banco: FALHOU")
                return False
                
        except Exception as e:
            logger.error(f"Erro no teste de conexão: {e}")
            return False
    
    def get_table_info(self, table_name: str) -> Optional[list]:
        """
        Obtém informações sobre uma tabela
        
        Args:
            table_name (str): Nome da tabela
            
        Returns:
            list: Informações da tabela ou None se houver erro
        """
        query = """
        SELECT column_name, data_type, is_nullable, column_default
        FROM information_schema.columns
        WHERE table_name = %s
        ORDER BY ordinal_position
        """
        return self.execute_query(query, (table_name,))
    
    def close(self):
        """Fecha a conexão com o banco"""
        if self.connection and not self.connection.closed:
            self.connection.close()
            logger.info("Conexão com banco fechada")
    
    def __enter__(self):
        """Context manager entry"""
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        """Context manager exit"""
        self.close()

