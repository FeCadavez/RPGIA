#!/usr/bin/env python3
"""
RPGIA - Sistema de RPG Solo com IA (Versão Simplificada)
Arquivo principal do sistema sem dependência de banco de dados

Esta versão funciona apenas com arquivos JSON e não requer PostgreSQL
"""

import os
import sys
import json
from pathlib import Path
from loguru import logger
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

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
    ║                    (Versão Simplificada)                    ║
    ║                                                              ║
    ╚══════════════════════════════════════════════════════════════╝
    """
    console.print(Panel(banner, style="bold blue"))

def create_data_directory():
    """Cria o diretório de dados se não existir"""
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    
    # Cria arquivos JSON iniciais se não existirem
    initial_data = {
        "characters.json": [],
        "npcs.json": [
            {
                "id": "npc_001",
                "name": "Gareth, o Taverneiro",
                "type": "ally",
                "location": "Taverna do Dragão Dourado",
                "personality": "Gareth é um homem robusto de meia-idade com uma barba bem cuidada. Ele é amigável e sempre tem uma história para contar.",
                "background": "Gareth herdou a taverna de seu pai e tem servido aventureiros por mais de 20 anos."
            }
        ],
        "locations.json": [
            {
                "id": "loc_001",
                "name": "Taverna do Dragão Dourado",
                "type": "tavern",
                "description": "Uma taverna aconchegante no centro da cidade. O cheiro de cerveja e comida caseira enche o ar.",
                "x_coordinate": 0,
                "y_coordinate": 0
            }
        ],
        "items.json": [
            {
                "id": "item_001",
                "name": "Espada Curta",
                "type": "weapon",
                "rarity": "common",
                "description": "Uma espada curta bem equilibrada, perfeita para combate corpo a corpo.",
                "weight": 2.0,
                "value": 10
            },
            {
                "id": "item_002",
                "name": "Armadura de Couro",
                "type": "armor",
                "rarity": "common",
                "description": "Armadura leve feita de couro tratado, oferece proteção básica sem comprometer a mobilidade.",
                "weight": 5.0,
                "value": 15
            },
            {
                "id": "item_003",
                "name": "Poção de Cura Menor",
                "type": "consumable",
                "rarity": "common",
                "description": "Uma poção vermelha que restaura uma pequena quantidade de pontos de vida.",
                "weight": 0.5,
                "value": 25
            }
        ],
        "game_history.json": []
    }
    
    for filename, data in initial_data.items():
        file_path = data_dir / filename
        if not file_path.exists():
            with open(file_path, 'w', encoding='utf-8') as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
            logger.info(f"Arquivo criado: {filename}")

def test_data_files():
    """Testa se os arquivos de dados estão funcionando"""
    console.print("\n[bold yellow]📁 Testando arquivos de dados...[/bold yellow]")
    
    try:
        data_dir = Path("data")
        if not data_dir.exists():
            create_data_directory()
            console.print("[bold green]✅ Diretório de dados criado com sucesso![/bold green]")
        else:
            console.print("[bold green]✅ Diretório de dados encontrado![/bold green]")
        
        # Verifica cada arquivo
        files_to_check = ["characters.json", "npcs.json", "locations.json", "items.json", "game_history.json"]
        
        table = Table(title="📋 Arquivos de Dados")
        table.add_column("Arquivo", style="cyan", no_wrap=True)
        table.add_column("Status", style="green")
        table.add_column("Registros", style="yellow")
        
        for filename in files_to_check:
            file_path = data_dir / filename
            if file_path.exists():
                try:
                    with open(file_path, 'r', encoding='utf-8') as f:
                        data = json.load(f)
                    count = len(data) if isinstance(data, list) else 1
                    table.add_row(filename, "✅", str(count))
                except Exception as e:
                    table.add_row(filename, "❌", f"Erro: {e}")
            else:
                table.add_row(filename, "❌", "Não encontrado")
        
        console.print(table)
        return True
        
    except Exception as e:
        console.print(f"[bold red]❌ Erro ao testar arquivos de dados: {e}[/bold red]")
        return False

def test_ollama_connection():
    """Testa a conexão com o Ollama (LLM)"""
    console.print("\n[bold yellow]🤖 Testando conexão com Ollama...[/bold yellow]")
    
    try:
        import requests
        
        ollama_url = "http://localhost:11434"
        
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
    
    # Modo de operação
    info_table.add_row("Modo", "✅", "Simplificado (JSON)")
    
    console.print(info_table)

def main():
    """Função principal do sistema"""
    # Limpa a tela (Windows)
    os.system('cls' if os.name == 'nt' else 'clear')
    
    # Exibe banner
    print_banner()
    
    # Informações do sistema
    show_system_info()
    
    # Testa arquivos de dados
    data_ok = test_data_files()
    
    # Testa conexão com Ollama
    ollama_ok = test_ollama_connection()
    
    # Resumo final
    console.print("\n[bold yellow]📋 Resumo dos Testes[/bold yellow]")
    
    summary_table = Table()
    summary_table.add_column("Componente", style="cyan")
    summary_table.add_column("Status", style="green")
    
    summary_table.add_row("Arquivos de Dados", "✅" if data_ok else "❌")
    summary_table.add_row("Ollama LLM", "✅" if ollama_ok else "❌")
    
    console.print(summary_table)
    
    if data_ok and ollama_ok:
        console.print("\n[bold green]🎉 Sistema RPGIA Simplificado pronto para uso![/bold green]")
        console.print("[green]Próximos passos:[/green]")
        console.print("  1. Criar um personagem")
        console.print("  2. Iniciar uma sessão de jogo")
        console.print("  3. Explorar o mundo e interagir com NPCs")
        console.print("\n[dim]Nota: Esta versão usa arquivos JSON em vez de banco de dados[/dim]")
    else:
        console.print("\n[bold red]⚠️  Alguns componentes não estão funcionando[/bold red]")
        console.print("[yellow]Verifique as configurações e tente novamente[/yellow]")
    
    console.print("\n[dim]Pressione Enter para sair...[/dim]")
    input()

if __name__ == "__main__":
    main()
