"""
Widgets (componentes) da interface gráfica do RPGIA
"""
import sys
from pathlib import Path

# Adicionar o diretório src ao path para importar módulos
sys.path.insert(0, str(Path(__file__).parent.parent))

from textual.app import ComposeResult
import random
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import Static, DataTable, Input, Button, Label, ProgressBar, TextArea
from textual.reactive import reactive
from textual import events
from typing import Optional, List, Dict, Any, Tuple
import logging

from character import Character, CharacterStats, CharacterCombat
from narrative import create_narrative_response, get_narrative_suggestions
from ollama_optimized import OptimizedRPGIAContentManager

logger = logging.getLogger(__name__)


class CharacterPanel(Static):
    """
    Painel que exibe informações do personagem ativo
    """
    
    character: reactive[Optional[Character]] = reactive(None)
    
    def __init__(self, character: Optional[Character] = None, **kwargs):
        super().__init__(**kwargs)
        self.character = character
    
    def compose(self) -> ComposeResult:
        """Compoe o painel do personagem"""
        with Container(id="character-widget-container"):
            yield Label("Personagem", classes="panel-title")
            
            with Container(id="character-info"):
                yield Label("Nome: ", id="char-name")
                yield Label("Classe: ", id="char-class")
                yield Label("Raça: ", id="char-race")
                yield Label("Nível: ", id="char-level")
            
            with Container(id="character-stats"):
                yield Label("Atributos", classes="section-title")
                yield Label("Força: ", id="char-strength")
                yield Label("Destreza: ", id="char-dexterity")
                yield Label("Constituição: ", id="char-constitution")
                yield Label("Inteligência: ", id="char-intelligence")
                yield Label("Sabedoria: ", id="char-wisdom")
                yield Label("Carisma: ", id="char-charisma")
            
            with Container(id="character-combat"):
                yield Label("Combate", classes="section-title")
                yield Label("HP: ", id="char-hp")
                yield ProgressBar(id="char-hp-bar", show_eta=False)
                yield Label("Mana: ", id="char-mana")
                yield ProgressBar(id="char-mana-bar", show_eta=False)
                yield Label("AC: ", id="char-ac")
                yield Label("Iniciativa: ", id="char-initiative")
    
    def on_mount(self) -> None:
        """Atualiza o painel quando montado"""
        self.update_character_display()
    
    def update_character_display(self) -> None:
        """Atualiza a exibição do personagem"""
        if not self.character:
            self.update_labels_empty()
            return
        
        try:
            # Informações básicas
            self.query_one("#char-name").update(f"Nome: {self.character.info.name}")
            self.query_one("#char-class").update(f"Classe: {self.character.info.character_class}")
            self.query_one("#char-race").update(f"Raça: {self.character.info.race}")
            self.query_one("#char-level").update(f"Nível: {self.character.combat.level}")
            
            # Atributos
            self.query_one("#char-strength").update(f"Força: {self.character.stats.strength} ({self.character.stats.get_modifier('strength'):+d})")
            self.query_one("#char-dexterity").update(f"Destreza: {self.character.stats.dexterity} ({self.character.stats.get_modifier('dexterity'):+d})")
            self.query_one("#char-constitution").update(f"Constituição: {self.character.stats.constitution} ({self.character.stats.get_modifier('constitution'):+d})")
            self.query_one("#char-intelligence").update(f"Inteligência: {self.character.stats.intelligence} ({self.character.stats.get_modifier('intelligence'):+d})")
            self.query_one("#char-wisdom").update(f"Sabedoria: {self.character.stats.wisdom} ({self.character.stats.get_modifier('wisdom'):+d})")
            self.query_one("#char-charisma").update(f"Carisma: {self.character.stats.charisma} ({self.character.stats.get_modifier('charisma'):+d})")
            
            # Combate
            self.query_one("#char-hp").update(f"HP: {self.character.combat.current_hp}/{self.character.combat.max_hp}")
            hp_bar = self.query_one("#char-hp-bar")
            hp_bar.update(progress=self.character.combat.current_hp, total=self.character.combat.max_hp)
            
            self.query_one("#char-mana").update(f"Mana: {self.character.combat.current_mana}/{self.character.combat.max_mana}")
            mana_bar = self.query_one("#char-mana-bar")
            mana_bar.update(progress=self.character.combat.current_mana, total=self.character.combat.max_mana)
            
            self.query_one("#char-ac").update(f"AC: {self.character.combat.armor_class}")
            self.query_one("#char-initiative").update(f"Iniciativa: {self.character.combat.initiative:+d}")
        except Exception as e:
            # Elementos ainda não foram montados, aguardar
            pass
    
    def update_labels_empty(self) -> None:
        """Atualiza labels quando não há personagem"""
        try:
            labels = [
                "#char-name", "#char-class", "#char-race", "#char-level",
                "#char-strength", "#char-dexterity", "#char-constitution",
                "#char-intelligence", "#char-wisdom", "#char-charisma",
                "#char-hp", "#char-mana", "#char-ac", "#char-initiative"
            ]
            
            for label_id in labels:
                try:
                    label = self.query_one(label_id)
                    if label_id == "#char-name":
                        label.update("Nome: Nenhum personagem selecionado")
                    else:
                        label.update(f"{label_id[1:].replace('-', ' ').title()}: --")
                except Exception:
                    # Elemento ainda não foi montado
                    pass
            
            # Barras de progresso
            try:
                self.query_one("#char-hp-bar").update(progress=0, total=1)
                self.query_one("#char-mana-bar").update(progress=0, total=1)
            except Exception:
                # Elementos ainda não foram montados
                pass
        except Exception:
            # Widget ainda não foi montado
            pass
    
    def watch_character(self, character: Optional[Character]) -> None:
        """Observa mudanças no personagem"""
        # Atualizar após um pequeno delay para garantir que os elementos estão montados
        try:
            self.update_character_display()
        except Exception:
            # Se falhar, tentar novamente após um breve delay
            pass


class InventoryPanel(Static):
    """
    Painel que exibe o inventário do personagem
    """
    
    character: reactive[Optional[Character]] = reactive(None)
    
    def __init__(self, character: Optional[Character] = None, **kwargs):
        super().__init__(**kwargs)
        self.character = character
    
    def compose(self) -> ComposeResult:
        """Compoe o painel do inventário"""
        with Container(id="inventory-widget-container"):
            yield Label("Inventário", classes="panel-title")
            
            with Container(id="equipped-items"):
                yield Label("Equipado", classes="section-title")
                yield DataTable(id="equipped-table")
            
            with Container(id="backpack-items"):
                yield Label("Mochila", classes="section-title")
                yield DataTable(id="backpack-table")
    
    def on_mount(self) -> None:
        """Configura as tabelas quando montado"""
        self.setup_tables()
        self.update_inventory_display()
    
    def setup_tables(self) -> None:
        """Configura as tabelas de inventário"""
        # Tabela de itens equipados
        equipped_table = self.query_one("#equipped-table")
        equipped_table.add_columns("Slot", "Item", "Tipo")
        
        # Tabela da mochila
        backpack_table = self.query_one("#backpack-table")
        backpack_table.add_columns("Item", "Quantidade", "Tipo")
    
    def update_inventory_display(self) -> None:
        """Atualiza a exibição do inventário"""
        try:
            equipped_table = self.query_one("#equipped-table")
            backpack_table = self.query_one("#backpack-table")
            
            # Limpar tabelas
            equipped_table.clear()
            backpack_table.clear()
            
            if not self.character:
                return
            
            # Processar inventário
            inventory = self.character.inventory
            
            # Separar itens equipados e da mochila (simplificado)
            equipped_items = []
            backpack_items = {}
            
            for item in inventory:
                if "Spell:" in item:
                    # Magias vão para a mochila
                    if item not in backpack_items:
                        backpack_items[item] = 1
                    else:
                        backpack_items[item] += 1
                elif any(keyword in item.lower() for keyword in ["sword", "armor", "shield", "weapon"]):
                    # Itens de combate são equipados
                    equipped_items.append(("Arma/Armadura", item, "Equipamento"))
                else:
                    # Outros itens vão para a mochila
                    if item not in backpack_items:
                        backpack_items[item] = 1
                    else:
                        backpack_items[item] += 1
            
            # Adicionar itens equipados
            for slot, item, item_type in equipped_items:
                equipped_table.add_row(slot, item, item_type)
            
            # Adicionar itens da mochila
            for item, quantity in backpack_items.items():
                item_type = "Magia" if "Spell:" in item else "Item"
                backpack_table.add_row(item, str(quantity), item_type)
        except Exception:
            # Widget ainda não foi montado
            pass
    
    def watch_character(self, character: Optional[Character]) -> None:
        """Observa mudanças no personagem"""
        # Atualizar após um pequeno delay para garantir que os elementos estão montados
        try:
            self.update_inventory_display()
        except Exception:
            # Se falhar, tentar novamente após um breve delay
            pass


class ChatPanel(Static):
    """
    Painel de chat para entrada do jogador e narrativa
    """
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.chat_history: List[Dict[str, str]] = []
        self.session_state: Dict[str, Any] = {
            'current_location': 'taverna',
            'current_npcs': ['Gareth'],
            'mood': 'acolhedor',
            'time_of_day': 'manhã',
            'recent_actions': [],
            'action_counter': 0
        }
    
    def compose(self) -> ComposeResult:
        """Compoe o painel de chat"""
        with Container(id="chat-widget-container"):
            yield Label("Chat & Narrativa", classes="panel-title")
            
            with ScrollableContainer(id="chat-history"):
                yield TextArea("", id="chat-display", read_only=True)
            
            with Container(id="chat-input"):
                yield Input(placeholder="Digite sua ação...", id="chat-input-field")
                yield Button("Enviar", id="send-button")
    
    def on_mount(self) -> None:
        """Configura o chat quando montado"""
        # Check if we're continuing an existing adventure
        app = self.app
        session_id = getattr(app, 'current_session_id', None)
        
        if session_id:
            # Load existing chat history for this session
            self.load_chat_history(session_id)
        else:
            # Show welcome messages for new adventure
            self.add_message("Sistema", "Bem-vindo ao RPGIA + Ollama! Digite suas ações no campo abaixo.")
            self.add_message("Sistema", "Use F1, F2, F3 para navegar entre as telas.")
            self.add_message("Sistema", "Digite comandos como 'explorar', 'atacar', 'inventário' para interagir.")
            self.add_message("Sistema", "💡 Dica: Selecione texto no chat e use Ctrl+C para copiar!")
            
            # Verificar se Ollama está disponível
            content_manager = None
            if hasattr(app, 'get_content_manager'):
                content_manager = app.get_content_manager()
            
            if content_manager:
                if isinstance(content_manager, OptimizedRPGIAContentManager):
                    self.add_message("Sistema", "🤖 Ollama/Llama2 integrado! (Streaming Ativo)")
                    self.add_message("Sistema", "  ⚡ Feedback imediato com streaming")
                    self.add_message("Sistema", "  /help - Ver todos os comandos")
                    self.add_message("Sistema", "  ⚡ /quick [prompt] - Geração ultra-rápida")
                    self.add_message("Sistema", "  /npc wizard mysterious - Gerar NPC")
                    self.add_message("Sistema", "  /quest mystery desert - Gerar quest")
                    self.add_message("Sistema", "  🌍 /context fantasy kingdom - Contexto completo")
                else:
                    self.add_message("Sistema", "🤖 Ollama/Llama2 integrado! (Versão Original)")
                    self.add_message("Sistema", "  /help - Ver todos os comandos")
                    self.add_message("Sistema", "  ⚡ /quick [prompt] - Geração ultra-rápida")
                    self.add_message("Sistema", "  /npc wizard mysterious - Gerar NPC (rápido)")
                    self.add_message("Sistema", "  /quest mystery desert - Gerar quest (rápido)")
                    self.add_message("Sistema", "  🌍 /context fantasy kingdom - Contexto completo (8k tokens)")
            else:
                self.add_message("Sistema", "⚠️ Ollama não disponível - usando sistema narrativo padrão")
            
            self.add_message("Narrativa", "Você está em uma taverna movimentada. O ar está cheio do aroma de cerveja e comida.")
            self.add_message("Sistema", "Vários aventureiros conversam animadamente em mesas próximas.")
            self.add_message("Sistema", "O taverneiro Gareth observa você com interesse.")
            
            # Adicionar mais mensagens para testar o scroll
            self.add_sample_messages()
    
    def add_message(self, sender: str, message: str) -> None:
        """Adiciona uma mensagem ao histórico"""
        self.chat_history.append({"sender": sender, "message": message})
        self.update_chat_display()
    
    def load_chat_history(self, session_id: str) -> None:
        """Load chat history from database for existing adventure"""
        try:
            from memory.db_handler import fetch_chat_history
            
            # Get character ID from app
            app = self.app
            character_id = None
            if hasattr(app, 'get_current_character'):
                character = app.get_current_character()
                if character:
                    character_id = character.id
            
            if character_id:
                # Fetch chat history from database
                chat_history = fetch_chat_history(character_id, last_n=50)  # Get last 50 messages
                
                if chat_history:
                    # Clear current chat history
                    self.chat_history = []
                    
                    # Add system message indicating loaded history
                    self.add_message("Sistema", f"📚 Carregando histórico da aventura... ({len(chat_history)} mensagens)")
                    
                    # Add chat history messages
                    for chat_entry in chat_history:
                        if chat_entry.get('session_id') == session_id:
                            # Add player message
                            if chat_entry.get('message'):
                                self.add_message("Jogador", chat_entry['message'])
                            
                            # Add AI response
                            if chat_entry.get('response'):
                                self.add_message("Narrativa (Llama2)", chat_entry['response'])
                    
                    # Add continuation message
                    self.add_message("Sistema", "✅ Aventura carregada! Continue de onde parou...")
                    
                    logger.info(f"Loaded {len(chat_history)} chat messages for session {session_id}")
                else:
                    # No chat history found, show welcome message
                    self.add_message("Sistema", "🆕 Nova aventura iniciada! Digite suas ações para começar.")
                    logger.info(f"No chat history found for session {session_id}")
            else:
                # Fallback if no character found
                self.add_message("Sistema", "⚠️ Erro ao carregar histórico - personagem não encontrado")
                logger.warning(f"No character found for loading chat history")
                
        except Exception as e:
            logger.error(f"Error loading chat history for session {session_id}: {e}", exc_info=True)
            self.add_message("Sistema", f"⚠️ Erro ao carregar histórico: {e}")
            # Fallback to welcome message
            self.add_message("Sistema", "🆕 Nova aventura iniciada! Digite suas ações para começar.")
    
    def update_chat_display(self) -> None:
        """Atualiza a exibição do chat"""
        chat_display = self.query_one("#chat-display")
        
        # Mostrar todas as mensagens (não apenas as últimas 20)
        display_text = ""
        for msg in self.chat_history:
            display_text += f"{msg['sender']}: {msg['message']}\n"
        
        # Update TextArea content
        chat_display.load_text(display_text)
        
        # Scroll para o final automaticamente
        self.scroll_to_bottom()
    
    def scroll_to_bottom(self) -> None:
        """Rola o chat para o final"""
        try:
            chat_history = self.query_one("#chat-history")
            if hasattr(chat_history, 'scroll_end'):
                chat_history.scroll_end()
        except Exception:
            # Se não conseguir scrollar, ignora
            pass
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Manipula pressionamento de botões"""
        if event.button.id == "send-button":
            self.send_message()
    
    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Manipula envio de mensagem"""
        self.send_message()
    
    def on_key(self, event: events.Key) -> None:
        """Manipula eventos de teclado"""
        # Handle Ctrl+C for copying selected text from chat display
        if event.key == "ctrl+c":
            chat_display = self.query_one("#chat-display")
            if hasattr(chat_display, 'selected_text') and chat_display.selected_text:
                # Copy selected text to clipboard
                import pyperclip
                try:
                    pyperclip.copy(chat_display.selected_text)
                    self.add_message("Sistema", "📋 Texto copiado para a área de transferência!")
                except ImportError:
                    # Fallback if pyperclip is not available
                    self.add_message("Sistema", "⚠️ Instale 'pyperclip' para copiar texto: pip install pyperclip")
                except Exception as e:
                    self.add_message("Sistema", f"❌ Erro ao copiar: {e}")
            else:
                self.add_message("Sistema", "💡 Selecione o texto primeiro, depois use Ctrl+C para copiar")
    
    def send_message(self) -> None:
        """Envia a mensagem do jogador"""
        input_field = self.query_one("#chat-input-field")
        message = input_field.value.strip()
        
        if message:
            self.add_message("Jogador", message)
            input_field.value = ""
            
            # Verificar se é um comando especial
            if self._is_special_command(message):
                self._handle_special_command(message)
            else:
                # Processar ação normal do jogador
                self.process_player_action(message)
    
    def _is_special_command(self, message: str) -> bool:
        """Verifica se a mensagem é um comando especial"""
        special_commands = [
            "/npc", "/quest", "/location", "/item", "/encounter", 
            "/treasure", "/puzzle", "/help", "/generate", "/context", "/quick"
        ]
        return any(message.lower().startswith(cmd) for cmd in special_commands)
    
    def _handle_special_command(self, command: str) -> None:
        """Manipula comandos especiais para gerar conteúdo com Ollama"""
        try:
            app = self.app
            content_manager = None
            if hasattr(app, 'get_content_manager'):
                content_manager = app.get_content_manager()
            
            if not content_manager:
                self.add_message("Sistema", "❌ Ollama não está disponível para comandos especiais")
                return
            
            command_lower = command.lower()
            
            if command_lower.startswith("/npc"):
                self._generate_npc_command(content_manager, command)
            elif command_lower.startswith("/quest"):
                self._generate_quest_command(content_manager, command)
            elif command_lower.startswith("/location"):
                self._generate_location_command(content_manager, command)
            elif command_lower.startswith("/item"):
                self._generate_item_command(content_manager, command)
            elif command_lower.startswith("/encounter"):
                self._generate_encounter_command(content_manager, command)
            elif command_lower.startswith("/treasure"):
                self._generate_treasure_command(content_manager, command)
            elif command_lower.startswith("/puzzle"):
                self._generate_puzzle_command(content_manager, command)
            elif command_lower.startswith("/help"):
                self._show_help()
            elif command_lower.startswith("/generate"):
                self._generate_custom_content(content_manager, command)
            elif command_lower.startswith("/context"):
                self._generate_rpg_context(content_manager, command)
            elif command_lower.startswith("/quick"):
                self._generate_quick_content(content_manager, command)
            else:
                self.add_message("Sistema", "❌ Comando não reconhecido. Use /help para ver comandos disponíveis")
                
        except Exception as e:
            logger.error(f"Erro ao processar comando especial: {e}")
            self.add_message("Sistema", f"❌ Erro ao processar comando: {e}")
    
    def _generate_npc_command(self, content_manager, command: str) -> None:
        """Gera NPC usando Ollama"""
        try:
            # Parse command: /npc [role] [personality]
            parts = command.split()
            role = parts[1] if len(parts) > 1 else "merchant"
            personality = parts[2] if len(parts) > 2 else "friendly"
            
            self.add_message("Sistema", f"🤖 Gerando NPC {role} {personality}...")
            
            npc = content_manager.create_npc(role=role, personality=personality)
            if npc:
                self.add_message("NPC Gerado", npc)
            else:
                self.add_message("Sistema", "❌ Falha ao gerar NPC")
                
        except Exception as e:
            logger.error(f"Erro ao gerar NPC: {e}")
            self.add_message("Sistema", f"❌ Erro ao gerar NPC: {e}")
    
    def _generate_quest_command(self, content_manager, command: str) -> None:
        """Gera quest hook usando Ollama"""
        try:
            # Parse command: /quest [theme] [setting]
            parts = command.split()
            theme = parts[1] if len(parts) > 1 else "mystery"
            setting = parts[2] if len(parts) > 2 else "fantasy"
            
            self.add_message("Sistema", f"🏆 Gerando quest {theme} em {setting}...")
            
            quest = content_manager.create_adventure_hook(theme=theme, setting=setting)
            if quest:
                self.add_message("Quest Gerada", quest)
            else:
                self.add_message("Sistema", "❌ Falha ao gerar quest")
                
        except Exception as e:
            logger.error(f"Erro ao gerar quest: {e}")
            self.add_message("Sistema", f"❌ Erro ao gerar quest: {e}")
    
    def _generate_location_command(self, content_manager, command: str) -> None:
        """Gera descrição de localização usando Ollama"""
        try:
            # Parse command: /location [type]
            parts = command.split()
            location_type = parts[1] if len(parts) > 1 else "tavern"
            
            self.add_message("Sistema", f"🗺️ Gerando localização {location_type}...")
            
            location = content_manager.create_location_description(location_type=location_type)
            if location:
                self.add_message("Localização Gerada", location)
            else:
                self.add_message("Sistema", "❌ Falha ao gerar localização")
                
        except Exception as e:
            logger.error(f"Erro ao gerar localização: {e}")
            self.add_message("Sistema", f"❌ Erro ao gerar localização: {e}")
    
    def _generate_item_command(self, content_manager, command: str) -> None:
        """Gera item mágico usando Ollama"""
        try:
            # Parse command: /item [type]
            parts = command.split()
            item_type = parts[1] if len(parts) > 1 else "sword"
            
            self.add_message("Sistema", f"🗡️ Gerando item mágico {item_type}...")
            
            item = content_manager.create_magic_item(item_type=item_type)
            if item:
                self.add_message("Item Gerado", item)
            else:
                self.add_message("Sistema", "❌ Falha ao gerar item")
                
        except Exception as e:
            logger.error(f"Erro ao gerar item: {e}")
            self.add_message("Sistema", f"❌ Erro ao gerar item: {e}")
    
    def _generate_encounter_command(self, content_manager, command: str) -> None:
        """Gera encontro usando Ollama"""
        try:
            # Parse command: /encounter [difficulty] [environment]
            parts = command.split()
            difficulty = parts[1] if len(parts) > 1 else "medium"
            environment = parts[2] if len(parts) > 2 else "forest"
            
            self.add_message("Sistema", f"⚔️ Gerando encontro {difficulty} em {environment}...")
            
            encounter = content_manager.create_encounter(difficulty=difficulty, environment=environment)
            if encounter:
                self.add_message("Encontro Gerado", encounter)
            else:
                self.add_message("Sistema", "❌ Falha ao gerar encontro")
                
        except Exception as e:
            logger.error(f"Erro ao gerar encontro: {e}")
            self.add_message("Sistema", f"❌ Erro ao gerar encontro: {e}")
    
    def _generate_treasure_command(self, content_manager, command: str) -> None:
        """Gera tesouro usando Ollama"""
        try:
            # Parse command: /treasure [rarity]
            parts = command.split()
            rarity = parts[1] if len(parts) > 1 else "uncommon"
            
            self.add_message("Sistema", f"💎 Gerando tesouro {rarity}...")
            
            treasure = content_manager.create_treasure(rarity=rarity)
            if treasure:
                self.add_message("Tesouro Gerado", treasure)
            else:
                self.add_message("Sistema", "❌ Falha ao gerar tesouro")
                
        except Exception as e:
            logger.error(f"Erro ao gerar tesouro: {e}")
            self.add_message("Sistema", f"❌ Erro ao gerar tesouro: {e}")
    
    def _generate_puzzle_command(self, content_manager, command: str) -> None:
        """Gera puzzle usando Ollama"""
        try:
            # Parse command: /puzzle [theme]
            parts = command.split()
            theme = parts[1] if len(parts) > 1 else "ancient ruins"
            
            self.add_message("Sistema", f"🧩 Gerando puzzle {theme}...")
            
            puzzle = content_manager.create_puzzle(theme=theme)
            if puzzle:
                self.add_message("Puzzle Gerado", puzzle)
            else:
                self.add_message("Sistema", "❌ Falha ao gerar puzzle")
                
        except Exception as e:
            logger.error(f"Erro ao gerar puzzle: {e}")
            self.add_message("Sistema", f"❌ Erro ao gerar puzzle: {e}")
    
    def _generate_custom_content(self, content_manager, command: str) -> None:
        """Gera conteúdo customizado usando Ollama (versão rápida)"""
        try:
            # Parse command: /generate [prompt]
            prompt = command[10:] if len(command) > 10 else "Create a magical forest description"
            
            self.add_message("Sistema", f"🤖 Gerando conteúdo: {prompt}...")
            
            # Use quick generation for faster responses
            content = content_manager.generator.generate_quick_rpg_content(prompt, max_tokens=400)
            if content:
                self.add_message("Conteúdo Gerado", content)
            else:
                self.add_message("Sistema", "❌ Falha ao gerar conteúdo")
                
        except Exception as e:
            logger.error(f"Erro ao gerar conteúdo customizado: {e}")
            self.add_message("Sistema", f"❌ Erro ao gerar conteúdo: {e}")
    
    def _generate_quick_content(self, content_manager, command: str) -> None:
        """Gera conteúdo ultra-rápido usando Ollama com streaming"""
        try:
            # Parse command: /quick [prompt]
            prompt = command[7:] if len(command) > 7 else "Create a short description"
            
            # Check if optimized version with streaming is available
            if isinstance(content_manager, OptimizedRPGIAContentManager):
                # Use streaming for immediate feedback
                self._start_streaming_quick_content(content_manager, prompt)
            else:
                # Use regular generation
                self.add_message("Sistema", f"⚡ Gerando conteúdo rápido: {prompt}...")
                content = content_manager.generator.generate_quick_rpg_content(prompt, max_tokens=150, temperature=0.6)
                if content:
                    self.add_message("Conteúdo Rápido", content)
                else:
                    self.add_message("Sistema", "❌ Falha ao gerar conteúdo rápido")
                
        except Exception as e:
            logger.error(f"Erro ao gerar conteúdo rápido: {e}")
            self.add_message("Sistema", f"❌ Erro ao gerar conteúdo rápido: {e}")
    
    def _start_streaming_quick_content(self, content_manager, prompt: str) -> None:
        """Inicia streaming de conteúdo rápido de forma assíncrona"""
        # Add initial message
        self.add_message("Conteúdo Rápido", "")
        
        # Start streaming in background thread
        import threading
        thread = threading.Thread(
            target=self._run_streaming_quick_content_thread,
            args=(content_manager, prompt),
            daemon=True
        )
        thread.start()
    
    def _run_streaming_quick_content_thread(self, content_manager, prompt: str) -> None:
        """Executa streaming de conteúdo rápido em thread separada"""
        try:
            # Get streaming response
            full_response = ""
            first_chunk = True
            
            for chunk in content_manager.stream_generate(prompt):
                if first_chunk:
                    # Replace empty message with first chunk
                    self.call_after_refresh(self._update_last_message, "Conteúdo Rápido", chunk)
                    first_chunk = False
                else:
                    # Append to the last message
                    self.call_after_refresh(self._append_to_last_message, chunk)
                
                full_response += chunk
                
                # Small delay to allow UI to update
                import time
                time.sleep(0.05)  # Faster updates for better streaming
            
            # If no response was generated, show fallback
            if not full_response.strip():
                self.call_after_refresh(self._update_last_message, "Conteúdo Rápido", "❌ Falha ao gerar conteúdo")
                
        except Exception as e:
            logger.error(f"Erro ao gerar conteúdo rápido com streaming: {e}")
            self.call_after_refresh(self._update_last_message, "Conteúdo Rápido", "❌ Erro ao gerar conteúdo")
    
    def _generate_rpg_context(self, content_manager, command: str) -> None:
        """Gera contexto RPG completo usando Ollama (16k tokens)"""
        try:
            # Parse command: /context [theme] [setting]
            parts = command.split()
            theme = parts[1] if len(parts) > 1 else "fantasy"
            setting = parts[2] if len(parts) > 2 else "medieval kingdom"
            
            self.add_message("Sistema", f"🌍 Gerando contexto RPG {theme} em {setting} (16k tokens)...")
            
            # Create a comprehensive prompt for RPG context generation
            prompt = f"""
            Create a comprehensive RPG context for a {theme} adventure set in {setting}. 
            
            Include:
            1. A detailed world description with history and lore
            2. Current situation and main conflict/threat
            3. Starting location with vivid descriptions
            4. Key NPCs and organizations
            5. Multiple quest options and directions
            6. Atmosphere and mood details
            7. Hooks for player engagement
            
            Make it engaging, detailed, and provide multiple paths for players to explore.
            Format it like a professional RPG module introduction.
            """
            
            # Use the new comprehensive context method
            content = content_manager.create_comprehensive_context(theme, setting)
            
            if content:
                # Split long content into multiple messages if needed
                self._send_long_content("Contexto RPG Gerado", content)
            else:
                self.add_message("Sistema", "❌ Falha ao gerar contexto RPG")
                
        except Exception as e:
            logger.error(f"Erro ao gerar contexto RPG: {e}")
            self.add_message("Sistema", f"❌ Erro ao gerar contexto RPG: {e}")
    
    def _send_long_content(self, sender: str, content: str) -> None:
        """Envia conteúdo longo dividindo em múltiplas mensagens se necessário"""
        max_chars_per_message = 2000  # Limit per message to avoid UI issues
        
        if len(content) <= max_chars_per_message:
            self.add_message(sender, content)
        else:
            # Split content into paragraphs and send in chunks
            paragraphs = content.split('\n\n')
            current_chunk = ""
            
            for paragraph in paragraphs:
                if len(current_chunk) + len(paragraph) > max_chars_per_message:
                    if current_chunk:
                        self.add_message(sender, current_chunk.strip())
                    current_chunk = paragraph
                else:
                    current_chunk += "\n\n" + paragraph if current_chunk else paragraph
            
            # Send remaining content
            if current_chunk:
                self.add_message(sender, current_chunk.strip())
    
    def _show_help(self) -> None:
        """Mostra ajuda dos comandos especiais"""
        help_text = """
🎲 Comandos Especiais do RPGIA + Ollama (Otimizados para Velocidade):

⚡ COMANDOS RÁPIDOS (60s timeout):
/npc [role] [personality] - Gera NPC rapidamente
/quest [theme] [setting] - Gera quest hook rapidamente
/location [type] - Gera localização rapidamente
/item [type] - Gera item mágico rapidamente
/encounter [difficulty] [environment] - Gera encontro rapidamente
/treasure [rarity] - Gera tesouro rapidamente
/puzzle [theme] - Gera puzzle rapidamente
/quick [prompt] - Geração ultra-rápida (200 tokens)
/generate [prompt] - Geração rápida (600 tokens)

🌍 COMANDOS COMPLETOS (2min timeout):
/context [theme] [setting] - Gera contexto RPG completo (8k tokens)

Exemplos Rápidos:
/quick describe a tavern
/npc wizard mysterious
/quest mystery desert
/location castle
/item sword
/encounter medium forest
/treasure legendary
/puzzle temple

Exemplos Completos:
/context fantasy medieval kingdom
/context sci-fi space station
/generate Create a detailed dragon's lair

⚡ Otimizações de Velocidade:
- Timeouts reduzidos (30s vs 2min)
- Parâmetros otimizados (top_k, top_p, repeat_penalty)
- Prompts simplificados
- Token limits ajustados
- Headers otimizados

🌟 Comando Especial /context:
- Gera contexto RPG completo com 8k tokens
- Inclui mundo, história, NPCs, quests e atmosfera
- Formato profissional de módulo RPG
- Múltiplas opções de exploração
        """
        self.add_message("Sistema", help_text)
    
    def process_player_action(self, action: str) -> None:
        """Processa uma ação do jogador usando Ollama/Llama2 com streaming e continuidade de história"""
        # Atualizar estado da sessão
        self._update_session_state(action)
        
        # Obter session_id atual da aplicação
        session_id = getattr(self.app, 'current_session_id', None)
        
        # Tentar usar o Ollama para gerar resposta narrativa
        try:
            # Obter o gerenciador de conteúdo da aplicação
            app = self.app
            content_manager = None
            if hasattr(app, 'get_content_manager'):
                content_manager = app.get_content_manager()
            
            if content_manager:
                # Verificar se é versão enhanced com continuidade de história
                if hasattr(content_manager, 'create_narrative_streaming'):
                    # Usar streaming com continuidade de história
                    self._start_enhanced_streaming_narrative(content_manager, action, session_id)
                elif isinstance(content_manager, OptimizedRPGIAContentManager):
                    # Usar streaming para narrativa (feedback imediato)
                    self._start_streaming_narrative(content_manager, action)
                else:
                    # Usar versão original
                    narrative_response = self._generate_ollama_narrative(content_manager, action)
                    self.add_message("Narrativa (Llama2)", narrative_response)
                
                # Gerar sugestões usando Ollama
                suggestions = self._generate_ollama_suggestions(content_manager, action)
                if suggestions:
                    suggestion_text = "Sugestões: " + ", ".join(suggestions[:3])
                    self.add_message("Sistema", suggestion_text)
            else:
                # Fallback para sistema narrativo original
                self._fallback_narrative(action)
                
        except Exception as e:
            logger.warning(f"Erro no sistema Ollama: {e}")
            # Fallback para respostas simples
            self._fallback_narrative(action)
    
    def _generate_ollama_narrative(self, content_manager, action: str) -> str:
        """Gera narrativa usando Ollama/Llama2 (versão otimizada)"""
        try:
            # Use optimized content manager if available
            if isinstance(content_manager, OptimizedRPGIAContentManager):
                # Update context with current session state
                content_manager.update_context(
                    current_location=self.session_state['current_location'],
                    mood=self.session_state['mood'],
                    current_npcs=self.session_state['current_npcs']
                )
                return content_manager.create_narrative(action) or f"Você {action} e observa o resultado."
            else:
                # Fallback to original method
                prompt = f"Describe what happens when a D&D player {action} in a {self.session_state['current_location']}"
                response = content_manager.generator.generate_quick_rpg_content(prompt, max_tokens=200, temperature=0.7)
                return response or f"Você {action} e observa o resultado."
                
        except Exception as e:
            logger.error(f"Erro ao gerar narrativa com Ollama: {e}")
            return f"Você {action} e observa o resultado."
    
    def _start_streaming_narrative(self, content_manager, action: str) -> None:
        """Inicia streaming de narrativa de forma assíncrona"""
        # Add initial message
        self.add_message("Narrativa (Llama2)", "")
        
        # Start streaming in background thread
        import threading
        thread = threading.Thread(
            target=self._run_streaming_narrative_thread,
            args=(content_manager, action),
            daemon=True
        )
        thread.start()
    
    def _run_streaming_narrative_thread(self, content_manager, action: str) -> None:
        """Executa streaming de narrativa em thread separada"""
        try:
            # Update context with current session state
            content_manager.update_context(
                current_location=self.session_state['current_location'],
                mood=self.session_state['mood'],
                current_npcs=self.session_state['current_npcs']
            )
            
            # Create prompt for narrative
            prompt = f"Describe what happens when a D&D player {action}"
            
            # Get streaming response
            full_response = ""
            first_chunk = True
            
            for chunk in content_manager.stream_generate(prompt):
                if first_chunk:
                    # Replace empty message with first chunk
                    self.call_after_refresh(self._update_last_message, "Narrativa (Llama2)", chunk)
                    first_chunk = False
                else:
                    # Append to the last message
                    self.call_after_refresh(self._append_to_last_message, chunk)
                
                full_response += chunk
                
                # Small delay to allow UI to update
                import time
                time.sleep(0.05)  # Faster updates for better streaming
            
            # If no response was generated, show fallback
            if not full_response.strip():
                self.call_after_refresh(self._update_last_message, "Narrativa (Llama2)", f"Você {action} e observa o resultado.")
                
        except Exception as e:
            logger.error(f"Erro ao gerar narrativa com streaming: {e}")
            self.call_after_refresh(self._update_last_message, "Narrativa (Llama2)", f"Você {action} e observa o resultado.")
    
    def _start_enhanced_streaming_narrative(self, content_manager, action: str, session_id: str = None) -> None:
        """Inicia streaming de narrativa com continuidade de história"""
        # Add initial message
        self.add_message("Narrativa (Llama2)", "")
        
        # Start streaming in background thread
        import threading
        thread = threading.Thread(
            target=self._run_enhanced_streaming_narrative_thread,
            args=(content_manager, action, session_id),
            daemon=True
        )
        thread.start()
    
    def _run_enhanced_streaming_narrative_thread(self, content_manager, action: str, session_id: str = None) -> None:
        """Executa streaming de narrativa com continuidade de história em thread separada"""
        try:
            # Get streaming response with story continuity
            full_response = ""
            first_chunk = True
            
            for chunk in content_manager.create_narrative_streaming(action, session_id):
                if first_chunk:
                    # Replace empty message with first chunk
                    self.call_after_refresh(self._update_last_message, "Narrativa (Llama2)", chunk)
                    first_chunk = False
                else:
                    # Append to the last message
                    self.call_after_refresh(self._append_to_last_message, chunk)
                
                full_response += chunk
                
                # Small delay to allow UI to update
                import time
                time.sleep(0.05)  # Faster updates for better streaming
            
            # If no response was generated, show fallback
            if not full_response.strip():
                self.call_after_refresh(self._update_last_message, "Narrativa (Llama2)", f"Você {action} e observa o resultado.")
                
        except Exception as e:
            logger.error(f"Erro ao gerar narrativa com streaming enhanced: {e}")
            self.call_after_refresh(self._update_last_message, "Narrativa (Llama2)", f"Você {action} e observa o resultado.")
    
    def _update_last_message(self, sender: str, new_content: str) -> None:
        """Atualiza a última mensagem do chat"""
        try:
            # Find the last message in chat history
            if self.chat_history:
                self.chat_history[-1]['message'] = new_content
                self.chat_history[-1]['sender'] = sender
            
            # Update the display
            self.update_chat_display()
        except Exception as e:
            logger.error(f"Erro ao atualizar última mensagem: {e}")
    
    def _append_to_last_message(self, additional_content: str) -> None:
        """Adiciona conteúdo à última mensagem do chat"""
        try:
            # Find the last message in chat history
            if self.chat_history:
                self.chat_history[-1]['message'] += additional_content
            
            # Update the display
            self.update_chat_display()
        except Exception as e:
            logger.error(f"Erro ao adicionar à última mensagem: {e}")
    
    def _generate_ollama_suggestions(self, content_manager, action: str) -> list:
        """Gera sugestões de ações usando Ollama/Llama2 (versão rápida)"""
        try:
            prompt = f"Suggest 3 actions for a player who {action} in a {self.session_state['current_location']}. Return only action names separated by commas."
            
            # Use quick generation for faster responses
            response = content_manager.generator.generate_quick_rpg_content(prompt, max_tokens=80, temperature=0.6)
            
            if response:
                # Parse the response to extract suggestions
                suggestions = [s.strip() for s in response.split(',') if s.strip()]
                return suggestions[:3]  # Return max 3 suggestions
            else:
                return ["explorar", "conversar", "investigar"]
                
        except Exception as e:
            logger.error(f"Erro ao gerar sugestões com Ollama: {e}")
            return ["explorar", "conversar", "investigar"]
    
    def _fallback_narrative(self, action: str) -> None:
        """Sistema de fallback para narrativa quando Ollama não está disponível"""
        try:
            # Tentar usar o sistema narrativo original
            from narrative import generate_narrative, get_advanced_suggestions
            
            player_id = "player_001"
            narrative_response = generate_narrative(player_id, action)
            self.add_message("Narrativa", narrative_response)
            
            suggestions = get_advanced_suggestions(player_id)
            if suggestions:
                suggestion_text = "Sugestões: " + ", ".join(suggestions[:3])
                self.add_message("Sistema", suggestion_text)
                
        except Exception as e:
            logger.warning(f"Erro no sistema narrativo de fallback: {e}")
            # Fallback final para respostas simples
            fallback_responses = [
                f"Você {action} e observa o resultado.",
                f"Ao {action}, algo interessante acontece.",
                f"Você decide {action} e sente que fez a escolha certa.",
                f"Com determinação, você {action}."
            ]
            self.add_message("Narrativa", random.choice(fallback_responses))
            self.add_message("Sistema", "Sugestões: explorar, conversar, investigar")
    
    def _update_session_state(self, action: str) -> None:
        """Atualiza o estado da sessão baseado na ação"""
        action_lower = action.lower()
        
        # Adicionar ação ao histórico
        self.session_state['recent_actions'].append(action)
        if len(self.session_state['recent_actions']) > 10:
            self.session_state['recent_actions'].pop(0)
        
        # Atualizar local baseado na ação
        if any(word in action_lower for word in ["entrar", "ir para", "chegar"]):
            if "taverna" in action_lower:
                self.session_state['current_location'] = 'taverna'
                self.session_state['current_npcs'] = ['Gareth']
                self.session_state['mood'] = 'acolhedor'
            elif "cidade" in action_lower:
                self.session_state['current_location'] = 'cidade'
                self.session_state['current_npcs'] = ['Elena', 'Marcus']
                self.session_state['mood'] = 'agitado'
            elif "floresta" in action_lower:
                self.session_state['current_location'] = 'floresta'
                self.session_state['current_npcs'] = []
                self.session_state['mood'] = 'misterioso'
        
        # Atualizar humor baseado na ação
        if any(word in action_lower for word in ["atacar", "lutar", "combater"]):
            self.session_state['mood'] = 'tenso'
        elif any(word in action_lower for word in ["falar", "conversar", "olá", "oi"]):
            self.session_state['mood'] = 'acolhedor'
        
        # Incrementar contador
        self.session_state['action_counter'] += 1
    


    def on_key(self, event) -> None:
        """Manipula teclas especiais no chat"""
        if event.key == "up":
            # Scroll para cima
            self.scroll_up()
        elif event.key == "down":
            # Scroll para baixo
            self.scroll_down()
        elif event.key == "page_up":
            # Scroll uma página para cima
            self.scroll_page_up()
        elif event.key == "page_down":
            # Scroll uma página para baixo
            self.scroll_page_down()
    
    def scroll_up(self) -> None:
        """Rola o chat para cima"""
        try:
            chat_history = self.query_one("#chat-history")
            if hasattr(chat_history, 'scroll_up'):
                chat_history.scroll_up()
        except Exception:
            pass
    
    def scroll_down(self) -> None:
        """Rola o chat para baixo"""
        try:
            chat_history = self.query_one("#chat-history")
            if hasattr(chat_history, 'scroll_down'):
                chat_history.scroll_down()
        except Exception:
            pass
    
    def scroll_page_up(self) -> None:
        """Rola uma página para cima"""
        try:
            chat_history = self.query_one("#chat-history")
            if hasattr(chat_history, 'scroll_page_up'):
                chat_history.scroll_page_up()
        except Exception:
            pass
    
    def scroll_page_down(self) -> None:
        """Rola uma página para baixo"""
        try:
            chat_history = self.query_one("#chat-history")
            if hasattr(chat_history, 'scroll_page_down'):
                chat_history.scroll_page_down()
        except Exception:
            pass

    def add_sample_messages(self) -> None:
        """Adiciona mensagens de exemplo para testar o scroll"""
        sample_messages = [
            ("Narrativa", "Você observa os aventureiros ao seu redor. Alguns parecem experientes, outros são claramente novatos."),
            ("Narrativa", "Uma mesa próxima tem um grupo de mercenários discutindo uma missão perigosa."),
            ("Narrativa", "Você ouve fragmentos de conversa sobre ruínas antigas e tesouros perdidos."),
            ("Sistema", "Dica: Use as setas ↑↓ para navegar no histórico do chat."),
            ("Sistema", "Dica: Use Page Up/Page Down para rolar mais rapidamente."),
            ("Narrativa", "O taverneiro Gareth se aproxima da sua mesa com uma expressão amigável."),
            ("Gareth", "Bem-vindo, aventureiro! Que posso fazer por você hoje?"),
            ("Sistema", "Dica: Digite 'falar com gareth' para interagir com o NPC."),
            ("Narrativa", "O ambiente da taverna é acolhedor, com luzes suaves e música distante."),
            ("Narrativa", "Você sente que esta é uma boa base para suas aventuras."),
            ("Sistema", "Dica: Use 'inventário' para ver seus itens."),
            ("Sistema", "Dica: Use 'status' para ver suas estatísticas."),
            ("Narrativa", "Alguns clientes olham para você com curiosidade."),
            ("Narrativa", "Você percebe que há um quadro de missões na parede."),
            ("Sistema", "Dica: Digite 'ver missões' para ver as missões disponíveis.")
        ]
        
        for sender, message in sample_messages:
            self.add_message(sender, message)


class CombatPanel(Static):
    """
    Painel de combate para gerenciar batalhas
    """
    
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.combatants: List[Dict[str, Any]] = []
        self.in_combat = False
    
    def compose(self) -> ComposeResult:
        """Compoe o painel de combate"""
        with Container(id="combat-widget-container"):
            yield Label("Combate", classes="panel-title")
            
            with Container(id="combat-status"):
                yield Label("Status: ", id="combat-status-label")
            
            with Container(id="combatants-list"):
                yield DataTable(id="combatants-table")
            
            with Container(id="combat-actions"):
                yield Button("Iniciar Combate", id="start-combat")
                yield Button("Finalizar Combate", id="end-combat")
                yield Button("Rolar Iniciativa", id="roll-initiative")
    
    def on_mount(self) -> None:
        """Configura o painel quando montado"""
        self.setup_combat_table()
        self.update_combat_display()
    
    def setup_combat_table(self) -> None:
        """Configura a tabela de combatentes"""
        table = self.query_one("#combatants-table")
        table.add_columns("Nome", "HP", "AC", "Iniciativa", "Status")
    
    def update_combat_display(self) -> None:
        """Atualiza a exibição do combate"""
        status_label = self.query_one("#combat-status-label")
        table = self.query_one("#combatants-table")
        
        # Limpar tabela
        table.clear()
        
        if self.in_combat:
            status_label.update("Status: Em Combate")
            
            # Adicionar combatentes
            for combatant in self.combatants:
                table.add_row(
                    combatant["name"],
                    f"{combatant['current_hp']}/{combatant['max_hp']}",
                    str(combatant["ac"]),
                    str(combatant["initiative"]),
                    combatant["status"]
                )
        else:
            status_label.update("Status: Fora de Combate")
    
    def add_combatant(self, name: str, max_hp: int, ac: int, initiative: int = 0) -> None:
        """Adiciona um combatente"""
        combatant = {
            "name": name,
            "max_hp": max_hp,
            "current_hp": max_hp,
            "ac": ac,
            "initiative": initiative,
            "status": "Vivo"
        }
        self.combatants.append(combatant)
        self.update_combat_display()
    
    def start_combat(self) -> None:
        """Inicia o combate"""
        self.in_combat = True
        self.update_combat_display()
    
    def end_combat(self) -> None:
        """Finaliza o combate"""
        self.in_combat = False
        self.combatants.clear()
        self.update_combat_display()
    
    def roll_initiative(self) -> None:
        """Rola iniciativa para todos os combatentes"""
        import random
        
        for combatant in self.combatants:
            if combatant["initiative"] == 0:  # Só rola se não tiver iniciativa
                roll = random.randint(1, 20)
                combatant["initiative"] = roll
        
        # Ordenar por iniciativa (maior primeiro)
        self.combatants.sort(key=lambda x: x["initiative"], reverse=True)
        self.update_combat_display()
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Manipula pressionamento de botões"""
        if event.button.id == "start-combat":
            self.start_combat()
        elif event.button.id == "end-combat":
            self.end_combat()
        elif event.button.id == "roll-initiative":
            self.roll_initiative()
