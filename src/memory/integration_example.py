"""
Exemplo de integração do sistema de memória com a UI do RPGIA
Demonstra como conectar o sistema de memória aos widgets existentes
"""

import logging
from typing import Optional, Dict, Any
from memory import (
    save_chat, save_action, save_combat_state, save_narrative,
    save_inventory_change, save_character_status,
    fetch_chat_history, fetch_player_actions, fetch_character_status
)
import time

logger = logging.getLogger(__name__)

class MemoryIntegration:
    """Classe para integrar o sistema de memória com a UI"""
    
    def __init__(self, player_id: str, session_id: Optional[str] = None):
        """
        Inicializa a integração de memória
        
        Args:
            player_id: ID do jogador
            session_id: ID da sessão (opcional)
        """
        self.player_id = player_id
        self.session_id = session_id or f"session_{player_id}_{int(time.time())}"
        self.combat_id = None
    
    def integrate_with_chat_panel(self, chat_panel):
        """
        Integra o sistema de memória com o painel de chat
        
        Args:
            chat_panel: Instância do ChatPanel
        """
        # Sobrescrever método de adicionar mensagem
        original_add_message = chat_panel.add_message
        
        def enhanced_add_message(sender: str, message: str) -> None:
            """Versão melhorada que salva no banco"""
            # Chamar método original
            original_add_message(sender, message)
            
            # Salvar no banco se for interação com IA
            if sender.lower() in ['ia', 'sistema', 'narrativa']:
                try:
                    # Buscar última mensagem do jogador
                    chat_history = fetch_chat_history(self.player_id, last_n=1)
                    if chat_history:
                        last_player_message = chat_history[0]['message']
                        save_chat(
                            player_id=self.player_id,
                            message=last_player_message,
                            response=message,
                            session_id=self.session_id
                        )
                except Exception as e:
                    logger.warning(f"Erro ao salvar chat: {e}")
        
        # Substituir método
        chat_panel.add_message = enhanced_add_message
        
        # Sobrescrever método de processar ação
        original_process_action = chat_panel.process_player_action
        
        def enhanced_process_action(action: str) -> None:
            """Versão melhorada que salva ações"""
            # Chamar método original
            original_process_action(action)
            
            # Salvar ação no banco
            try:
                save_action(
                    player_id=self.player_id,
                    action=action,
                    session_id=self.session_id
                )
            except Exception as e:
                logger.warning(f"Erro ao salvar ação: {e}")
        
        # Substituir método
        chat_panel.process_player_action = enhanced_process_action
    
    def integrate_with_character_panel(self, character_panel):
        """
        Integra o sistema de memória com o painel de personagem
        
        Args:
            character_panel: Instância do CharacterPanel
        """
        # Sobrescrever método de atualizar personagem
        original_update_character = character_panel.update_character_display
        
        def enhanced_update_character() -> None:
            """Versão melhorada que salva status"""
            # Chamar método original
            original_update_character()
            
            # Salvar status do personagem
            if character_panel.character:
                try:
                    character_data = {
                        'name': character_panel.character.name,
                        'race': character_panel.character.race,
                        'class': character_panel.character.character_class,
                        'level': character_panel.character.level,
                        'hp': character_panel.character.stats.hp,
                        'max_hp': character_panel.character.stats.max_hp,
                        'mana': character_panel.character.stats.mana,
                        'max_mana': character_panel.character.stats.max_mana,
                        'strength': character_panel.character.stats.strength,
                        'dexterity': character_panel.character.stats.dexterity,
                        'constitution': character_panel.character.stats.constitution,
                        'intelligence': character_panel.character.stats.intelligence,
                        'wisdom': character_panel.character.stats.wisdom,
                        'charisma': character_panel.character.stats.charisma
                    }
                    
                    save_character_status(
                        player_id=self.player_id,
                        character_data=character_data,
                        session_id=self.session_id
                    )
                except Exception as e:
                    logger.warning(f"Erro ao salvar status do personagem: {e}")
        
        # Substituir método
        character_panel.update_character_display = enhanced_update_character
    
    def integrate_with_inventory_panel(self, inventory_panel):
        """
        Integra o sistema de memória com o painel de inventário
        
        Args:
            inventory_panel: Instância do InventoryPanel
        """
        # Sobrescrever método de adicionar item
        original_add_item = inventory_panel.add_item
        
        def enhanced_add_item(item_name: str, quantity: int = 1) -> None:
            """Versão melhorada que salva mudanças"""
            # Chamar método original
            original_add_item(item_name, quantity)
            
            # Salvar mudança no banco
            try:
                save_inventory_change(
                    player_id=self.player_id,
                    item_name=item_name,
                    change_type='add',
                    quantity=quantity,
                    session_id=self.session_id
                )
            except Exception as e:
                logger.warning(f"Erro ao salvar mudança de inventário: {e}")
        
        # Substituir método
        inventory_panel.add_item = enhanced_add_item
        
        # Sobrescrever método de usar item
        original_use_item = inventory_panel.use_item
        
        def enhanced_use_item(item_name: str, quantity: int = 1) -> bool:
            """Versão melhorada que salva uso"""
            # Chamar método original
            success = original_use_item(item_name, quantity)
            
            # Salvar uso no banco se bem-sucedido
            if success:
                try:
                    save_inventory_change(
                        player_id=self.player_id,
                        item_name=item_name,
                        change_type='use',
                        quantity=quantity,
                        session_id=self.session_id
                    )
                except Exception as e:
                    logger.warning(f"Erro ao salvar uso de item: {e}")
            
            return success
        
        # Substituir método
        inventory_panel.use_item = enhanced_use_item
    
    def integrate_with_combat_panel(self, combat_panel):
        """
        Integra o sistema de memória com o painel de combate
        
        Args:
            combat_panel: Instância do CombatPanel
        """
        # Gerar ID único para o combate
        self.combat_id = f"combat_{self.player_id}_{int(time.time())}"
        
        # Sobrescrever método de iniciar combate
        original_start_combat = combat_panel.start_combat
        
        def enhanced_start_combat(monster_name: str, monster_hp: int) -> None:
            """Versão melhorada que salva estado inicial"""
            # Chamar método original
            original_start_combat(monster_name, monster_hp)
            
            # Salvar estado inicial do combate
            try:
                monster_status = {
                    'name': monster_name,
                    'hp': monster_hp,
                    'max_hp': monster_hp,
                    'status': 'normal'
                }
                
                player_status = {
                    'hp': combat_panel.player_hp,
                    'max_hp': combat_panel.player_max_hp,
                    'mana': combat_panel.player_mana,
                    'max_mana': combat_panel.player_max_mana,
                    'status': 'normal'
                }
                
                save_combat_state(
                    combat_id=self.combat_id,
                    monster_status=monster_status,
                    player_status=player_status,
                    session_id=self.session_id
                )
            except Exception as e:
                logger.warning(f"Erro ao salvar estado de combate: {e}")
        
        # Substituir método
        combat_panel.start_combat = enhanced_start_combat
        
        # Sobrescrever método de atacar
        original_attack = combat_panel.attack
        
        def enhanced_attack() -> None:
            """Versão melhorada que salva ataques"""
            # Chamar método original
            original_attack()
            
            # Salvar ação de ataque
            try:
                save_action(
                    player_id=self.player_id,
                    action="Ataque",
                    outcome=f"Dano: {combat_panel.last_damage}, Monstro HP: {combat_panel.monster_hp}",
                    session_id=self.session_id
                )
                
                # Salvar estado atual do combate
                if self.combat_id:
                    monster_status = {
                        'name': combat_panel.monster_name,
                        'hp': combat_panel.monster_hp,
                        'max_hp': combat_panel.monster_max_hp,
                        'status': 'ferido' if combat_panel.monster_hp < combat_panel.monster_max_hp else 'normal'
                    }
                    
                    player_status = {
                        'hp': combat_panel.player_hp,
                        'max_hp': combat_panel.player_max_hp,
                        'mana': combat_panel.player_mana,
                        'max_mana': combat_panel.player_max_mana,
                        'status': 'normal'
                    }
                    
                    save_combat_state(
                        combat_id=self.combat_id,
                        monster_status=monster_status,
                        player_status=player_status,
                        session_id=self.session_id
                    )
            except Exception as e:
                logger.warning(f"Erro ao salvar ataque: {e}")
        
        # Substituir método
        combat_panel.attack = enhanced_attack
    
    def load_context_for_ai(self, last_n_chat: int = 10, last_n_actions: int = 5) -> Dict[str, Any]:
        """
        Carrega contexto do banco para fornecer à IA
        
        Args:
            last_n_chat: Número de mensagens de chat para carregar
            last_n_actions: Número de ações para carregar
            
        Returns:
            Dict com contexto carregado
        """
        context = {
            'chat_history': [],
            'recent_actions': [],
            'character_status': None
        }
        
        try:
            # Carregar histórico de chat
            chat_history = fetch_chat_history(self.player_id, last_n=last_n_chat)
            context['chat_history'] = chat_history
            
            # Carregar ações recentes
            actions = fetch_player_actions(self.player_id, last_n=last_n_actions)
            context['recent_actions'] = actions
            
            # Carregar status atual do personagem
            character_status = fetch_character_status(self.player_id, last_n=1)
            if character_status:
                context['character_status'] = character_status[0]
                
        except Exception as e:
            logger.error(f"Erro ao carregar contexto: {e}")
        
        return context
    
    def save_narrative_response(self, content: str, narrative_type: str = "geral", context: Optional[Dict] = None):
        """
        Salva uma narrativa gerada pela IA
        
        Args:
            content: Conteúdo da narrativa
            narrative_type: Tipo da narrativa
            context: Contexto adicional
        """
        try:
            save_narrative(
                player_id=self.player_id,
                content=content,
                narrative_type=narrative_type,
                context=context,
                session_id=self.session_id
            )
        except Exception as e:
            logger.warning(f"Erro ao salvar narrativa: {e}")

# Exemplo de uso
def setup_memory_integration(app, player_id: str):
    """
    Configura a integração de memória para toda a aplicação
    
    Args:
        app: Instância da aplicação Textual
        player_id: ID do jogador
    """
    # Criar instância de integração
    memory_integration = MemoryIntegration(player_id)
    
    # Integrar com painéis existentes
    try:
        # Buscar painéis na aplicação
        chat_panel = app.query_one("#chat-panel", ChatPanel)
        character_panel = app.query_one("#character-panel", CharacterPanel)
        inventory_panel = app.query_one("#inventory-panel", InventoryPanel)
        combat_panel = app.query_one("#combat-panel", CombatPanel)
        
        # Aplicar integrações
        memory_integration.integrate_with_chat_panel(chat_panel)
        memory_integration.integrate_with_character_panel(character_panel)
        memory_integration.integrate_with_inventory_panel(inventory_panel)
        memory_integration.integrate_with_combat_panel(combat_panel)
        
        logger.info("Integração de memória configurada com sucesso")
        return memory_integration
        
    except Exception as e:
        logger.error(f"Erro ao configurar integração de memória: {e}")
        return None

# Exemplo de uso em uma função de IA
def generate_ai_response_with_context(player_id: str, user_message: str) -> str:
    """
    Gera resposta da IA usando contexto do banco de dados
    
    Args:
        player_id: ID do jogador
        user_message: Mensagem do usuário
        
    Returns:
        Resposta da IA
    """
    # Carregar contexto
    memory_integration = MemoryIntegration(player_id)
    context = memory_integration.load_context_for_ai()
    
    # Construir prompt com contexto
    prompt = f"""
    Contexto do jogador:
    - Histórico de chat: {len(context['chat_history'])} mensagens
    - Ações recentes: {len(context['recent_actions'])} ações
    - Status do personagem: {context['character_status'] is not None}
    
    Últimas mensagens:
    {chr(10).join([f"- {chat['message']}" for chat in context['chat_history'][-3:]])}
    
    Ações recentes:
    {chr(10).join([f"- {action['action']}" for action in context['recent_actions'][-3:]])}
    
    Mensagem atual: {user_message}
    
    Responda de forma contextualizada considerando o histórico do jogador.
    """
    
    # Aqui você chamaria sua IA (GPT-OSS)
    # response = call_gpt_oss(prompt)
    response = f"Resposta contextualizada para: {user_message}"
    
    # Salvar narrativa
    memory_integration.save_narrative_response(response, "resposta_ia")
    
    return response

