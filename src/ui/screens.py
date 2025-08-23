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
from textual.events import Key
from typing import Optional
import logging

from character import Character
from ui.widgets import CharacterPanel, InventoryPanel, ChatPanel, CombatPanel
from ui.adventure_screen import AdventureInfoWidget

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
        self.adventure_info_widget = None
    
    def compose(self) -> ComposeResult:
        """Compoe a tela principal"""
        with Container(id="main-screen"):
            # Cabeçalho com informações e botões
            with Container(id="main-header"):
                yield Label("RPGIA - Tela Principal", classes="screen-title")
                with Container(id="main-buttons"):
                    yield Button("Combate (F2)", id="combat-button")
                    yield Button("Inventário (F3)", id="inventory-button")
                    yield Button("Aventuras (F4)", id="adventures-button")
                    yield Button("Salvar e Sair (Ctrl+S)", id="save-exit-button")
                    yield Button("Sair (Ctrl+Q)", id="exit-button")
            
            # Adventure info widget
            yield AdventureInfoWidget(id="adventure-info-widget")
            
            # Área principal dividida em duas colunas
            logger.info("Creating main content area with character, inventory, and chat panels")
            with Horizontal(id="main-content"):
                # Coluna esquerda: Personagem e Inventário
                logger.info("Creating left column with character and inventory panels")
                with Vertical(id="left-column"):
                    yield CharacterPanel(id="main-character-panel")
                    yield InventoryPanel(id="main-inventory-panel")
                
                # Coluna direita: Chat
                logger.info("Creating right column with chat panel")
                with Vertical(id="right-column"):
                    yield ChatPanel(id="main-chat-panel")
    
    def on_mount(self) -> None:
        """Configura a tela quando montada"""
        logger.info("MainScreen on_mount called")
        try:
            # Obter referências aos painéis
            logger.info("Querying for character panel...")
            self.character_panel = self.query_one("#main-character-panel", CharacterPanel)
            logger.info("Character panel found successfully")
            
            logger.info("Querying for inventory panel...")
            self.inventory_panel = self.query_one("#main-inventory-panel", InventoryPanel)
            logger.info("Inventory panel found successfully")
            
            logger.info("Querying for chat panel...")
            self.chat_panel = self.query_one("#main-chat-panel", ChatPanel)
            logger.info("Chat panel found successfully")
            
            logger.info("Querying for adventure info widget...")
            self.adventure_info_widget = self.query_one("#adventure-info-widget", AdventureInfoWidget)
            logger.info("Adventure info widget found successfully")
            
            logger.info("All panels referenced successfully")
            
            # Atualizar com o personagem ativo
            app = self.app
            if hasattr(app, 'get_current_character'):
                character = app.get_current_character()
                if character:
                    logger.info(f"Updating character: {character.info.name}")
                    self.update_character(character)
                else:
                    logger.warning("No current character found")
            else:
                logger.warning("App has no get_current_character method")
            
            # Update adventure info if available
            logger.info("Updating adventure info")
            self.update_adventure_info()
            
            # Focus the chat input field for immediate typing
            logger.info("Focusing chat input field")
            try:
                chat_input = self.chat_panel.query_one("#chat-input-field")
                chat_input.focus()
                logger.info("Chat input field focused successfully")
            except Exception as e:
                logger.warning(f"Could not focus chat input field: {e}")
            
            logger.info("MainScreen on_mount completed successfully")
        except Exception as e:
            logger.error(f"Error in MainScreen on_mount: {e}", exc_info=True)
    
    def update_character(self, character: Character) -> None:
        """Atualiza a tela com um novo personagem"""
        if self.character_panel:
            self.character_panel.character = character
        if self.inventory_panel:
            self.inventory_panel.character = character
    
    def on_character_changed(self, character: Character) -> None:
        """Chamado quando o personagem ativo muda"""
        self.update_character(character)
    
    def on_screen_resume(self) -> None:
        """Called when the screen becomes active again"""
        # Update adventure info when returning to main screen
        self.update_adventure_info()
    
    def on_button_pressed(self, event) -> None:
        """Manipula pressionamento de botões"""
        if event.button.id == "combat-button":
            self.app.push_screen(CombatScreen())
        elif event.button.id == "inventory-button":
            self.app.push_screen(InventoryScreen())
        elif event.button.id == "save-exit-button":
            self.save_and_exit()
        elif event.button.id == "adventures-button":
            self.show_adventure_selection()
        elif event.button.id == "exit-button":
            self.app.exit()
    
    def save_and_exit(self) -> None:
        """Salva o estado atual e sai do jogo"""
        logger.info("Save and exit requested")
        try:
            # Get current adventure session
            app = self.app
            if hasattr(app, 'get_current_adventure_session'):
                session = app.get_current_adventure_session()
                if session:
                    logger.info(f"Saving adventure session: {session.session_id}")
                    # Save the current state
                    if hasattr(app, 'story_manager'):
                        app.story_manager.save_current_context(session.session_id)
                        logger.info("Adventure state saved successfully")
                    
                    # Show confirmation message
                    self.notify("✅ Aventura salva com sucesso! Saindo...", severity="information")
                    
                    # Exit after a short delay to show the message
                    self.app.call_after_refresh(self.app.exit)
                else:
                    logger.warning("No current adventure session to save")
                    self.notify("⚠️ Nenhuma aventura ativa para salvar", severity="warning")
                    self.app.exit()
            else:
                logger.warning("App has no get_current_adventure_session method")
                self.app.exit()
        except Exception as e:
            logger.error(f"Error during save and exit: {e}", exc_info=True)
            self.notify("❌ Erro ao salvar aventura", severity="error")
            self.app.exit()

    def show_adventure_selection(self) -> None:
        """Show adventure selection screen"""
        try:
            from ui.adventure_screen import AdventureSelectionScreen
            
            app = self.app
            character = app.get_current_character()
            if character and hasattr(app, 'story_manager'):
                self.app.push_screen(AdventureSelectionScreen(app.story_manager, character.id))
            else:
                self.notify("No character or story manager available", severity="warning")
        except Exception as e:
            logger.error(f"Error showing adventure selection: {e}")
            self.notify("Error showing adventure selection", severity="error")
    
    def on_key(self, event: Key) -> None:
        """Manipula eventos de teclado"""
        if event.key == "f2":
            self.app.push_screen(CombatScreen())
        elif event.key == "f3":
            self.app.push_screen(InventoryScreen())
        elif event.key == "f4":
            self.show_adventure_selection()
        elif event.key == "ctrl+s":
            self.save_and_exit()

    def update_adventure_info(self) -> None:
        """Update adventure information display"""
        try:
            app = self.app
            logger.info(f"Updating adventure info - current_adventure: {hasattr(app, 'current_adventure')}, current_session_id: {getattr(app, 'current_session_id', None)}")
            
            if (hasattr(app, 'current_adventure') and app.current_adventure and 
                hasattr(app, 'story_manager') and app.story_manager and
                hasattr(app, 'current_session_id') and app.current_session_id):
                
                # Get story summary
                summary = app.story_manager.get_story_summary(app.current_session_id)
                logger.info(f"Adventure info - name: {app.current_adventure.adventure_name}, location: {app.current_adventure.current_location}, summary: {summary[:50]}...")
                
                # Update adventure info widget
                if self.adventure_info_widget:
                    self.adventure_info_widget.update_info(
                        adventure_name=app.current_adventure.adventure_name,
                        location=app.current_adventure.current_location,
                        summary=summary
                    )
                    logger.info("Adventure info widget updated successfully")
                else:
                    logger.warning("Adventure info widget not found")
            else:
                # Clear adventure info
                if self.adventure_info_widget:
                    self.adventure_info_widget.clear_info()
                    logger.info("Adventure info cleared")
                else:
                    logger.warning("Adventure info widget not found for clearing")
        except Exception as e:
            logger.error(f"Error updating adventure info: {e}")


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
