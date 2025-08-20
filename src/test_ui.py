"""
Script de teste para a interface gráfica do RPGIA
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
from rich.panel import Panel
from rich.table import Table
from rich import print as rprint

from ui import RPGIAApp
from character import CharacterManager

console = Console()


def print_header():
    """Imprime o cabeçalho do teste"""
    console.print(Panel.fit(
        "[bold blue]RPGIA - Teste da Interface Gráfica[/bold blue]\n"
        "[cyan]Validação dos Componentes da UI[/cyan]",
        border_style="blue"
    ))


def test_character_manager():
    """Testa o gerenciador de personagens"""
    console.print("\n[bold green]👥 Testando Gerenciador de Personagens[/bold green]")
    
    try:
        manager = CharacterManager("data")
        characters = manager.get_all_characters()
        
        console.print(f"[green]✅ Personagens carregados: {len(characters)}[/green]")
        
        if characters:
            table = Table(title="Personagens Disponíveis")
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
            return True
        else:
            console.print("[yellow]⚠️  Nenhum personagem encontrado[/yellow]")
            return False
            
    except Exception as e:
        console.print(f"[red]❌ Erro no teste do gerenciador: {e}[/red]")
        return False


def test_ui_components():
    """Testa os componentes da UI"""
    console.print("\n[bold green]🎨 Testando Componentes da UI[/bold green]")
    
    try:
        # Testar importação dos componentes
        from ui.widgets import CharacterPanel, InventoryPanel, ChatPanel, CombatPanel
        from ui.screens import MainScreen, CombatScreen, InventoryScreen
        
        console.print("[green]✅ Todos os componentes importados com sucesso[/green]")
        
        # Listar componentes disponíveis
        components = [
            "CharacterPanel",
            "InventoryPanel", 
            "ChatPanel",
            "CombatPanel",
            "MainScreen",
            "CombatScreen",
            "InventoryScreen"
        ]
        
        table = Table(title="Componentes da UI")
        table.add_column("Componente", style="cyan")
        table.add_column("Status", style="green")
        
        for component in components:
            table.add_row(component, "✅ Disponível")
        
        console.print(table)
        return True
        
    except Exception as e:
        console.print(f"[red]❌ Erro no teste dos componentes: {e}[/red]")
        return False


def test_ui_app():
    """Testa a aplicação principal da UI"""
    console.print("\n[bold green]🚀 Testando Aplicação Principal[/bold green]")
    
    try:
        # Testar criação da aplicação
        app = RPGIAApp("data")
        
        console.print("[green]✅ Aplicação criada com sucesso[/green]")
        
        # Verificar propriedades da aplicação
        properties = [
            ("Título", app.TITLE),
            ("Subtítulo", app.SUB_TITLE),
            ("CSS Path", app.CSS_PATH),
            ("Data Directory", app.data_dir)
        ]
        
        table = Table(title="Propriedades da Aplicação")
        table.add_column("Propriedade", style="cyan")
        table.add_column("Valor", style="green")
        
        for prop, value in properties:
            table.add_row(prop, str(value))
        
        console.print(table)
        return True
        
    except Exception as e:
        console.print(f"[red]❌ Erro no teste da aplicação: {e}[/red]")
        return False


def test_css_file():
    """Testa o arquivo CSS"""
    console.print("\n[bold green]🎨 Testando Arquivo CSS[/bold green]")
    
    try:
        css_file = Path("rpgia.css")
        
        if css_file.exists():
            content = css_file.read_text(encoding='utf-8')
            lines = len(content.split('\n'))
            
            console.print(f"[green]✅ Arquivo CSS encontrado: {css_file}[/green]")
            console.print(f"[green]✅ Linhas de CSS: {lines}[/green]")
            
            # Verificar seções importantes
            sections = [
                "Estilos gerais",
                "Cabeçalhos", 
                "Painéis",
                "Chat",
                "Combate",
                "Inventário"
            ]
            
            table = Table(title="Seções do CSS")
            table.add_column("Seção", style="cyan")
            table.add_column("Status", style="green")
            
            for section in sections:
                if section.lower() in content.lower():
                    table.add_row(section, "✅ Presente")
                else:
                    table.add_row(section, "❌ Ausente")
            
            console.print(table)
            return True
        else:
            console.print(f"[red]❌ Arquivo CSS não encontrado: {css_file}[/red]")
            return False
            
    except Exception as e:
        console.print(f"[red]❌ Erro no teste do CSS: {e}[/red]")
        return False


def show_usage_instructions():
    """Mostra instruções de uso"""
    console.print("\n[bold blue]📖 Instruções de Uso[/bold blue]")
    
    instructions = """
    [bold]Para executar a interface gráfica:[/bold]
    
    1. [green]Instalar dependências:[/green]
       pip install -r requirements.txt
    
    2. [green]Executar a aplicação:[/green]
       python src/ui/main_app.py
    
    3. [green]Ou usar o script de teste:[/green]
       python src/test_ui.py
    
    [bold]Controles da interface:[/bold]
    
    • [cyan]F1[/cyan] - Tela Principal
    • [cyan]F2[/cyan] - Tela de Combate  
    • [cyan]F3[/cyan] - Tela de Inventário
    • [cyan]Ctrl+Q[/cyan] - Sair
    
    • [cyan]Tab[/cyan] - Navegar entre elementos
    • [cyan]Enter[/cyan] - Ativar botões/campos
    • [cyan]Setas[/cyan] - Navegar em tabelas
    
    [bold]Funcionalidades:[/bold]
    
    ✅ [green]Exibição de personagem[/green] - Atributos, HP, Mana
    ✅ [green]Inventário[/green] - Itens equipados e mochila
    ✅ [green]Chat[/green] - Entrada do jogador e narrativa
    ✅ [green]Combate[/green] - Gerenciamento de batalhas
    ✅ [green]Integração Aurora[/green] - Personagens importados
    """
    
    console.print(Panel(instructions, title="Como Usar", border_style="blue"))


def main():
    """Função principal do teste"""
    print_header()
    
    try:
        # Executar testes
        tests = [
            ("Gerenciador de Personagens", test_character_manager),
            ("Componentes da UI", test_ui_components),
            ("Aplicação Principal", test_ui_app),
            ("Arquivo CSS", test_css_file)
        ]
        
        results = []
        for test_name, test_func in tests:
            console.print(f"\n[bold]Executando: {test_name}[/bold]")
            result = test_func()
            results.append((test_name, result))
        
        # Resumo dos resultados
        console.print("\n[bold blue]📊 Resumo dos Testes[/bold blue]")
        
        summary_table = Table()
        summary_table.add_column("Teste", style="cyan")
        summary_table.add_column("Status", style="green")
        
        passed = 0
        for test_name, result in results:
            if result:
                summary_table.add_row(test_name, "✅ Passou")
                passed += 1
            else:
                summary_table.add_row(test_name, "❌ Falhou")
        
        console.print(summary_table)
        
        # Conclusão
        if passed == len(tests):
            console.print("\n[bold green]🎉 Todos os testes passaram! A interface está pronta.[/bold green]")
            show_usage_instructions()
        else:
            console.print(f"\n[bold yellow]⚠️  {len(tests) - passed} teste(s) falharam. Verifique os erros acima.[/bold yellow]")
    
    except Exception as e:
        console.print(f"\n[bold red]❌ Erro geral no teste: {e}[/bold red]")
        import traceback
        console.print(traceback.format_exc())


if __name__ == "__main__":
    main()
