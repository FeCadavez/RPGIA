"""
Script de demonstração para testar a integração com o Aurora Builder
"""
import sys
from pathlib import Path
import logging

# Configurar logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)

# Adicionar o diretório src ao path
sys.path.insert(0, str(Path(__file__).parent))

from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.progress import Progress, SpinnerColumn, TextColumn
from rich import print as rprint

from aurora import AuroraParser, AuroraIntegrator
from character import CharacterManager

console = Console()


def print_header():
    """Imprime o cabeçalho da demonstração"""
    console.print(Panel.fit(
        "[bold blue]RPGIA - Integração com Aurora Builder[/bold blue]\n"
        "[cyan]Teste de Parser e Integração[/cyan]",
        border_style="blue"
    ))


def test_parser():
    """Testa o parser do Aurora Builder"""
    console.print("\n[bold green]🔍 Testando Parser do Aurora Builder[/bold green]")
    
    try:
        parser = AuroraParser("Aurora")
        
        # Verificar se o diretório existe
        if not parser.aurora_dir.exists():
            console.print(f"[yellow]⚠️  Diretório Aurora não encontrado: {parser.aurora_dir}[/yellow]")
            return False
        
        if not parser.characters_dir.exists():
            console.print(f"[yellow]⚠️  Diretório de personagens não encontrado: {parser.characters_dir}[/yellow]")
            return False
        
        # Listar arquivos disponíveis
        aurora_files = list(parser.characters_dir.glob("*.dnd5e"))
        console.print(f"[green]✅ Encontrados {len(aurora_files)} arquivos .dnd5e[/green]")
        
        if not aurora_files:
            console.print("[yellow]⚠️  Nenhum arquivo .dnd5e encontrado[/yellow]")
            return False
        
        # Testar parse de um arquivo
        with Progress(
            SpinnerColumn(),
            TextColumn("[progress.description]{task.description}"),
            console=console
        ) as progress:
            task = progress.add_task("Fazendo parse do primeiro arquivo...", total=None)
            
            test_file = aurora_files[0]
            character = parser.parse_character_file(str(test_file))
            
            progress.update(task, description="Parse concluído!")
        
        # Mostrar informações do personagem
        table = Table(title=f"Personagem: {character.name}")
        table.add_column("Propriedade", style="cyan")
        table.add_column("Valor", style="green")
        
        table.add_row("Nome", character.name)
        table.add_row("Raça", character.race.name)
        table.add_row("Classe", character.character_class.name)
        table.add_row("Nível", str(character.level))
        table.add_row("Experiência", str(character.experience))
        table.add_row("Força", str(character.ability_scores.strength))
        table.add_row("Destreza", str(character.ability_scores.dexterity))
        table.add_row("Constituição", str(character.ability_scores.constitution))
        table.add_row("Inteligência", str(character.ability_scores.intelligence))
        table.add_row("Sabedoria", str(character.ability_scores.wisdom))
        table.add_row("Carisma", str(character.ability_scores.charisma))
        table.add_row("Magias", str(len(character.spells)))
        table.add_row("Proficiências", str(len(character.proficiencies)))
        
        console.print(table)
        
        return True
        
    except Exception as e:
        console.print(f"[red]❌ Erro no teste do parser: {e}[/red]")
        return False


def test_integration():
    """Testa a integração com o sistema RPGIA"""
    console.print("\n[bold green]🔄 Testando Integração com RPGIA[/bold green]")
    
    try:
        integrator = AuroraIntegrator("Aurora", "data")
        
        # Verificar status da integração
        status = integrator.get_integration_status()
        
        table = Table(title="Status da Integração")
        table.add_column("Propriedade", style="cyan")
        table.add_column("Valor", style="green")
        
        table.add_row("Diretório Aurora existe", "✅" if status["aurora_dir_exists"] else "❌")
        table.add_row("Diretório de personagens existe", "✅" if status["characters_dir_exists"] else "❌")
        table.add_row("Total de arquivos Aurora", str(status["total_aurora_files"]))
        table.add_row("Arquivos processados", str(status["processed_files"]))
        table.add_row("Personagens mapeados", str(status["character_mappings"]))
        
        if status["last_sync"]:
            table.add_row("Última sincronização", status["last_sync"])
        else:
            table.add_row("Última sincronização", "Nunca")
        
        console.print(table)
        
        # Fazer sincronização
        if status["total_aurora_files"] > 0:
            console.print("\n[cyan]🔄 Iniciando sincronização...[/cyan]")
            
            with Progress(
                SpinnerColumn(),
                TextColumn("[progress.description]{task.description}"),
                console=console
            ) as progress:
                task = progress.add_task("Sincronizando personagens...", total=None)
                
                stats = integrator.sync_aurora_characters()
                
                progress.update(task, description="Sincronização concluída!")
            
            # Mostrar estatísticas da sincronização
            stats_table = Table(title="Estatísticas da Sincronização")
            stats_table.add_column("Métrica", style="cyan")
            stats_table.add_column("Valor", style="green")
            
            stats_table.add_row("Total de arquivos", str(stats["total_files"]))
            stats_table.add_row("Arquivos processados", str(stats["processed_files"]))
            stats_table.add_row("Novos personagens", str(stats["new_characters"]))
            stats_table.add_row("Personagens atualizados", str(stats["updated_characters"]))
            stats_table.add_row("Erros", str(stats["errors"]))
            
            console.print(stats_table)
            
            if stats["errors"] > 0:
                console.print("\n[red]❌ Erros encontrados:[/red]")
                for error in stats["errors_details"]:
                    console.print(f"  • {error}")
            
            return True
        else:
            console.print("[yellow]⚠️  Nenhum arquivo Aurora encontrado para sincronizar[/yellow]")
            return False
        
    except Exception as e:
        console.print(f"[red]❌ Erro no teste de integração: {e}[/red]")
        return False


def test_character_manager():
    """Testa o gerenciador de personagens após a integração"""
    console.print("\n[bold green]👥 Testando Gerenciador de Personagens[/bold green]")
    
    try:
        manager = CharacterManager("data")
        
        # Carregar personagens
        characters = manager.get_all_characters()
        npcs = manager.get_all_npcs()
        
        console.print(f"[green]✅ Personagens carregados: {len(characters)}[/green]")
        console.print(f"[green]✅ NPCs carregados: {len(npcs)}[/green]")
        
        if characters:
            # Mostrar personagens
            table = Table(title="Personagens do Sistema")
            table.add_column("Nome", style="cyan")
            table.add_column("Classe", style="green")
            table.add_column("Raça", style="yellow")
            table.add_column("Nível", style="magenta")
            table.add_column("HP", style="red")
            
            for char in characters:
                table.add_row(
                    char.info.name,
                    char.info.character_class,
                    char.info.race,
                    str(char.combat.level),
                    f"{char.combat.current_hp}/{char.combat.max_hp}"
                )
            
            console.print(table)
            
            # Mostrar detalhes do primeiro personagem
            if characters:
                char = characters[0]
                console.print(f"\n[bold]Detalhes de {char.info.name}:[/bold]")
                
                details_table = Table()
                details_table.add_column("Atributo", style="cyan")
                details_table.add_column("Valor", style="green")
                
                details_table.add_row("ID", char.id)
                details_table.add_row("Nome", char.info.name)
                details_table.add_row("Classe", char.info.character_class)
                details_table.add_row("Raça", char.info.race)
                details_table.add_row("Nível", str(char.combat.level))
                details_table.add_row("Experiência", str(char.combat.experience))
                details_table.add_row("HP Atual", str(char.combat.current_hp))
                details_table.add_row("HP Máximo", str(char.combat.max_hp))
                details_table.add_row("Classe de Armadura", str(char.combat.armor_class))
                details_table.add_row("Iniciativa", str(char.combat.initiative))
                
                console.print(details_table)
                
                # Mostrar atributos
                attrs_table = Table(title="Atributos")
                attrs_table.add_column("Atributo", style="cyan")
                attrs_table.add_column("Valor", style="green")
                attrs_table.add_column("Modificador", style="yellow")
                
                attrs_table.add_row("Força", str(char.stats.strength), str(char.stats.get_modifier("strength")))
                attrs_table.add_row("Destreza", str(char.stats.dexterity), str(char.stats.get_modifier("dexterity")))
                attrs_table.add_row("Constituição", str(char.stats.constitution), str(char.stats.get_modifier("constitution")))
                attrs_table.add_row("Inteligência", str(char.stats.intelligence), str(char.stats.get_modifier("intelligence")))
                attrs_table.add_row("Sabedoria", str(char.stats.wisdom), str(char.stats.get_modifier("wisdom")))
                attrs_table.add_row("Carisma", str(char.stats.charisma), str(char.stats.get_modifier("charisma")))
                
                console.print(attrs_table)
                
                # Mostrar inventário
                if char.inventory:
                    console.print(f"\n[bold]Inventário de {char.info.name}:[/bold]")
                    for item in char.inventory:
                        console.print(f"  • {item}")
        
        return True
        
    except Exception as e:
        console.print(f"[red]❌ Erro no teste do gerenciador: {e}[/red]")
        return False


def main():
    """Função principal da demonstração"""
    print_header()
    
    try:
        # Teste 1: Parser
        parser_success = test_parser()
        
        # Teste 2: Integração
        integration_success = test_integration()
        
        # Teste 3: Gerenciador de Personagens
        manager_success = test_character_manager()
        
        # Resumo
        console.print("\n[bold blue]📊 Resumo dos Testes[/bold blue]")
        
        summary_table = Table()
        summary_table.add_column("Teste", style="cyan")
        summary_table.add_column("Status", style="green")
        
        summary_table.add_row("Parser do Aurora", "✅ Passou" if parser_success else "❌ Falhou")
        summary_table.add_row("Integração", "✅ Passou" if integration_success else "❌ Falhou")
        summary_table.add_row("Gerenciador de Personagens", "✅ Passou" if manager_success else "❌ Falhou")
        
        console.print(summary_table)
        
        if parser_success and integration_success and manager_success:
            console.print("\n[bold green]🎉 Todos os testes passaram! A integração está funcionando.[/bold green]")
        else:
            console.print("\n[bold yellow]⚠️  Alguns testes falharam. Verifique os erros acima.[/bold yellow]")
    
    except Exception as e:
        console.print(f"\n[bold red]❌ Erro geral na demonstração: {e}[/bold red]")
        import traceback
        console.print(traceback.format_exc())


if __name__ == "__main__":
    main()
