#!/usr/bin/env python3
"""
Demonstração do módulo de personagens
Mostra como criar, gerenciar e interagir com personagens
"""

import sys
from pathlib import Path
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich import print as rprint

# Adiciona o diretório src ao path
sys.path.insert(0, str(Path(__file__).parent))

from character import CharacterManager, CharacterStats

console = Console()

def print_header():
    """Exibe o cabeçalho da demonstração"""
    header = """
    🎭 DEMONSTRAÇÃO DO MÓDULO DE PERSONAGENS
    ========================================
    """
    console.print(Panel(header, style="bold blue"))

def demo_character_creation():
    """Demonstra criação de personagens"""
    console.print("\n[bold yellow]🎯 Criando Personagens de Exemplo[/bold yellow]")
    
    # Inicializa o gerenciador
    manager = CharacterManager()
    
    # Cria dados de exemplo
    manager.initialize_sample_data()
    
    # Mostra personagens criados
    characters = manager.get_all_characters()
    if characters:
        table = Table(title="👤 Personagens Criados")
        table.add_column("Nome", style="cyan")
        table.add_column("Classe", style="green")
        table.add_column("Nível", style="yellow")
        table.add_column("HP", style="red")
        table.add_column("Atributos", style="magenta")
        
        for char in characters:
            stats = char.stats
            attributes = f"F:{stats.strength} D:{stats.dexterity} C:{stats.constitution}"
            table.add_row(
                char.info.name,
                char.info.character_class,
                str(char.combat.level),
                f"{char.combat.current_hp}/{char.combat.max_hp}",
                attributes
            )
        
        console.print(table)
    else:
        console.print("[red]Nenhum personagem encontrado[/red]")
    
    return manager

def demo_npc_creation():
    """Demonstra criação de NPCs"""
    console.print("\n[bold yellow]🤖 NPCs Disponíveis[/bold yellow]")
    
    manager = CharacterManager()
    
    # Mostra NPCs criados
    npcs = manager.get_all_npcs()
    if npcs:
        table = Table(title="👥 NPCs do Mundo")
        table.add_column("Nome", style="cyan")
        table.add_column("Tipo", style="green")
        table.add_column("Localização", style="yellow")
        table.add_column("Classe", style="blue")
        table.add_column("Personalidade", style="magenta")
        
        for npc in npcs:
            # Trunca a personalidade se for muito longa
            personality = npc.personality[:50] + "..." if len(npc.personality) > 50 else npc.personality
            table.add_row(
                npc.info.name,
                npc.npc_type,
                npc.location,
                npc.info.character_class,
                personality
            )
        
        console.print(table)
    else:
        console.print("[red]Nenhum NPC encontrado[/red]")

def demo_character_interactions():
    """Demonstra interações com personagens"""
    console.print("\n[bold yellow]⚔️ Demonstração de Interações[/bold yellow]")
    
    manager = CharacterManager()
    
    # Pega o primeiro personagem disponível
    characters = manager.get_all_characters()
    if not characters:
        console.print("[red]Nenhum personagem disponível para teste[/red]")
        return
    
    char = characters[0]
    console.print(f"[cyan]Testando com: {char.info.name} ({char.info.character_class})[/cyan]")
    
    # Mostra status inicial
    console.print(f"[green]Status inicial: HP {char.combat.current_hp}/{char.combat.max_hp}[/green]")
    
    # Aplica dano
    damage_result = char.take_damage(3)
    console.print(f"[red]Dano aplicado: {damage_result['damage_taken']} HP[/red]")
    console.print(f"[yellow]HP atual: {damage_result['current_hp']}/{damage_result['max_hp']}[/yellow]")
    
    # Cura
    heal_result = char.heal(2)
    console.print(f"[green]Cura aplicada: {heal_result['heal_amount']} HP[/green]")
    console.print(f"[yellow]HP atual: {heal_result['current_hp']}/{heal_result['max_hp']}[/yellow]")
    
    # Adiciona experiência
    exp_result = char.add_experience(100)
    console.print(f"[blue]Experiência adicionada: 100 XP[/blue]")
    console.print(f"[yellow]XP total: {exp_result['experience']}[/yellow]")
    
    # Salva as mudanças
    manager.update_character(char)

def demo_npc_locations():
    """Demonstra busca de NPCs por localização"""
    console.print("\n[bold yellow]🗺️ NPCs por Localização[/bold yellow]")
    
    manager = CharacterManager()
    
    # Busca NPCs na Taverna
    tavern_npcs = manager.get_npcs_by_location("Taverna do Dragão Dourado")
    if tavern_npcs:
        console.print(f"[green]NPCs na Taverna do Dragão Dourado:[/green]")
        for npc in tavern_npcs:
            console.print(f"  • {npc.info.name} ({npc.npc_type})")
    else:
        console.print("[red]Nenhum NPC encontrado na Taverna[/red]")
    
    # Busca NPCs por tipo
    ally_npcs = manager.get_npcs_by_type("ally")
    if ally_npcs:
        console.print(f"\n[green]NPCs Aliados:[/green]")
        for npc in ally_npcs:
            console.print(f"  • {npc.info.name} em {npc.location}")

def demo_character_stats():
    """Demonstra sistema de atributos"""
    console.print("\n[bold yellow]📊 Sistema de Atributos[/bold yellow]")
    
    # Cria um personagem com atributos personalizados
    stats = CharacterStats(
        strength=16,      # +3
        dexterity=14,     # +2
        constitution=12,  # +1
        intelligence=18,  # +4
        wisdom=10,        # +0
        charisma=8        # -1
    )
    
    manager = CharacterManager()
    char = manager.create_character(
        name="Teste",
        character_class="fighter",
        stats=stats
    )
    
    # Mostra atributos e modificadores
    table = Table(title="📈 Atributos e Modificadores")
    table.add_column("Atributo", style="cyan")
    table.add_column("Valor", style="green")
    table.add_column("Modificador", style="yellow")
    
    attributes = ["strength", "dexterity", "constitution", "intelligence", "wisdom", "charisma"]
    for attr in attributes:
        value = getattr(char.stats, attr)
        modifier = char.get_modifier(attr)
        modifier_str = f"+{modifier}" if modifier >= 0 else str(modifier)
        
        table.add_row(
            attr.capitalize(),
            str(value),
            modifier_str
        )
    
    console.print(table)
    
    # Mostra HP calculado
    console.print(f"[blue]HP calculado: {char.combat.max_hp} (base da classe + modificador de constituição)[/blue]")
    
    # Remove o personagem de teste
    manager.delete_character(char.id)

def main():
    """Função principal da demonstração"""
    print_header()
    
    try:
        # Demonstrações
        manager = demo_character_creation()
        demo_npc_creation()
        demo_character_interactions()
        demo_npc_locations()
        demo_character_stats()
        
        console.print("\n[bold green]✅ Demonstração concluída com sucesso![/bold green]")
        console.print("[green]O módulo de personagens está funcionando perfeitamente.[/green]")
        
    except Exception as e:
        console.print(f"\n[bold red]❌ Erro na demonstração: {e}[/bold red]")
        import traceback
        console.print(traceback.format_exc())

if __name__ == "__main__":
    main()

