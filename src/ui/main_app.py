"""
Aplicação principal da interface gráfica do RPGIA
"""
import sys
import logging
from pathlib import Path
from datetime import datetime

# Configure logging to file
log_filename = f"rpgia_debug_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
logging.basicConfig(
    level=logging.DEBUG,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(log_filename, encoding='utf-8'),
        logging.StreamHandler(sys.stdout)
    ]
)

# Adicionar o diretório src ao path para importar módulos
sys.path.insert(0, str(Path(__file__).parent.parent))

from textual.app import App, ComposeResult
from textual.containers import Container
from textual.reactive import reactive
from textual.widgets import Header, Footer
from typing import Optional, Dict, Any
import logging

from character import CharacterManager, Character
from aurora import AuroraIntegrator
from ollama_integration import RPGIAContentManager
from ollama_optimized import OptimizedRPGIAContentManager
from ollama_enhanced import EnhancedRPGIAContentManager
from memory.story_manager import StoryManager
from ui.screens import MainScreen, CombatScreen, InventoryScreen
from ui.adventure_screen import AdventureSelectionScreen

logger = logging.getLogger(__name__)
logger.info("="*50)
logger.info("RPGIA APPLICATION STARTING")
logger.info("="*50)


class RPGIAApp(App):
    """
    Aplicação principal do RPGIA com interface gráfica
    """
    
    CSS_PATH = str(Path(__file__).parent.parent.parent / "rpgia.css")
    TITLE = "RPGIA - Solo RPG System"
    SUB_TITLE = "Interface Gráfica"
    
    # Estado global da aplicação
    current_character: reactive[Optional[Character]] = reactive(None)
    character_manager: Optional[CharacterManager] = None
    aurora_integrator: Optional[AuroraIntegrator] = None
    content_manager: Optional[RPGIAContentManager] = None
    story_manager: Optional[StoryManager] = None
    current_session_id: Optional[str] = None
    current_adventure: Optional[Any] = None
    
    def __init__(self, data_dir: str = "data"):
        super().__init__()
        self.data_dir = data_dir
        self.character_manager = None
        self.aurora_integrator = None
        logger.info(f"RPGIAApp initialized with data_dir: {data_dir}")
        
    def compose(self) -> ComposeResult:
        """Compoe a estrutura básica da aplicação"""
        logger.info("Composing main app structure")
        yield Header()
        yield Container(id="main-container")
        yield Footer()
    
    def on_ready(self) -> None:
        """Called when the app is ready to start"""
        logger.info("="*30)
        logger.info("ON_READY: App is ready, initializing screens")
        logger.info("="*30)
        
        try:
            # Inicializar gerenciadores
            logger.info("Initializing character manager...")
            self.character_manager = CharacterManager(self.data_dir)
            logger.info("Character manager initialized successfully")
            
            logger.info("Initializing aurora integrator...")
            self.aurora_integrator = AuroraIntegrator("Aurora", self.data_dir)
            logger.info("Aurora integrator initialized successfully")
            
            # Inicializar story manager
            logger.info("Initializing story manager...")
            self.story_manager = StoryManager()
            logger.info("✅ Story Manager inicializado com sucesso")
            
            # Inicializar gerenciador de conteúdo Ollama enhanced
            logger.info("Initializing content manager...")
            try:
                self.content_manager = EnhancedRPGIAContentManager()
                if self.content_manager.initialize():
                    # Connect story manager to content manager
                    self.content_manager.set_story_manager(self.story_manager)
                    logger.info("✅ Enhanced Ollama Content Manager inicializado com sucesso")
                else:
                    # Fallback para versão otimizada
                    logger.info("Enhanced failed, trying optimized...")
                    self.content_manager = OptimizedRPGIAContentManager()
                    if self.content_manager.initialize():
                        logger.info("✅ Ollama Content Manager Otimizado (fallback) inicializado")
                    else:
                        # Fallback para versão original
                        logger.info("Optimized failed, trying original...")
                        self.content_manager = RPGIAContentManager()
                        if self.content_manager.initialize():
                            logger.info("✅ Ollama Content Manager (fallback) inicializado")
                        else:
                            logger.warning("⚠️ Ollama não disponível - usando fallback")
            except Exception as e:
                logger.warning(f"⚠️ Erro ao inicializar versão enhanced: {e}")
                # Fallback para versão otimizada
                self.content_manager = OptimizedRPGIAContentManager()
                if self.content_manager.initialize():
                    logger.info("✅ Ollama Content Manager Otimizado (fallback) inicializado")
                else:
                    # Fallback para versão original
                    self.content_manager = RPGIAContentManager()
                    if self.content_manager.initialize():
                        logger.info("✅ Ollama Content Manager (fallback) inicializado")
                    else:
                        logger.warning("⚠️ Ollama não disponível - usando fallback")
            
            # Carregar personagem ativo (primeiro disponível)
            logger.info("Loading characters...")
            characters = self.character_manager.get_all_characters()
            logger.info(f"Found {len(characters)} characters")
            if characters:
                self.current_character = characters[0]
                logger.info(f"Personagem ativo: {self.current_character.info.name}")
            else:
                logger.warning("Nenhum personagem encontrado")
            
            # Check if character has active adventures
            logger.info("Checking for adventures...")
            if self.current_character:
                adventures = self.story_manager.get_available_adventures(self.current_character.id)
                logger.info(f"Found {len(adventures)} adventures for character {self.current_character.id}")
                if adventures:
                    # Show adventure selection screen
                    logger.info("Pushing AdventureSelectionScreen (with adventures)")
                    self.push_screen(AdventureSelectionScreen(self.story_manager, self.current_character.id))
                else:
                    # Show adventure selection screen to create new adventure
                    logger.info("Pushing AdventureSelectionScreen (no adventures)")
                    self.push_screen(AdventureSelectionScreen(self.story_manager, self.current_character.id))
            else:
                # No character available, show main screen
                logger.info("Pushing MainScreen (no character)")
                self.push_screen(MainScreen())
            
            logger.info("ON_READY completed successfully")
            
        except Exception as e:
            logger.error(f"Erro ao inicializar aplicação: {e}", exc_info=True)
            self.notify(f"Erro de inicialização: {e}", severity="error")
            # Fallback: always show main screen
            logger.info("Fallback: pushing MainScreen")
            try:
                self.push_screen(MainScreen())
            except Exception as fallback_error:
                logger.error(f"Fallback also failed: {fallback_error}", exc_info=True)
    

    
    def on_key(self, event) -> None:
        """Manipula teclas especiais"""
        logger.info(f"Key pressed: {event.key}")
        try:
            if event.key == "f1":
                # F1 - Tela principal
                logger.info("F1 pressed - pushing MainScreen")
                self.push_screen(MainScreen())
            elif event.key == "f2":
                # F2 - Tela de combate
                logger.info("F2 pressed - pushing CombatScreen")
                self.push_screen(CombatScreen())
            elif event.key == "f3":
                # F3 - Tela de inventário
                logger.info("F3 pressed - pushing InventoryScreen")
                self.push_screen(InventoryScreen())
            elif event.key == "f4":
                # F4 - Tela de seleção de aventuras
                logger.info("F4 pressed - pushing AdventureSelectionScreen")
                if self.current_character and self.story_manager:
                    self.push_screen(AdventureSelectionScreen(self.story_manager, self.current_character.id))
                else:
                    logger.warning("No character or story manager available for F4")
                    self.notify("No character available for adventures", severity="warning")
            elif event.key == "ctrl+q":
                # Ctrl+Q - Sair
                logger.info("Ctrl+Q pressed - exiting")
                self.exit()
        except Exception as e:
            logger.error(f"Error handling key {event.key}: {e}", exc_info=True)
            self.notify(f"Error handling key {event.key}", severity="error")
    
    def switch_character(self, character: Character) -> None:
        """Muda o personagem ativo"""
        logger.info(f"Switching character to: {character.info.name}")
        self.current_character = character
        logger.info(f"Personagem ativo alterado para: {character.info.name}")
        
        # Notificar todas as telas sobre a mudança
        for screen in self.screen_stack:
            if hasattr(screen, 'on_character_changed'):
                screen.on_character_changed(character)
    
    def get_character_manager(self) -> Optional[CharacterManager]:
        """Retorna o gerenciador de personagens"""
        return self.character_manager
    
    def get_content_manager(self) -> Optional[RPGIAContentManager]:
        """Retorna o gerenciador de conteúdo Ollama"""
        return self.content_manager
    
    def get_aurora_integrator(self) -> Optional[AuroraIntegrator]:
        """Retorna o integrador do Aurora"""
        return self.aurora_integrator
    
    def get_current_character(self) -> Optional[Character]:
        """Retorna o personagem ativo"""
        return self.current_character
    
    def get_current_adventure_session(self):
        """Retorna a sessão de aventura atual"""
        if hasattr(self, 'current_session_id') and self.current_session_id:
            # Create a simple session object with the current session ID
            class AdventureSession:
                def __init__(self, session_id):
                    self.session_id = session_id
            
            return AdventureSession(self.current_session_id)
        return None
    
    def update_character(self, character: Character) -> None:
        """Atualiza um personagem no sistema"""
        if self.character_manager:
            self.character_manager.update_character(character)
            if self.current_character and self.current_character.id == character.id:
                self.current_character = character
            logger.info(f"Personagem atualizado: {character.info.name}")
    
    def on_exit(self) -> None:
        """Chamado quando a aplicação é fechada"""
        logger.info("="*30)
        logger.info("APPLICATION EXITING")
        logger.info("="*30)


def run_rpgia_ui(data_dir: str = "data") -> None:
    """
    Executa a interface gráfica do RPGIA
    
    Args:
        data_dir: Diretório onde estão os dados do jogo
    """
    logger.info(f"Starting RPGIA UI with data_dir: {data_dir}")
    try:
        app = RPGIAApp(data_dir)
        logger.info("RPGIAApp created, starting run...")
        app.run()
        logger.info("RPGIAApp run completed")
    except Exception as e:
        logger.error(f"Error running RPGIA UI: {e}", exc_info=True)


if __name__ == "__main__":
    run_rpgia_ui()
