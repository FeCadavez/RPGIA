#!/usr/bin/env python3
"""
RPGIA - Sistema de RPG Solo com IA
Arquivo principal do sistema

Este arquivo serve como ponto de entrada para o sistema RPGIA,
demonstrando a integração entre os diferentes módulos.
"""

import os
import sys
from pathlib import Path
from loguru import logger
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

# Adiciona o diretório src ao path para importações
sys.path.insert(0, str(Path(__file__).parent))

from database.connection import DatabaseConnection
from ollama_integration import OllamaRPGGenerator, RPGIAContentManager, quick_generate

# Configuração do logger
logger.remove()
logger.add(
    sys.stderr,
    format="<green>{time:YYYY-MM-DD HH:mm:ss}</green> | <level>{level: <8}</level> | <cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - <level>{message}</level>",
    level="INFO"
)

# Console para output rico
console = Console()

def print_banner():
    """Exibe o banner do sistema RPGIA"""
    banner = """
    ╔══════════════════════════════════════════════════════════════╗
    ║                                                              ║
    ║    ██████╗ ██████╗  ██████╗ ██╗ █████╗                    ║
    ║    ██╔══██╗██╔══██╗██╔════╝ ██║██╔══██╗                   ║
    ║    ██████╔╝██████╔╝██║  ███╗██║███████║                   ║
    ║    ██╔══██╗██╔═══╝ ██║   ██║██║██╔══██║                   ║
    ║    ██║  ██║██║     ╚██████╔╝██║██║  ██║                   ║
    ║    ╚═╝  ╚═╝╚═╝      ╚═════╝ ╚═╝╚═╝  ╚═╝                   ║
    ║                                                              ║
    ║              Sistema de RPG Solo com IA                     ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    console.print(Panel(banner, style="bold blue"))

def test_database_connection():
    """Testa a conexão com o banco de dados"""
    console.print("\n[bold yellow]🔍 Testando conexão com banco de dados...[/bold yellow]")
    
    try:
        with DatabaseConnection() as db:
            # Teste básico de conexão
            if db.test_connection():
                console.print("[bold green]✅ Conexão com banco estabelecida com sucesso![/bold green]")
                
                # Verifica as tabelas existentes
                tables_query = """
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                ORDER BY table_name
                """
                tables = db.execute_query(tables_query)
                
                if tables:
                    table = Table(title="📋 Tabelas do Banco de Dados")
                    table.add_column("Tabela", style="cyan", no_wrap=True)
                    table.add_column("Descrição", style="green")
                    
                    table_descriptions = {
                        'characters': 'Personagens do jogador',
                        'npcs': 'Personagens não-jogador',
                        'locations': 'Locações e cenários',
                        'game_history': 'Histórico de jogo',
                        'game_sessions': 'Sessões de jogo',
                        'items': 'Itens e equipamentos',
                        'character_inventory': 'Inventário dos personagens',
                        'quests': 'Missões e quests',
                        'quest_progress': 'Progresso das missões'
                    }
                    
                    for table_row in tables:
                        table_name = table_row['table_name']
                        description = table_descriptions.get(table_name, 'Tabela do sistema')
                        table.add_row(table_name, description)
                    
                    console.print(table)
                else:
                    console.print("[bold red]❌ Nenhuma tabela encontrada no banco![/bold red]")
                    return False
                
                # Verifica dados iniciais
                console.print("\n[bold yellow]📊 Verificando dados iniciais...[/bold yellow]")
                
                # Conta registros em cada tabela
                count_queries = [
                    ("Personagens", "SELECT COUNT(*) as count FROM characters"),
                    ("NPCs", "SELECT COUNT(*) as count FROM npcs"),
                    ("Locações", "SELECT COUNT(*) as count FROM locations"),
                    ("Itens", "SELECT COUNT(*) as count FROM items")
                ]
                
                for name, query in count_queries:
                    result = db.execute_query(query)
                    if result:
                        count = result[0]['count']
                        console.print(f"  📈 {name}: {count} registros")
                
                return True
            else:
                console.print("[bold red]❌ Falha na conexão com banco de dados![/bold red]")
                return False
                
    except Exception as e:
        console.print(f"[bold red]❌ Erro ao testar banco: {e}[/bold red]")
        return False

def test_ollama_connection():
    """Testa a conexão com o Ollama (LLM)"""
    console.print("\n[bold yellow]🤖 Testando conexão com Ollama...[/bold yellow]")
    
    try:
        import requests
        import os
        from dotenv import load_dotenv
        
        load_dotenv('config.env')
        
        ollama_host = os.getenv('OLLAMA_HOST', 'http://localhost')
        ollama_port = os.getenv('OLLAMA_PORT', '11434')
        ollama_url = f"{ollama_host}:{ollama_port}"
        
        # Testa se o Ollama está rodando
        response = requests.get(f"{ollama_url}/api/tags", timeout=5)
        
        if response.status_code == 200:
            models = response.json().get('models', [])
            console.print(f"[bold green]✅ Ollama conectado em {ollama_url}[/bold green]")
            
            if models:
                table = Table(title="🤖 Modelos Disponíveis no Ollama")
                table.add_column("Nome", style="cyan")
                table.add_column("Tamanho", style="green")
                table.add_column("Última Modificação", style="yellow")
                
                for model in models:
                    name = model.get('name', 'N/A')
                    size = f"{model.get('size', 0) / (1024**3):.1f} GB"
                    modified = model.get('modified_at', 'N/A')
                    table.add_row(name, size, modified)
                
                console.print(table)
            else:
                console.print("[yellow]⚠️  Nenhum modelo encontrado no Ollama[/yellow]")
            
            return True
        else:
            console.print(f"[bold red]❌ Ollama não respondeu (Status: {response.status_code})[/bold red]")
            return False
            
    except requests.exceptions.ConnectionError:
        console.print("[bold red]❌ Não foi possível conectar ao Ollama[/bold red]")
        console.print("[yellow]💡 Certifique-se de que o Ollama está rodando: ollama serve[/yellow]")
        return False
    except Exception as e:
        console.print(f"[bold red]❌ Erro ao testar Ollama: {e}[/bold red]")
        return False

def test_rpg_content_generation():
    """Testa a geração de conteúdo RPG usando Ollama"""
    console.print("\n[bold yellow]🎲 Testando geração de conteúdo RPG...[/bold yellow]")
    
    try:
        # Inicializa o gerador de conteúdo
        content_manager = RPGIAContentManager()
        
        if not content_manager.initialize():
            console.print("[bold red]❌ Falha ao inicializar o gerador de conteúdo[/bold red]")
            return False
        
        console.print("[bold green]✅ Gerador de conteúdo inicializado com sucesso![/bold green]")
        
        # Testa diferentes tipos de conteúdo
        test_cases = [
            ("Criando NPC", content_manager.create_npc, {"role": "merchant", "personality": "friendly"}),
            ("Criando Adventure Hook", content_manager.create_adventure_hook, {"setting": "fantasy village"}),
            ("Criando Encontro", content_manager.create_encounter, {"difficulty": "medium", "environment": "forest"}),
            ("Criando Tesouro", content_manager.create_treasure, {"rarity": "uncommon"}),
        ]
        
        for test_name, test_func, args in test_cases:
            console.print(f"\n[cyan]📝 {test_name}...[/cyan]")
            try:
                result = test_func(**args)
                if result:
                    # Mostra apenas os primeiros 200 caracteres para não poluir a tela
                    preview = result[:200] + "..." if len(result) > 200 else result
                    console.print(f"[green]✅ Gerado:[/green] {preview}")
                else:
                    console.print(f"[red]❌ Falha na geração[/red]")
            except Exception as e:
                console.print(f"[red]❌ Erro: {e}[/red]")
        
        return True
        
    except Exception as e:
        console.print(f"[bold red]❌ Erro ao testar geração de conteúdo: {e}[/bold red]")
        return False

def show_system_info():
    """Exibe informações do sistema"""
    console.print("\n[bold yellow]ℹ️  Informações do Sistema[/bold yellow]")
    
    info_table = Table()
    info_table.add_column("Componente", style="cyan")
    info_table.add_column("Status", style="green")
    info_table.add_column("Detalhes", style="yellow")
    
    # Python
    info_table.add_row("Python", "✅", f"v{sys.version.split()[0]}")
    
    # Sistema Operacional
    import platform
    os_info = f"{platform.system()} {platform.release()}"
    info_table.add_row("Sistema", "✅", os_info)
    
    # Diretório de trabalho
    work_dir = Path.cwd()
    info_table.add_row("Diretório", "✅", str(work_dir))
    
    # Arquivo de configuração
    config_file = Path("config.env")
    if config_file.exists():
        info_table.add_row("Configuração", "✅", "config.env encontrado")
    else:
        info_table.add_row("Configuração", "❌", "config.env não encontrado")
    
    console.print(info_table)

def main():
    """Função principal do sistema"""
    # Limpa a tela (Windows)
    os.system('cls' if os.name == 'nt' else 'clear')
    
    # Exibe banner
    print_banner()
    
    # Informações do sistema
    show_system_info()
    
    # Testa conexões
    db_ok = test_database_connection()
    ollama_ok = test_ollama_connection()
    
    # Testa geração de conteúdo RPG se o Ollama estiver funcionando
    rpg_gen_ok = False
    if ollama_ok:
        rpg_gen_ok = test_rpg_content_generation()
    
    # Resumo final
    console.print("\n[bold yellow]📋 Resumo dos Testes[/bold yellow]")
    
    summary_table = Table()
    summary_table.add_column("Componente", style="cyan")
    summary_table.add_column("Status", style="green")
    
    summary_table.add_row("Banco PostgreSQL", "✅" if db_ok else "❌")
    summary_table.add_row("Ollama LLM", "✅" if ollama_ok else "❌")
    summary_table.add_row("Geração RPG", "✅" if rpg_gen_ok else "❌")
    
    console.print(summary_table)
    
    if db_ok and ollama_ok and rpg_gen_ok:
        console.print("\n[bold green]🎉 Sistema RPGIA totalmente funcional![/bold green]")
        console.print("[green]Funcionalidades disponíveis:[/green]")
        console.print("  🎲 Geração automática de conteúdo RPG")
        console.print("  👤 Criação de NPCs dinâmicos")
        console.print("  🗺️  Descrições de locais e cenários")
        console.print("  ⚔️  Regras de combate personalizadas")
        console.print("  🏆 Quest hooks e missões")
        console.print("  🗡️  Itens mágicos e tesouros")
        console.print("\n[green]Próximos passos:[/green]")
        console.print("  1. Criar um personagem")
        console.print("  2. Iniciar uma sessão de jogo")
        console.print("  3. Explorar o mundo e interagir com NPCs")
    elif db_ok and ollama_ok:
        console.print("\n[bold yellow]⚠️  Sistema parcialmente funcional[/bold yellow]")
        console.print("[yellow]Ollama está conectado mas a geração de conteúdo falhou[/yellow]")
    else:
        console.print("\n[bold red]⚠️  Alguns componentes não estão funcionando[/bold red]")
        console.print("[yellow]Verifique as configurações e tente novamente[/yellow]")
    
    console.print("\n[dim]Pressione Enter para sair...[/dim]")
    input()

if __name__ == "__main__":
    main()
