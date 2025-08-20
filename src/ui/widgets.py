"""
Widgets (componentes) da interface gráfica do RPGIA
"""
import sys
from pathlib import Path

# Adicionar o diretório src ao path para importar módulos
sys.path.insert(0, str(Path(__file__).parent.parent))

from textual.app import ComposeResult
from textual.containers import Container, Horizontal, Vertical, ScrollableContainer
from textual.widgets import Static, DataTable, Input, Button, Label, ProgressBar
from textual.reactive import reactive
from textual import events
from typing import Optional, List, Dict, Any
import logging

from character import Character, CharacterStats, CharacterCombat
from narrative import create_narrative_response, get_narrative_suggestions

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
    
    def compose(self) -> ComposeResult:
        """Compoe o painel de chat"""
        with Container(id="chat-widget-container"):
            yield Label("Chat & Narrativa", classes="panel-title")
            
            with ScrollableContainer(id="chat-history"):
                yield Static("", id="chat-display")
            
            with Container(id="chat-input"):
                yield Input(placeholder="Digite sua ação...", id="chat-input-field")
                yield Button("Enviar", id="send-button")
    
    def on_mount(self) -> None:
        """Configura o chat quando montado"""
        self.add_message("Sistema", "Bem-vindo ao RPGIA! Digite suas ações no campo abaixo.")
        self.add_message("Sistema", "Use F1, F2, F3 para navegar entre as telas.")
        self.add_message("Sistema", "Digite comandos como 'explorar', 'atacar', 'inventário' para interagir.")
        self.add_message("Narrativa", "Você está em uma taverna movimentada. O ar está cheio do aroma de cerveja e comida.")
        self.add_message("Narrativa", "Vários aventureiros conversam animadamente em mesas próximas.")
        self.add_message("Narrativa", "O taverneiro Gareth observa você com interesse.")
        
        # Adicionar mais mensagens para testar o scroll
        self.add_sample_messages()
    
    def add_message(self, sender: str, message: str) -> None:
        """Adiciona uma mensagem ao histórico"""
        self.chat_history.append({"sender": sender, "message": message})
        self.update_chat_display()
    
    def update_chat_display(self) -> None:
        """Atualiza a exibição do chat"""
        chat_display = self.query_one("#chat-display")
        
        # Mostrar todas as mensagens (não apenas as últimas 20)
        display_text = ""
        for msg in self.chat_history:
            display_text += f"[bold]{msg['sender']}:[/bold] {msg['message']}\n"
        
        chat_display.update(display_text)
        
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
    
    def send_message(self) -> None:
        """Envia a mensagem do jogador"""
        input_field = self.query_one("#chat-input-field")
        message = input_field.value.strip()
        
        if message:
            self.add_message("Jogador", message)
            input_field.value = ""
            
            # Aqui você pode adicionar lógica para processar a ação do jogador
            # Por exemplo, chamar o módulo de narrativa ou sistema de dados
            self.process_player_action(message)
    
    def process_player_action(self, action: str) -> None:
        """Processa uma ação do jogador"""
        # Usar o sistema narrativo para gerar resposta
        try:
            # Gerar resposta narrativa baseada na ação
            narrative_response = create_narrative_response(action, "jogador em aventura")
            self.add_message("Narrativa", narrative_response)
            
            # Adicionar sugestões de ações
            suggestions = get_narrative_suggestions(action)
            if suggestions:
                suggestion_text = "Sugestões: " + ", ".join(suggestions[:3])
                self.add_message("Sistema", suggestion_text)
                
        except Exception as e:
            # Fallback para respostas simples se o sistema narrativo falhar
            logger.warning(f"Erro no sistema narrativo: {e}")
            import random
            responses = [
                "Você avança cuidadosamente pela floresta...",
                "O ar está pesado com a presença de magia...",
                "Você sente que algo está observando você...",
                "Uma brisa fresca sopra entre as árvores...",
                "O som de passos distantes ecoa na escuridão..."
            ]
            
            response = random.choice(responses)
            self.add_message("Narrativa", response)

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
