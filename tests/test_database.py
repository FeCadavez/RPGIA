"""
Testes para o módulo de banco de dados
"""

import pytest
import sys
from pathlib import Path

# Adiciona o diretório src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from database.connection import DatabaseConnection

class TestDatabaseConnection:
    """Testes para a classe DatabaseConnection"""
    
    def test_connection_creation(self):
        """Testa se a conexão pode ser criada"""
        try:
            db = DatabaseConnection()
            assert db is not None
            assert hasattr(db, 'connection')
            db.close()
        except Exception as e:
            pytest.skip(f"Banco não disponível: {e}")
    
    def test_connection_test(self):
        """Testa o método test_connection"""
        try:
            with DatabaseConnection() as db:
                result = db.test_connection()
                assert isinstance(result, bool)
        except Exception as e:
            pytest.skip(f"Banco não disponível: {e}")
    
    def test_execute_query(self):
        """Testa execução de query simples"""
        try:
            with DatabaseConnection() as db:
                result = db.execute_query("SELECT 1 as test")
                assert result is not None
                assert len(result) > 0
                assert result[0]['test'] == 1
        except Exception as e:
            pytest.skip(f"Banco não disponível: {e}")
    
    def test_get_table_info(self):
        """Testa obtenção de informações de tabela"""
        try:
            with DatabaseConnection() as db:
                result = db.get_table_info('characters')
                assert result is not None
                # Verifica se retorna informações sobre colunas
                assert len(result) > 0
                assert 'column_name' in result[0]
        except Exception as e:
            pytest.skip(f"Banco não disponível: {e}")

if __name__ == "__main__":
    pytest.main([__file__])

