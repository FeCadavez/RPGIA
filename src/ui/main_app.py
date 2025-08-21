"""
Aplicação principal da interface gráfica do RPGIA
"""
import sys
from pathlib import Path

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
from ui.screens import MainScreen, CombatScreen, InventoryScreen

logger = logging.getLogger(__name__)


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
    
    def __init__(self, data_dir: str = "data"):
        super().__init__()
        self.data_dir = data_dir
        self.character_manager = None
        self.aurora_integrator = None
        
    def on_mount(self) -> None:
        """Inicializa a aplicação quando montada"""
        logger.info("Inicializando aplicação RPGIA")
        
        try:
            # Inicializar gerenciadores
            self.character_manager = CharacterManager(self.data_dir)
            self.aurora_integrator = AuroraIntegrator("Aurora", self.data_dir)
            
            # Inicializar gerenciador de conteúdo Ollama otimizado
            try:
                self.content_manager = OptimizedRPGIAContentManager()
                if self.content_manager.initialize():
                    logger.info("✅ Ollama Content Manager Otimizado inicializado com sucesso")
                else:
                    # Fallback para versão original
                    self.content_manager = RPGIAContentManager()
                    if self.content_manager.initialize():
                        logger.info("✅ Ollama Content Manager (fallback) inicializado")
                    else:
                        logger.warning("⚠️ Ollama não disponível - usando fallback")
            except Exception as e:
                logger.warning(f"⚠️ Erro ao inicializar versão otimizada: {e}")
                # Fallback para versão original
                self.content_manager = RPGIAContentManager()
                if self.content_manager.initialize():
                    logger.info("✅ Ollama Content Manager (fallback) inicializado")
                else:
                    logger.warning("⚠️ Ollama não disponível - usando fallback")
            
            # Carregar personagem ativo (primeiro disponível)
            characters = self.character_manager.get_all_characters()
            if characters:
                self.current_character = characters[0]
                logger.info(f"Personagem ativo: {self.current_character.info.name}")
            else:
                logger.warning("Nenhum personagem encontrado")
            
            # Mudar para a tela principal
            self.push_screen(MainScreen())
            
        except Exception as e:
            logger.error(f"Erro ao inicializar aplicação: {e}")
            self.notify(f"Erro de inicialização: {e}", severity="error")
    
    def compose(self) -> ComposeResult:
        """Compoe a estrutura básica da aplicação"""
        yield Header()
        yield Container(id="main-container")
        yield Footer()
    
    def on_key(self, event) -> None:
        """Manipula teclas especiais"""
        if event.key == "f1":
            # F1 - Tela principal
            self.push_screen(MainScreen())
        elif event.key == "f2":
            # F2 - Tela de combate
            self.push_screen(CombatScreen())
        elif event.key == "f3":
            # F3 - Tela de inventário
            self.push_screen(InventoryScreen())
        elif event.key == "ctrl+q":
            # Ctrl+Q - Sair
            self.exit()
    
    def switch_character(self, character: Character) -> None:
        """Muda o personagem ativo"""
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
    
    def update_character(self, character: Character) -> None:
        """Atualiza um personagem no sistema"""
        if self.character_manager:
            self.character_manager.update_character(character)
            if self.current_character and self.current_character.id == character.id:
                self.current_character = character
            logger.info(f"Personagem atualizado: {character.info.name}")
    
    def on_exit(self) -> None:
        """Chamado quando a aplicação é fechada"""
        logger.info("Aplicação RPGIA finalizada")


def run_rpgia_ui(data_dir: str = "data") -> None:
    """
    Executa a interface gráfica do RPGIA
    
    Args:
        data_dir: Diretório onde estão os dados do jogo
    """
    app = RPGIAApp(data_dir)
    app.run()


if __name__ == "__main__":
    run_rpgia_ui()
