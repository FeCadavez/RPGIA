"""
Telas da interface gráfica do RPGIA
"""
import sys
from pathlib import Path

# Adicionar o diretório src ao path para importar módulos
sys.path.insert(0, str(Path(__file__).parent.parent))

from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical
from textual.screen import Screen
from textual.widgets import Static, Button, Label
from typing import Optional
import logging

from character import Character
from ui.widgets import CharacterPanel, InventoryPanel, ChatPanel, CombatPanel

logger = logging.getLogger(__name__)


class MainScreen(Screen):
    """
    Tela principal do RPGIA
    Mostra personagem, inventário e chat
    """
    
    def __init__(self):
        super().__init__()
        self.character_panel = None
        self.inventory_panel = None
        self.chat_panel = None
    
    def compose(self) -> ComposeResult:
        """Compoe a tela principal"""
        with Container(id="main-screen"):
            # Cabeçalho com informações e botões
            with Container(id="main-header"):
                yield Label("RPGIA - Tela Principal", classes="screen-title")
                with Container(id="main-buttons"):
                    yield Button("Combate (F2)", id="combat-button")
                    yield Button("Inventário (F3)", id="inventory-button")
                    yield Button("Sair (Ctrl+Q)", id="exit-button")
            
            # Área principal dividida em duas colunas
            with Horizontal(id="main-content"):
                # Coluna esquerda: Personagem e Inventário
                with Vertical(id="left-column"):
                    yield CharacterPanel(id="main-character-panel")
                    yield InventoryPanel(id="main-inventory-panel")
                
                # Coluna direita: Chat
                with Vertical(id="right-column"):
                    yield ChatPanel(id="main-chat-panel")
    
    def on_mount(self) -> None:
        """Configura a tela quando montada"""
        # Obter referências aos painéis
        self.character_panel = self.query_one("#main-character-panel", CharacterPanel)
        self.inventory_panel = self.query_one("#main-inventory-panel", InventoryPanel)
        self.chat_panel = self.query_one("#main-chat-panel", ChatPanel)
        
        # Atualizar com o personagem ativo
        app = self.app
        if hasattr(app, 'get_current_character'):
            character = app.get_current_character()
            if character:
                self.update_character(character)
    
    def update_character(self, character: Character) -> None:
        """Atualiza a tela com um novo personagem"""
        if self.character_panel:
            self.character_panel.character = character
        if self.inventory_panel:
            self.inventory_panel.character = character
    
    def on_character_changed(self, character: Character) -> None:
        """Chamado quando o personagem ativo muda"""
        self.update_character(character)
    
    def on_button_pressed(self, event) -> None:
        """Manipula pressionamento de botões"""
        if event.button.id == "combat-button":
            self.app.push_screen(CombatScreen())
        elif event.button.id == "inventory-button":
            self.app.push_screen(InventoryScreen())
        elif event.button.id == "exit-button":
            self.app.exit()


class CombatScreen(Screen):
    """
    Tela de combate do RPGIA
    Gerencia batalhas e combatentes
    """
    
    def __init__(self):
        super().__init__()
        self.combat_panel = None
        self.character_panel = None
    
    def compose(self) -> ComposeResult:
        """Compoe a tela de combate"""
        with Container(id="combat-screen"):
            # Cabeçalho
            with Container(id="combat-header"):
                yield Label("RPGIA - Combate", classes="screen-title")
                with Container(id="combat-buttons"):
                    yield Button("Voltar (F1)", id="back-button")
                    yield Button("Adicionar Inimigo", id="add-enemy")
                    yield Button("Sair (Ctrl+Q)", id="exit-button")
            
            # Conteúdo principal
            with Horizontal(id="combat-content"):
                # Coluna esquerda: Painel de combate
                with Vertical(id="combat-left"):
                    yield CombatPanel(id="combat-panel")
                
                # Coluna direita: Personagem
                with Vertical(id="combat-right"):
                    yield CharacterPanel(id="combat-character-panel")
    
    def on_mount(self) -> None:
        """Configura a tela quando montada"""
        self.combat_panel = self.query_one("#combat-panel", CombatPanel)
        self.character_panel = self.query_one("#combat-character-panel", CharacterPanel)
        
        # Adicionar personagem ativo como combatente
        app = self.app
        if hasattr(app, 'get_current_character'):
            character = app.get_current_character()
            if character:
                self.character_panel.character = character
                # Adicionar personagem ao combate
                self.combat_panel.add_combatant(
                    character.info.name,
                    character.combat.max_hp,
                    character.combat.armor_class,
                    character.combat.initiative
                )
    
    def on_character_changed(self, character: Character) -> None:
        """Chamado quando o personagem ativo muda"""
        if self.character_panel:
            self.character_panel.character = character
    
    def on_button_pressed(self, event) -> None:
        """Manipula pressionamento de botões"""
        if event.button.id == "back-button":
            self.app.pop_screen()
        elif event.button.id == "add-enemy":
            self.add_sample_enemy()
        elif event.button.id == "exit-button":
            self.app.exit()
    
    def add_sample_enemy(self) -> None:
        """Adiciona um inimigo de exemplo"""
        import random
        
        enemies = [
            ("Goblin", 7, 15),
            ("Orc", 15, 13),
            ("Troll", 84, 15),
            ("Dragão", 178, 19)
        ]
        
        name, hp, ac = random.choice(enemies)
        self.combat_panel.add_combatant(name, hp, ac)


class InventoryScreen(Screen):
    """
    Tela de inventário detalhado do RPGIA
    """
    
    def __init__(self):
        super().__init__()
        self.inventory_panel = None
        self.character_panel = None
    
    def compose(self) -> ComposeResult:
        """Compoe a tela de inventário"""
        with Container(id="inventory-screen"):
            # Cabeçalho
            with Container(id="inventory-header"):
                yield Label("RPGIA - Inventário", classes="screen-title")
                with Container(id="inventory-buttons"):
                    yield Button("Voltar (F1)", id="back-button")
                    yield Button("Adicionar Item", id="add-item")
                    yield Button("Sair (Ctrl+Q)", id="exit-button")
            
            # Conteúdo principal
            with Horizontal(id="inventory-content"):
                # Coluna esquerda: Inventário detalhado
                with Vertical(id="inventory-left"):
                    yield InventoryPanel(id="inventory-detail-panel")
                
                # Coluna direita: Personagem
                with Vertical(id="inventory-right"):
                    yield CharacterPanel(id="inventory-character-panel")
    
    def on_mount(self) -> None:
        """Configura a tela quando montada"""
        self.inventory_panel = self.query_one("#inventory-detail-panel", InventoryPanel)
        self.character_panel = self.query_one("#inventory-character-panel", CharacterPanel)
        
        # Atualizar com personagem ativo
        app = self.app
        if hasattr(app, 'get_current_character'):
            character = app.get_current_character()
            if character:
                self.character_panel.character = character
                self.inventory_panel.character = character
    
    def on_character_changed(self, character: Character) -> None:
        """Chamado quando o personagem ativo muda"""
        if self.character_panel:
            self.character_panel.character = character
        if self.inventory_panel:
            self.inventory_panel.character = character
    
    def on_button_pressed(self, event) -> None:
        """Manipula pressionamento de botões"""
        if event.button.id == "back-button":
            self.app.pop_screen()
        elif event.button.id == "add-item":
            self.add_sample_item()
        elif event.button.id == "exit-button":
            self.app.exit()
    
    def add_sample_item(self) -> None:
        """Adiciona um item de exemplo ao inventário"""
        import random
        
        items = [
            "Poção de Cura",
            "Espada Longa",
            "Armadura de Couro",
            "Varinha Mágica",
            "Pergaminho de Magia",
            "Moedas de Ouro"
        ]
        
        item = random.choice(items)
        app = self.app
        if hasattr(app, 'get_current_character'):
            character = app.get_current_character()
            if character:
                character.inventory.append(item)
                app.update_character(character)
                # Atualizar painéis
                self.character_panel.character = character
                self.inventory_panel.character = character
