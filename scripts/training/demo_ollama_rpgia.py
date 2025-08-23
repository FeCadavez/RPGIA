#!/usr/bin/env python3
"""
Demonstração da Integração Ollama + RPGIA

Este script demonstra como usar o Ollama integrado ao RPGIA para gerar conteúdo RPG.
"""

import sys
from pathlib import Path
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

# Adiciona o diretório src ao path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from ollama_integration import OllamaRPGGenerator, RPGIAContentManager, quick_generate

console = Console()

def print_demo_banner():
    """Exibe o banner da demonstração"""
    banner = """
    🎲 RPGIA + Ollama Demo 🎲
    
    Demonstração da integração entre RPGIA e Ollama
    para geração automática de conteúdo RPG
    """
    console.print(Panel(banner, style="bold blue"))

def demo_basic_generation():
    """Demonstra geração básica de conteúdo"""
    console.print("\n[bold yellow]🎯 Demonstração 1: Geração Básica[/bold yellow]")
    
    generator = OllamaRPGGenerator()
    
    if not generator.test_connection():
        console.print("[red]❌ Ollama não está disponível[/red]")
        return False
    
    # Teste simples
    prompt = "Create a short description of a magical forest"
    console.print(f"[cyan]Prompt:[/cyan] {prompt}")
    
    result = generator.generate_rpg_content(prompt, max_tokens=200)
    
    if result:
        console.print(f"[green]Resultado:[/green] {result}")
        return True
    else:
        console.print("[red]❌ Falha na geração[/red]")
        return False

def demo_specialized_functions():
    """Demonstra as funções especializadas"""
    console.print("\n[bold yellow]🎯 Demonstração 2: Funções Especializadas[/bold yellow]")
    
    generator = OllamaRPGGenerator()
    
    # Testa diferentes tipos de conteúdo
    demos = [
        ("NPC Stats", generator.generate_npc_stats, {"npc_type": "wizard", "level": 5}),
        ("Monster Stats", generator.generate_monster_stats, {"monster_type": "goblin"}),
        ("Quest Hook", generator.generate_quest_hook, {"setting": "desert oasis"}),
        ("Location", generator.generate_location_description, {"location_type": "castle"}),
    ]
    
    for name, func, args in demos:
        console.print(f"\n[cyan]📝 {name}:[/cyan]")
        try:
            result = func(**args)
            if result:
                # Mostra apenas os primeiros 150 caracteres
                preview = result[:150] + "..." if len(result) > 150 else result
                console.print(f"[green]✅ {preview}[/green]")
            else:
                console.print(f"[red]❌ Falha na geração de {name}[/red]")
        except Exception as e:
            console.print(f"[red]❌ Erro em {name}: {e}[/red]")

def demo_content_manager():
    """Demonstra o gerenciador de conteúdo"""
    console.print("\n[bold yellow]🎯 Demonstração 3: Gerenciador de Conteúdo[/bold yellow]")
    
    manager = RPGIAContentManager()
    
    if not manager.initialize():
        console.print("[red]❌ Falha ao inicializar o gerenciador[/red]")
        return
    
    # Cria um NPC completo
    console.print("\n[cyan]👤 Criando NPC Completo:[/cyan]")
    npc = manager.create_npc(role="blacksmith", personality="grumpy")
    if npc:
        console.print(f"[green]✅ NPC Criado:[/green] {npc[:200]}...")
    
    # Cria um encontro
    console.print("\n[cyan]⚔️ Criando Encontro:[/cyan]")
    encounter = manager.create_encounter(difficulty="hard", environment="cave")
    if encounter:
        console.print(f"[green]✅ Encontro Criado:[/green] {encounter[:200]}...")
    
    # Cria um tesouro
    console.print("\n[cyan]💎 Criando Tesouro:[/cyan]")
    treasure = manager.create_treasure(rarity="rare")
    if treasure:
        console.print(f"[green]✅ Tesouro Criado:[/green] {treasure[:200]}...")

def demo_interactive():
    """Demonstração interativa"""
    console.print("\n[bold yellow]🎯 Demonstração 4: Modo Interativo[/bold yellow]")
    console.print("[yellow]Digite 'sair' para encerrar[/yellow]")
    
    generator = OllamaRPGGenerator()
    
    while True:
        try:
            prompt = input("\n[cyan]Digite seu prompt RPG:[/cyan] ")
            
            if prompt.lower() in ['sair', 'exit', 'quit']:
                break
            
            if not prompt.strip():
                continue
            
            console.print("[yellow]Gerando...[/yellow]")
            result = generator.generate_rpg_content(prompt, max_tokens=400)
            
            if result:
                console.print(f"[green]🤖 Resposta:[/green] {result}")
            else:
                console.print("[red]❌ Falha na geração[/red]")
                
        except KeyboardInterrupt:
            console.print("\n[yellow]Interrompido pelo usuário[/yellow]")
            break
        except Exception as e:
            console.print(f"[red]❌ Erro: {e}[/red]")

def show_menu():
    """Mostra o menu de opções"""
    menu = """
    🎲 RPGIA + Ollama Demo Menu 🎲
    
    1. Geração Básica
    2. Funções Especializadas
    3. Gerenciador de Conteúdo
    4. Modo Interativo
    5. Sair
    
    Escolha uma opção (1-5):
    """
    return input(menu)

def main():
    """Função principal da demonstração"""
    print_demo_banner()
    
    # Verifica se o Ollama está disponível
    generator = OllamaRPGGenerator()
    if not generator.test_connection():
        console.print("[bold red]❌ Ollama não está disponível![/bold red]")
        console.print("[yellow]Certifique-se de que o Ollama está rodando: ollama serve[/yellow]")
        return
    
    console.print("[bold green]✅ Ollama conectado![/bold green]")
    
    while True:
        choice = show_menu()
        
        if choice == '1':
            demo_basic_generation()
        elif choice == '2':
            demo_specialized_functions()
        elif choice == '3':
            demo_content_manager()
        elif choice == '4':
            demo_interactive()
        elif choice == '5':
            console.print("[green]👋 Até logo![/green]")
            break
        else:
            console.print("[red]❌ Opção inválida[/red]")
        
        input("\n[dim]Pressione Enter para continuar...[/dim]")

if __name__ == "__main__":
    main()

