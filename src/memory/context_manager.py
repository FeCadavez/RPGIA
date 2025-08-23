"""
Gerenciador de Contexto para RPGIA
Mantém e consulta o contexto atual do jogo usando a base de dados como memória persistente
"""

import json
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass
from pathlib import Path

logger = logging.getLogger(__name__)

@dataclass
class GameContext:
    """Estrutura de dados para o contexto atual do jogo"""
    player_id: str
    current_location: str
    available_npcs: List[Dict[str, Any]]
    nearby_objects: List[str]
    recent_actions: List[Dict[str, Any]]
    last_narrative: Optional[str]
    session_mood: str
    time_of_day: str
    weather: str
    player_status: Dict[str, Any]
    inventory_changes: List[Dict[str, Any]]
    combat_state: Optional[Dict[str, Any]]


class ContextManager:
    """
    Gerenciador que mantém o contexto atual do jogo consultando a base de dados
    """
    
    def __init__(self, db_handler=None):
        self.db_handler = db_handler
        self.context_cache = {}
        self.npc_database = self._load_npc_database()
        
    def _load_npc_database(self) -> Dict[str, List[Dict[str, Any]]]:
        """Carrega banco de NPCs por localização"""
        npc_file = Path("data/npc_database.json")
        if npc_file.exists():
            try:
                with open(npc_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.warning(f"Erro ao carregar NPC database: {e}")
        
        # NPCs padrão por localização
        return {
            "taverna": [
                {"name": "Gareth", "role": "taverneiro", "personality": "amigável", "dialogue_style": "casual"},
                {"name": "Elena", "role": "barda", "personality": "carismática", "dialogue_style": "artística"},
                {"name": "Marcus", "role": "mercenário", "personality": "reservado", "dialogue_style": "direto"}
            ],
            "cidade": [
                {"name": "Thorin", "role": "guarda", "personality": "vigilante", "dialogue_style": "formal"},
                {"name": "Lyra", "role": "comerciante", "personality": "persuasiva", "dialogue_style": "negociante"},
                {"name": "Kael", "role": "ferreiro", "personality": "trabalhador", "dialogue_style": "prático"}
            ],
            "mercado": [
                {"name": "Sara", "role": "vendedora", "personality": "energética", "dialogue_style": "persuasiva"},
                {"name": "Duncan", "role": "mercador", "personality": "astuto", "dialogue_style": "negociante"}
            ],
            "biblioteca": [
                {"name": "Isabella", "role": "bibliotecária", "personality": "erudita", "dialogue_style": "formal"},
                {"name": "Ragnar", "role": "sábio", "personality": "misterioso", "dialogue_style": "enigmático"}
            ],
            "templo": [
                {"name": "Mira", "role": "sacerdotisa", "personality": "piedosa", "dialogue_style": "solenne"},
                {"name": "Aldric", "role": "paladino", "personality": "honroso", "dialogue_style": "nobre"}
            ],
            "floresta": [
                {"name": "Fiona", "role": "druida", "personality": "natural", "dialogue_style": "poético"},
                {"name": "Grimm", "role": "caçador", "personality": "silencioso", "dialogue_style": "direto"}
            ],
            "masmorra": [
                {"name": "Aria", "role": "exploradora", "personality": "corajosa", "dialogue_style": "determinada"}
            ]
        }
    
    def get_current_context(self, player_id: str, force_refresh: bool = False) -> GameContext:
        """
        Obtém o contexto atual completo do jogo para um jogador
        
        Args:
            player_id: ID do jogador
            force_refresh: Força atualização do cache
            
        Returns:
            GameContext com todas as informações atuais
        """
        cache_key = f"context_{player_id}"
        
        if not force_refresh and cache_key in self.context_cache:
            return self.context_cache[cache_key]
        
        try:
            # Consultar base de dados para informações atuais
            current_location = self._get_current_location(player_id)
            available_npcs = self._get_available_npcs(current_location)
            nearby_objects = self._get_nearby_objects(current_location)
            recent_actions = self._get_recent_actions(player_id, limit=5)
            last_narrative = self._get_last_narrative(player_id)
            session_mood = self._determine_session_mood(recent_actions)
            time_of_day = self._get_time_of_day()
            weather = self._get_weather()
            player_status = self._get_player_status(player_id)
            inventory_changes = self._get_recent_inventory_changes(player_id, limit=3)
            combat_state = self._get_combat_state(player_id)
            
            context = GameContext(
                player_id=player_id,
                current_location=current_location,
                available_npcs=available_npcs,
                nearby_objects=nearby_objects,
                recent_actions=recent_actions,
                last_narrative=last_narrative,
                session_mood=session_mood,
                time_of_day=time_of_day,
                weather=weather,
                player_status=player_status,
                inventory_changes=inventory_changes,
                combat_state=combat_state
            )
            
            # Cache do contexto
            self.context_cache[cache_key] = context
            return context
            
        except Exception as e:
            logger.error(f"Erro ao obter contexto: {e}")
            # Retornar contexto padrão em caso de erro
            return self._get_default_context(player_id)
    
    def _get_current_location(self, player_id: str) -> str:
        """Obtém a localização atual do jogador"""
        try:
            if self.db_handler:
                # Consultar última ação de movimento
                recent_actions = self.db_handler.fetch_player_actions(player_id, limit=10)
                for action in recent_actions:
                    action_text = action.get('action', '').lower()
                    if any(word in action_text for word in ['ir para', 'entrar', 'chegar', 'mover']):
                        # Extrair localização da ação
                        if 'taverna' in action_text:
                            return 'taverna'
                        elif 'cidade' in action_text:
                            return 'cidade'
                        elif 'mercado' in action_text:
                            return 'mercado'
                        elif 'biblioteca' in action_text:
                            return 'biblioteca'
                        elif 'templo' in action_text:
                            return 'templo'
                        elif 'floresta' in action_text:
                            return 'floresta'
                        elif 'masmorra' in action_text:
                            return 'masmorra'
            
            # Padrão baseado no histórico de chat
            return self._infer_location_from_chat(player_id)
            
        except Exception as e:
            logger.warning(f"Erro ao obter localização: {e}")
            return 'taverna'  # Localização padrão
    
    def _infer_location_from_chat(self, player_id: str) -> str:
        """Infere localização baseada no histórico de chat"""
        try:
            if self.db_handler:
                chat_history = self.db_handler.fetch_chat_history(player_id, last_n=20)
                for msg in chat_history:
                    message = msg.get('message', '').lower()
                    if 'taverna' in message or 'gareth' in message:
                        return 'taverna'
                    elif 'cidade' in message or 'ruas' in message:
                        return 'cidade'
                    elif 'mercado' in message or 'comprar' in message:
                        return 'mercado'
                    elif 'biblioteca' in message or 'livros' in message:
                        return 'biblioteca'
                    elif 'templo' in message or 'deus' in message:
                        return 'templo'
                    elif 'floresta' in message or 'árvores' in message:
                        return 'floresta'
                    elif 'masmorra' in message or 'caverna' in message:
                        return 'masmorra'
        except Exception as e:
            logger.warning(f"Erro ao inferir localização: {e}")
        
        return 'taverna'
    
    def _get_available_npcs(self, location: str) -> List[Dict[str, Any]]:
        """Obtém NPCs disponíveis na localização atual"""
        npcs = self.npc_database.get(location, [])
        
        # Adicionar NPCs dinâmicos baseados no contexto
        if location == 'taverna':
            npcs.extend([
                {"name": "Bran", "role": "cozinheiro", "personality": "alegre", "dialogue_style": "casual"},
                {"name": "Luna", "role": "servente", "personality": "tímida", "dialogue_style": "reservada"}
            ])
        elif location == 'cidade':
            npcs.extend([
                {"name": "Zara", "role": "curandeira", "personality": "cuidadosa", "dialogue_style": "médico"},
                {"name": "Finn", "role": "mensageiro", "personality": "apressado", "dialogue_style": "breve"}
            ])
        
        return npcs
    
    def _get_nearby_objects(self, location: str) -> List[str]:
        """Obtém objetos próximos na localização"""
        objects_by_location = {
            'taverna': ['mesas', 'cadeiras', 'lareira', 'bar', 'quadro de missões', 'tochas'],
            'cidade': ['casas', 'ruas', 'fontes', 'estátuas', 'lojas', 'guarda'],
            'mercado': ['barracas', 'mercadorias', 'balanças', 'moedas', 'carroças'],
            'biblioteca': ['livros', 'estantes', 'mesas de estudo', 'velas', 'mapas'],
            'templo': ['altar', 'velas', 'estátuas sagradas', 'incenso', 'bancos'],
            'floresta': ['árvores', 'rochas', 'riacho', 'caminhos', 'cogumelos'],
            'masmorra': ['corredores', 'portas', 'tochas', 'esqueletos', 'tesouros']
        }
        
        return objects_by_location.get(location, [])
    
    def _get_recent_actions(self, player_id: str, limit: int = 5) -> List[Dict[str, Any]]:
        """Obtém ações recentes do jogador"""
        try:
            if self.db_handler:
                return self.db_handler.fetch_player_actions(player_id, limit=limit)
        except Exception as e:
            logger.warning(f"Erro ao obter ações recentes: {e}")
        
        return []
    
    def _get_last_narrative(self, player_id: str) -> Optional[str]:
        """Obtém a última narrativa gerada"""
        try:
            if self.db_handler:
                chat_history = self.db_handler.fetch_chat_history(player_id, last_n=10)
                for msg in chat_history:
                    if msg.get('sender') == 'Narrativa':
                        return msg.get('message')
        except Exception as e:
            logger.warning(f"Erro ao obter última narrativa: {e}")
        
        return None
    
    def _determine_session_mood(self, recent_actions: List[Dict[str, Any]]) -> str:
        """Determina o humor da sessão baseado nas ações recentes"""
        if not recent_actions:
            return 'neutro'
        
        # Analisar ações para determinar humor
        action_texts = [action.get('action', '').lower() for action in recent_actions]
        
        # Palavras-chave para diferentes humores
        aggressive_words = ['atacar', 'lutar', 'matar', 'destruir']
        peaceful_words = ['conversar', 'negociar', 'curar', 'ajudar']
        exploratory_words = ['explorar', 'investigar', 'procurar', 'examinar']
        
        aggressive_count = sum(1 for text in action_texts 
                             for word in aggressive_words if word in text)
        peaceful_count = sum(1 for text in action_texts 
                           for word in peaceful_words if word in text)
        exploratory_count = sum(1 for text in action_texts 
                              for word in exploratory_words if word in text)
        
        if aggressive_count > peaceful_count and aggressive_count > exploratory_count:
            return 'tenso'
        elif peaceful_count > aggressive_count:
            return 'acolhedor'
        elif exploratory_count > aggressive_count:
            return 'curioso'
        else:
            return 'neutro'
    
    def _get_time_of_day(self) -> str:
        """Obtém a hora do dia atual"""
        hour = datetime.now().hour
        if 6 <= hour < 12:
            return 'manhã'
        elif 12 <= hour < 18:
            return 'tarde'
        elif 18 <= hour < 22:
            return 'noite'
        else:
            return 'madrugada'
    
    def _get_weather(self) -> str:
        """Obtém o clima atual (simulado)"""
        import random
        weathers = ['ensolarado', 'nublado', 'chuvoso', 'ventoso', 'neblina']
        return random.choice(weathers)
    
    def _get_player_status(self, player_id: str) -> Dict[str, Any]:
        """Obtém o status atual do jogador"""
        try:
            if self.db_handler:
                return self.db_handler.fetch_character_status(player_id)
        except Exception as e:
            logger.warning(f"Erro ao obter status do jogador: {e}")
        
        return {
            'hp': 100,
            'mana': 50,
            'level': 1,
            'experience': 0,
            'gold': 10
        }
    
    def _get_recent_inventory_changes(self, player_id: str, limit: int = 3) -> List[Dict[str, Any]]:
        """Obtém mudanças recentes no inventário"""
        try:
            if self.db_handler:
                return self.db_handler.fetch_inventory_history(player_id, limit=limit)
        except Exception as e:
            logger.warning(f"Erro ao obter histórico de inventário: {e}")
        
        return []
    
    def _get_combat_state(self, player_id: str) -> Optional[Dict[str, Any]]:
        """Obtém o estado atual de combate"""
        try:
            if self.db_handler:
                combat_history = self.db_handler.fetch_combat_history(player_id, limit=1)
                if combat_history:
                    return combat_history[0]
        except Exception as e:
            logger.warning(f"Erro ao obter estado de combate: {e}")
        
        return None
    
    def _get_default_context(self, player_id: str) -> GameContext:
        """Retorna contexto padrão em caso de erro"""
        return GameContext(
            player_id=player_id,
            current_location='taverna',
            available_npcs=self._get_available_npcs('taverna'),
            nearby_objects=self._get_nearby_objects('taverna'),
            recent_actions=[],
            last_narrative=None,
            session_mood='neutro',
            time_of_day=self._get_time_of_day(),
            weather=self._get_weather(),
            player_status={'hp': 100, 'mana': 50, 'level': 1},
            inventory_changes=[],
            combat_state=None
        )
    
    def update_context_after_action(self, player_id: str, action: str, outcome: str) -> None:
        """Atualiza o contexto após uma ação do jogador"""
        # Invalidar cache para forçar atualização
        cache_key = f"context_{player_id}"
        if cache_key in self.context_cache:
            del self.context_cache[cache_key]
        
        # Salvar ação na base de dados
        try:
            if self.db_handler:
                self.db_handler.save_action(player_id, action, outcome)
        except Exception as e:
            logger.warning(f"Erro ao salvar ação: {e}")
    
    def get_suggested_actions(self, context: GameContext) -> List[str]:
        """Gera sugestões de ações baseadas no contexto atual"""
        suggestions = []
        
        # Sugestões baseadas na localização
        location_suggestions = {
            'taverna': [
                'falar com gareth',
                'pedir uma bebida',
                'ver o quadro de missões',
                'conversar com outros clientes',
                'descansar'
            ],
            'cidade': [
                'explorar as ruas',
                'visitar o mercado',
                'ir ao templo',
                'procurar a guarda',
                'entrar em uma loja'
            ],
            'mercado': [
                'comprar itens',
                'negociar preços',
                'procurar mercadorias raras',
                'falar com mercadores',
                'observar o movimento'
            ],
            'biblioteca': [
                'procurar livros',
                'falar com isabella',
                'estudar magias',
                'consultar mapas',
                'procurar conhecimento'
            ],
            'templo': [
                'rezar',
                'falar com mira',
                'receber bênção',
                'fazer doação',
                'procurar cura'
            ],
            'floresta': [
                'explorar a floresta',
                'procurar recursos',
                'caçar',
                'falar com fiona',
                'investigar ruídos'
            ],
            'masmorra': [
                'explorar corredores',
                'procurar tesouros',
                'investigar portas',
                'procurar saída',
                'preparar para combate'
            ]
        }
        
        suggestions.extend(location_suggestions.get(context.current_location, []))
        
        # Sugestões baseadas no humor da sessão
        if context.session_mood == 'tenso':
            suggestions.extend(['preparar defesa', 'procurar ajuda', 'recuar'])
        elif context.session_mood == 'acolhedor':
            suggestions.extend(['fazer amizade', 'compartilhar histórias', 'oferecer ajuda'])
        elif context.session_mood == 'curioso':
            suggestions.extend(['investigar mais', 'fazer perguntas', 'explorar detalhes'])
        
        # Sugestões baseadas em NPCs disponíveis
        for npc in context.available_npcs[:3]:  # Limitar a 3 NPCs
            suggestions.append(f'falar com {npc["name"].lower()}')
        
        # Sugestões baseadas em objetos próximos
        for obj in context.nearby_objects[:3]:  # Limitar a 3 objetos
            suggestions.append(f'examinar {obj}')
        
        return list(set(suggestions))  # Remover duplicatas
    
    def create_dynamic_npc(self, location: str, role: str = None) -> Dict[str, Any]:
        """Cria um NPC dinâmico para a localização"""
        import random
        
        # Nomes dinâmicos por localização
        name_pools = {
            'taverna': ['Bran', 'Luna', 'Jake', 'Maya', 'Tom'],
            'cidade': ['Zara', 'Finn', 'Nora', 'Leo', 'Iris'],
            'mercado': ['Sam', 'Lia', 'Max', 'Eva', 'Dan'],
            'biblioteca': ['Alex', 'Sage', 'Quinn', 'River', 'Sky'],
            'templo': ['Hope', 'Faith', 'Grace', 'Mercy', 'Peace'],
            'floresta': ['Leaf', 'Storm', 'Wolf', 'Hawk', 'Bear'],
            'masmorra': ['Shadow', 'Echo', 'Void', 'Dark', 'Night']
        }
        
        # Personalidades dinâmicas
        personalities = ['amigável', 'reservado', 'curioso', 'sábio', 'energético', 'misterioso']
        dialogue_styles = ['casual', 'formal', 'poético', 'direto', 'enigmático', 'persuasivo']
        
        # Escolher nome não usado
        available_names = name_pools.get(location, ['NPC'])
        used_names = [npc['name'] for npc in self.npc_database.get(location, [])]
        available_names = [name for name in available_names if name not in used_names]
        
        if not available_names:
            available_names = ['Viajante', 'Mercador', 'Aventureiro']
        
        name = random.choice(available_names)
        
        # Determinar papel baseado na localização se não especificado
        if not role:
            role_pools = {
                'taverna': ['cliente', 'cozinheiro', 'servente', 'músico'],
                'cidade': ['cidadão', 'guarda', 'artesão', 'mensageiro'],
                'mercado': ['vendedor', 'comprador', 'mercador', 'artesão'],
                'biblioteca': ['estudioso', 'bibliotecário', 'pesquisador', 'sábio'],
                'templo': ['devoto', 'sacerdote', 'peregrino', 'acólito'],
                'floresta': ['caçador', 'druida', 'explorador', 'ermitão'],
                'masmorra': ['explorador', 'prisioneiro', 'guardião', 'aventureiro']
            }
            roles = role_pools.get(location, ['viajante'])
            role = random.choice(roles)
        
        npc = {
            'name': name,
            'role': role,
            'personality': random.choice(personalities),
            'dialogue_style': random.choice(dialogue_styles),
            'created_at': datetime.now().isoformat(),
            'dynamic': True
        }
        
        # Adicionar à base de dados local
        if location not in self.npc_database:
            self.npc_database[location] = []
        self.npc_database[location].append(npc)
        
        # Salvar na base de dados persistente
        try:
            if self.db_handler:
                self.db_handler.save_npc(location, npc)
        except Exception as e:
            logger.warning(f"Erro ao salvar NPC dinâmico: {e}")
        
        return npc


# Função de conveniência
def get_current_context(player_id: str, db_handler=None, force_refresh: bool = False) -> GameContext:
    """
    Função de conveniência para obter o contexto atual
    
    Args:
        player_id: ID do jogador
        db_handler: Instância do banco de dados (opcional)
        force_refresh: Força atualização do cache
        
    Returns:
        GameContext com todas as informações atuais
    """
    manager = ContextManager(db_handler)
    return manager.get_current_context(player_id, force_refresh)

