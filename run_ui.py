#!/usr/bin/env python3
"""
Script principal para executar a interface gráfica do RPGIA
"""
import sys
from pathlib import Path

# Adicionar o diretório src ao path
src_path = Path(__file__).parent / "src"
sys.path.insert(0, str(src_path))

# Importar e executar a aplicação
from ui.main_app import run_rpgia_ui

if __name__ == "__main__":
    print("🚀 Iniciando RPGIA - Interface Gráfica")
    print("📁 Diretório de dados: data/")
    print("🎮 Use F1, F2, F3 para navegar entre telas")
    print("❌ Use Ctrl+Q para sair")
    print("-" * 50)
    
    try:
        run_rpgia_ui("data")
    except KeyboardInterrupt:
        print("\n👋 RPGIA finalizado pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro ao executar RPGIA: {e}")
        import traceback
        traceback.print_exc()
