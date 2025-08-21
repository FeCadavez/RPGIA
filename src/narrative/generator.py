"""
Gerador Narrativo Avançado para RPGIA
Gera narrativas dinâmicas baseadas no contexto atual e evita repetições
"""

import json
import random
import logging
from typing import Dict, List, Optional, Any, Tuple
from pathlib import Path
from difflib import SequenceMatcher

from .integrator import NarrativeIntegrator

# Importação condicional para evitar problemas de importação circular
try:
    from ..memory.context_manager import GameContext, ContextManager
except ImportError:
    # Fallback para quando executado diretamente
    import sys
    import os
    sys.path.append(os.path.join(os.path.dirname(__file__), '..'))
    from memory.context_manager import GameContext, ContextManager

logger = logging.getLogger(__name__)


class AdvancedNarrativeGenerator:
    """
    Gerador narrativo avançado que usa contexto e evita repetições
    """
    
    def __init__(self, db_handler=None):
        self.integrator = NarrativeIntegrator()
        self.context_manager = ContextManager(db_handler)
        self.recent_narratives = {}  # Cache de narrativas recentes por jogador
        self.narrative_templates = self._load_narrative_templates()
        self.max_similarity = 0.7  # Limite de similaridade para evitar repetições
        
    def _load_narrative_templates(self) -> Dict[str, List[str]]:
        """Carrega templates narrativos por tipo de ação"""
        return {
            'cumprimento': [
                "{npc} responde ao seu cumprimento com um {gesto} e um sorriso {expressao}.",
                "Ao seu 'olá', {npc} {reacao} e {resposta}.",
                "{npc} {gesto} em resposta ao seu cumprimento, {comentario}."
            ],
            'conversa': [
                "{npc} se aproxima e {acao}, '{dialogo}'",
                "Você inicia uma conversa com {npc}, que {reacao} e {resposta}.",
                "{npc} parece interessado em conversar e {acao}."
            ],
            'pergunta': [
                "{npc} {reacao} à sua pergunta e {resposta}.",
                "Ao perguntar sobre {assunto}, {npc} {gesto} e {explicacao}.",
                "{npc} {pensamento} por um momento antes de {resposta}."
            ],
            'exploracao': [
                "Você {acao} no {local}, {descricao}.",
                "Ao explorar o {local}, você {descobre} e {reacao}.",
                "Seus sentidos captam {detalhes} enquanto você {acao}."
            ],
            'combate': [
                "Você se posiciona para {acao}, {descricao}.",
                "O {inimigo} {reacao} ao seu {movimento}, {resultado}.",
                "Com {determinacao}, você {acao} e {resultado}."
            ],
            'magia': [
                "Suas mãos {brilham} com {energia}, {efeito}.",
                "A magia {flui} através de você, {descricao}.",
                "Você {invoca} {poder} e {resultado}."
            ],
            'movimento': [
                "Você {acao} em direção ao {destino}, {descricao}.",
                "Ao {movimento}, você {observa} e {reacao}.",
                "Seus passos {som} enquanto você {acao}."
            ]
        }
    
    def generate_narrative(self, player_id: str, action: str, context: Optional[GameContext] = None) -> str:
        """
        Gera narrativa seguindo estrutura obrigatória de 4 etapas:
        1. Consulta ao banco: Verifica NPCs, quests e dados existentes
        2. Narrativa descritiva: Ambiente físico sem inventar elementos
        3. Falas do NPC: Texto direto do banco ou baseado em atributos
        4. Consequências e Sugestões: Ações coerentes com dados existentes
        
        Args:
            player_id: ID do jogador
            action: Ação do jogador
            context: Contexto atual (opcional, será obtido se não fornecido)
            
        Returns:
            Narrativa estruturada seguindo as regras obrigatórias
        """
        # ETAPA 1: CONSULTA AO BANCO
        if context is None:
            context = self.context_manager.get_current_context(player_id)
        
        # Identificar NPCs mencionados na ação
        mentioned_npcs = self._extract_npcs_from_action(action, context)
        
        # Buscar dados completos dos NPCs no banco
        npc_data = self._fetch_npc_data_from_db(mentioned_npcs)
        
        # Buscar quests disponíveis
        available_quests = self._fetch_available_quests(player_id)
        
        # Buscar itens e locações relevantes
        relevant_items = self._fetch_relevant_items(context.current_location)
        
        # Classificar a ação
        action_type = self._classify_action(action)
        
        # ETAPA 2: NARRATIVA DESCRITIVA
        environment_description = self._generate_environment_description(
            context.current_location, 
            relevant_items,
            action_type
        )
        
        # ETAPA 3: FALAS DO NPC
        npc_dialogue = self._generate_npc_dialogue(
            mentioned_npcs, 
            npc_data, 
            action, 
            action_type
        )
        
        # ETAPA 4: CONSEQUÊNCIAS E SUGESTÕES
        consequences_and_suggestions = self._generate_consequences_and_suggestions(
            action_type,
            npc_data,
            available_quests,
            relevant_items,
            context
        )
        
        # Montar narrativa final seguindo estrutura obrigatória
        narrative = self._assemble_structured_narrative(
            environment_description,
            npc_dialogue,
            consequences_and_suggestions,
            action_type
        )
        
        return narrative
    
    def _extract_npcs_from_action(self, action: str, context: GameContext) -> List[str]:
        """Extrai NPCs mencionados na ação do jogador"""
        mentioned_npcs = []
        action_lower = action.lower()
        
        # Verificar NPCs disponíveis no contexto atual
        for npc in context.available_npcs:
            npc_name = npc.get('name', '').lower()
            if npc_name in action_lower:
                mentioned_npcs.append(npc.get('name', ''))
        
        # Buscar por nomes comuns de NPCs
        common_npc_names = ['gareth', 'elena', 'marcus', 'thorin', 'lyra', 'kael', 'sara', 'duncan', 'isabella', 'ragnar', 'mira', 'aldric', 'fiona', 'grimm', 'aria']
        for name in common_npc_names:
            if name in action_lower:
                mentioned_npcs.append(name.title())
        
        return list(set(mentioned_npcs))  # Remove duplicatas
    
    def _fetch_npc_data_from_db(self, npc_names: List[str]) -> Dict[str, Dict]:
        """Busca dados completos dos NPCs no banco de dados"""
        npc_data = {}
        
        try:
            # Importação condicional para evitar problemas
            try:
                from ..database.connection import DatabaseConnection
            except ImportError:
                from database.connection import DatabaseConnection
            
            with DatabaseConnection() as db:
                for npc_name in npc_names:
                    query = """
                    SELECT id, name, type, personality, background, motivations, relationships
                    FROM npcs 
                    WHERE name ILIKE %s AND is_active = TRUE
                    """
                    result = db.execute_query(query, (f'%{npc_name}%',))
                    
                    if result:
                        npc_info = result[0]
                        npc_data[npc_name] = {
                            'id': npc_info['id'],
                            'name': npc_info['name'],
                            'type': npc_info['type'],
                            'personality': npc_info['personality'],
                            'background': npc_info['background'],
                            'motivations': npc_info['motivations'],
                            'relationships': npc_info['relationships']
                        }
                        
        except Exception as e:
            logger.error(f"Erro ao buscar dados de NPCs: {e}")
        
        return npc_data
    
    def _fetch_available_quests(self, player_id: str) -> List[Dict]:
        """Busca quests disponíveis para o jogador"""
        try:
            # Importação condicional para evitar problemas
            try:
                from ..database.connection import DatabaseConnection
            except ImportError:
                from database.connection import DatabaseConnection
            
            with DatabaseConnection() as db:
                query = """
                SELECT q.id, q.title, q.description, q.difficulty, q.status,
                       n.name as quest_giver_name
                FROM quests q
                LEFT JOIN npcs n ON q.quest_giver_id = n.id
                WHERE q.status IN ('available', 'active')
                ORDER BY q.difficulty, q.title
                """
                results = db.execute_query(query)
                return results if results else []
                
        except Exception as e:
            logger.error(f"Erro ao buscar quests: {e}")
            return []
    
    def _fetch_relevant_items(self, location: str) -> List[Dict]:
        """Busca itens relevantes na localização atual"""
        try:
            # Importação condicional para evitar problemas
            try:
                from ..database.connection import DatabaseConnection
            except ImportError:
                from database.connection import DatabaseConnection
            
            with DatabaseConnection() as db:
                query = """
                SELECT i.id, i.name, i.type, i.description, i.rarity, i.value
                FROM items i
                WHERE i.name ILIKE %s OR i.description ILIKE %s
                ORDER BY i.rarity DESC, i.value DESC
                LIMIT 10
                """
                location_pattern = f'%{location}%'
                results = db.execute_query(query, (location_pattern, location_pattern))
                return results if results else []
                
        except Exception as e:
            logger.error(f"Erro ao buscar itens: {e}")
            return []
    
    def _generate_environment_description(self, location: str, items: List[Dict], action_type: str) -> str:
        """Gera descrição do ambiente físico sem inventar elementos"""
        descriptions = {
            'taverna': [
                "O ar está carregado com o aroma de cerveja e comida caseira. O som de conversas animadas e risadas preenche o ambiente aconchegante.",
                "Luzes suaves iluminam as mesas de madeira envelhecida. O cheiro de pão fresco e especiarias flutua pelo local.",
                "O ambiente é quente e convidativo, com o som de copos sendo levantados e histórias sendo compartilhadas."
            ],
            'cidade': [
                "As ruas de pedra ecoam com o movimento constante de pessoas. O ar carrega o cheiro de comércio e vida urbana.",
                "Edifícios de diferentes estilos se erguem ao redor, criando uma paisagem urbana diversa e movimentada.",
                "O som de passos, vozes e atividades comerciais preenche o ambiente da cidade."
            ],
            'mercado': [
                "Barracas coloridas exibem mercadorias variadas. O cheiro de frutas frescas e temperos enche o ar.",
                "Vendedores anunciam seus produtos enquanto clientes negociam preços. O ambiente é vibrante e cheio de vida.",
                "O som de moedas, vozes e o movimento constante criam uma atmosfera comercial animada."
            ],
            'biblioteca': [
                "O silêncio respeitoso é quebrado apenas pelo som de páginas sendo viradas. O cheiro de livros antigos preenche o ar.",
                "Estantes altas repletas de conhecimento se erguem ao redor. A luz suave cria um ambiente de estudo e reflexão.",
                "O ambiente é sereno e intelectual, com o aroma característico de papel e tinta."
            ],
            'templo': [
                "A atmosfera é solene e reverente. O cheiro de incenso e velas flutua pelo ambiente sagrado.",
                "Vidros coloridos filtram a luz, criando padrões de cores no chão de pedra. O silêncio é respeitoso.",
                "O ambiente transmite paz e espiritualidade, com símbolos sagrados adornando as paredes."
            ],
            'floresta': [
                "O ar fresco carrega o cheiro de terra úmida e folhas. O som de pássaros e vento nas árvores preenche o ambiente.",
                "Árvores altas criam sombras dançantes no chão. O cheiro de musgo e flores silvestres é reconfortante.",
                "A natureza em seu estado mais puro, com sons naturais e aromas frescos."
            ],
            'masmorra': [
                "O ar é úmido e carrega o cheiro de pedra antiga. O som de água gotejando ecoa pelas paredes.",
                "Sombras profundas escondem segredos antigos. O ambiente é misterioso e potencialmente perigoso.",
                "A atmosfera é tensa, com o cheiro de terra e a possibilidade de perigos ocultos."
            ]
        }
        
        # Determinar tipo de localização
        location_type = self._determine_location_type(location)
        
        # Selecionar descrição apropriada
        if location_type in descriptions:
            desc_list = descriptions[location_type]
            selected_desc = random.choice(desc_list)
        else:
            selected_desc = f"O ambiente de {location} apresenta características únicas e interessantes."
        
        return selected_desc
    
    def _determine_location_type(self, location: str) -> str:
        """Determina o tipo de localização baseado no nome"""
        location_lower = location.lower()
        
        if any(word in location_lower for word in ['taverna', 'tavern', 'pub', 'bar']):
            return 'taverna'
        elif any(word in location_lower for word in ['cidade', 'city', 'town', 'vila']):
            return 'cidade'
        elif any(word in location_lower for word in ['mercado', 'market', 'feira', 'bazar']):
            return 'mercado'
        elif any(word in location_lower for word in ['biblioteca', 'library', 'livraria']):
            return 'biblioteca'
        elif any(word in location_lower for word in ['templo', 'temple', 'igreja', 'church']):
            return 'templo'
        elif any(word in location_lower for word in ['floresta', 'forest', 'bosque', 'mata']):
            return 'floresta'
        elif any(word in location_lower for word in ['masmorra', 'dungeon', 'caverna', 'cave']):
            return 'masmorra'
        else:
            return 'geral'
    
    def _generate_npc_dialogue(self, mentioned_npcs: List[str], npc_data: Dict, action: str, action_type: str) -> str:
        """Gera falas de NPCs baseadas em dados do banco"""
        if not mentioned_npcs or not npc_data:
            return ""
        
        dialogues = []
        
        for npc_name in mentioned_npcs:
            if npc_name in npc_data:
                npc_info = npc_data[npc_name]
                dialogue = self._generate_specific_npc_dialogue(npc_info, action, action_type)
                if dialogue:
                    dialogues.append(f"{npc_name}: \"{dialogue}\"")
        
        return " ".join(dialogues) if dialogues else ""
    
    def _generate_specific_npc_dialogue(self, npc_info: Dict, action: str, action_type: str) -> str:
        """Gera fala específica baseada nos atributos do NPC"""
        personality = npc_info.get('personality', '').lower()
        background = npc_info.get('background', '')
        name = npc_info.get('name', '')
        
        # Falas baseadas na personalidade e ação
        if 'gareth' in name.lower():
            if 'missão' in action.lower() or 'quest' in action.lower():
                return "Ah, aventureiro! Sempre há trabalho para quem tem coragem. Deixe-me verificar o quadro de missões..."
            elif 'bebida' in action.lower() or 'cerveja' in action.lower():
                return "Minha cerveja caseira é a melhor da região! Quer experimentar?"
            else:
                return "Bem-vindo de volta! Como posso ajudá-lo hoje?"
        
        elif 'elena' in name.lower():
            if 'música' in action.lower() or 'história' in action.lower():
                return "Posso cantar uma canção antiga sobre heróis esquecidos, se desejar..."
            else:
                return "Olá, viajante! Precisa de uma história ou uma canção para animar seu espírito?"
        
        elif 'thorin' in name.lower():
            if 'segurança' in action.lower() or 'perigo' in action.lower():
                return "A cidade está segura, mas sempre mantenha os olhos abertos. Nunca se sabe quando o perigo pode surgir."
            else:
                return "Bom dia, cidadão. Preciso de algo relacionado à segurança da cidade?"
        
        # Falas genéricas baseadas na personalidade
        if 'amigável' in personality:
            return "Olá! É sempre um prazer ver um novo rosto por aqui!"
        elif 'reservado' in personality:
            return "Hmm... O que você precisa?"
        elif 'formal' in personality:
            return "Saudações. Como posso ser útil?"
        elif 'energético' in personality:
            return "Oi! Que tal fazer uma boa negociação hoje?"
        
        return "Olá! Como posso ajudá-lo?"
    
    def _generate_consequences_and_suggestions(self, action_type: str, npc_data: Dict, available_quests: List[Dict], relevant_items: List[Dict], context: GameContext) -> str:
        """Gera consequências e sugestões baseadas em dados existentes"""
        suggestions = []
        
        # Sugestões baseadas em NPCs disponíveis
        for npc_name, npc_info in npc_data.items():
            npc_type = npc_info.get('type', '')
            if npc_type == 'quest_giver' and available_quests:
                suggestions.append(f"perguntar sobre missões para {npc_name}")
            elif npc_type == 'ally':
                suggestions.append(f"conversar com {npc_name} sobre conselhos")
            elif npc_type == 'merchant':
                suggestions.append(f"negociar com {npc_name}")
        
        # Sugestões baseadas em quests disponíveis
        if available_quests:
            quest = available_quests[0]  # Primeira quest disponível
            suggestions.append(f"aceitar a missão '{quest['title']}'")
        
        # Sugestões baseadas em itens relevantes
        if relevant_items:
            item = relevant_items[0]  # Primeiro item relevante
            suggestions.append(f"examinar {item['name']}")
        
        # Sugestões baseadas na localização
        location = context.current_location
        if 'taverna' in location.lower():
            suggestions.extend(["pedir uma bebida", "ouvir rumores", "procurar companheiros de aventura"])
        elif 'mercado' in location.lower():
            suggestions.extend(["comprar suprimentos", "vender itens", "procurar mercadorias raras"])
        elif 'biblioteca' in location.lower():
            suggestions.extend(["pesquisar conhecimento", "procurar mapas antigos", "estudar magias"])
        
        # Limitar a 3-5 sugestões mais relevantes
        return ", ".join(suggestions[:5]) if suggestions else "explorar o ambiente"
    
    def _assemble_structured_narrative(self, environment: str, npc_dialogue: str, suggestions: str, action_type: str) -> str:
        """Monta a narrativa final seguindo a estrutura obrigatória"""
        narrative_parts = []
        
        # Narrativa descritiva (máximo 3-5 frases)
        if environment:
            narrative_parts.append(environment)
        
        # Falas de NPCs (se houver)
        if npc_dialogue:
            narrative_parts.append(npc_dialogue)
        
        # Sistema: Sugestões práticas
        if suggestions:
            narrative_parts.append(f"Sistema: {suggestions}")
        
        # Juntar todas as partes
        final_narrative = " ".join(narrative_parts)
        
        # Garantir que não há duplicações
        final_narrative = final_narrative.replace("Narrativa: Narrativa:", "Narrativa:")
        
        return final_narrative
        
        # Gerar narrativa rica com anti-repetição
        narrative = self._generate_rich_narrative(player_id, action, action_type, context)
        
        # Atualizar contexto após a ação
        self.context_manager.update_context_after_action(player_id, action, narrative)
        
        # Salvar na base de dados
        try:
            if self.context_manager.db_handler:
                self.context_manager.db_handler.save_narrative(player_id, action, narrative)
        except Exception as e:
            logger.warning(f"Erro ao salvar narrativa: {e}")
        
        return narrative
    
    def _generate_rich_narrative(self, player_id: str, action: str, action_type: str, context: GameContext) -> str:
        """Gera uma narrativa rica com 3 camadas e mínimo de 120 palavras"""
        max_attempts = 5
        
        for attempt in range(max_attempts):
            # Gerar narrativa baseada no tipo de ação
            if action_type == 'cumprimento':
                narrative = self._generate_rich_greeting_narrative(action, context)
            elif action_type == 'conversa':
                narrative = self._generate_rich_conversation_narrative(action, context)
            elif action_type == 'pergunta':
                narrative = self._generate_rich_question_narrative(action, context)
            elif action_type == 'exploracao':
                narrative = self._generate_rich_exploration_narrative(action, context)
            elif action_type == 'combate':
                narrative = self._generate_rich_combat_narrative(action, context)
            elif action_type == 'magia':
                narrative = self._generate_rich_magic_narrative(action, context)
            elif action_type == 'movimento':
                narrative = self._generate_rich_movement_narrative(action, context)
            else:
                narrative = self._generate_rich_generic_narrative(action, context)
            
            # Verificar se é muito similar à última narrativa
            if not self._is_too_similar(player_id, narrative):
                # Verificar se tem pelo menos 120 palavras
                word_count = len(narrative.split())
                if word_count >= 120:
                    return narrative
                else:
                    logger.debug(f"Tentativa {attempt + 1}: Narrativa muito curta ({word_count} palavras), regenerando...")
            
            # Se for muito similar ou curta, tentar novamente
            logger.debug(f"Tentativa {attempt + 1}: Narrativa muito similar, regenerando...")
        
        # Se todas as tentativas falharam, usar fallback rico
        return self._generate_rich_fallback_narrative(action, context)
    
    def _generate_rich_greeting_narrative(self, action: str, context: GameContext) -> str:
        """Gera narrativa rica para cumprimentos com 3 camadas"""
        # Encontrar NPC apropriado
        npc = self._find_or_create_npc_for_action(action, context)
        
        # Camada 1: Descrição do ambiente
        environment_descriptions = [
            f"O ar em {context.current_location} está carregado com o aroma de {random.choice(['madeira envelhecida', 'ervas aromáticas', 'pão fresco', 'café torrado', 'flores silvestres'])}. Sons de {random.choice(['conversas distantes', 'música suave', 'passos sobre madeira', 'vento nas folhas', 'água corrente'])} preenchem o ambiente, criando uma atmosfera {random.choice(['acolhedora', 'misteriosa', 'agitada', 'tranquila', 'energética'])}. A luz {random.choice(['filtra suavemente pelas janelas', 'dança nas paredes', 'cria sombras intrigantes', 'ilumina detalhes dourados', 'banha tudo em tons dourados'])}.",
            
            f"Você se encontra em {context.current_location}, onde {random.choice(['o ar fresco traz consigo promessas de aventura', 'a energia do lugar pulsa com vida própria', 'cada canto conta uma história diferente', 'o tempo parece fluir de forma diferente', 'a magia do local é palpável'])}. {random.choice(['Cheiros de', 'Aromas de', 'Fragrâncias de'])} {random.choice(['especiarias exóticas', 'flores silvestres', 'madeira envelhecida', 'incenso místico', 'comida caseira'])} {random.choice(['invadem seus sentidos', 'preenchem o ar', 'criam uma atmosfera única', 'estimulam sua imaginação', 'transportam você para outro lugar'])}.",
            
            f"A atmosfera em {context.current_location} é {random.choice(['eletrizante', 'misteriosa', 'acolhedora', 'intrigante', 'energética'])}. {random.choice(['Sons de', 'Ecos de', 'Ritmos de'])} {random.choice(['vida cotidiana', 'atividade frenética', 'tranquilidade', 'preparação', 'celebração'])} {random.choice(['ecoam ao seu redor', 'preenchem o espaço', 'criam uma sinfonia urbana', 'trazem conforto familiar', 'estimulam seus sentidos'])}. A {random.choice(['luz do sol', 'luz das velas', 'luz das lanternas', 'luz das estrelas', 'luz mágica'])} {random.choice(['dança nas superfícies', 'cria sombras dançantes', 'ilumina detalhes ocultos', 'banha tudo em calor', 'revela segredos antigos'])}."
        ]
        
        # Camada 2: Interações com NPCs
        npc_interactions = [
            f"{npc['name']} {random.choice(['se vira lentamente', 'olha para você com interesse', 'se aproxima com passos decididos', 'pausa suas atividades', 'sorri genuinamente'])}. Seus olhos {random.choice(['brilham com curiosidade', 'revelam sabedoria antiga', 'mostram hospitalidade genuína', 'expressam surpresa agradável', 'transmitem confiança'])} enquanto {random.choice(['estende a mão em cumprimento', 'faz uma reverência respeitosa', 'acena com um sorriso', 'inclina a cabeça em saudação', 'se posiciona para conversar'])}. '{random.choice(['Bem-vindo, viajante!', 'Que os deuses o abençoem!', 'É um prazer conhecê-lo!', 'Que ventos o trouxeram até aqui?', 'Sinta-se em casa!'])}' {random.choice(['diz com voz', 'exclama com entusiasmo', 'murmura com reverência', 'anuncia com orgulho', 'sussurra com mistério'])} {random.choice(['calorosa e acolhedora', 'cheia de energia', 'profunda e respeitosa', 'alegre e contagiante', 'suave e misteriosa'])}.",
            
            f"Ao seu cumprimento, {npc['name']} {random.choice(['pausa suas atividades', 'se vira com graça', 'se aproxima com interesse', 'responde imediatamente', 'observa você atentamente'])}. Sua {random.choice(['expressão facial', 'postura corporal', 'linguagem gestual', 'aura pessoal', 'presença'])} {random.choice(['revela uma personalidade', 'transmite uma energia', 'expressa uma disposição', 'demonstra um caráter', 'mostra uma natureza'])} {random.choice(['amigável e acolhedora', 'curiosa e interessada', 'sábia e contemplativa', 'energética e entusiasta', 'reservada mas cordial'])}. '{random.choice(['Que alegria ter você aqui!', 'Os deuses o trouxeram no momento certo!', 'Sua presença ilumina este lugar!', 'Que histórias você deve ter para contar!', 'Bem-vindo à nossa comunidade!'])}' {random.choice(['responde', 'exclama', 'murmura', 'anuncia', 'sussurra'])} com {random.choice(['um sorriso genuíno', 'olhos brilhantes', 'gestos expressivos', 'voz melodiosa', 'presença marcante'])}.",
            
            f"{npc['name']} {random.choice(['reconhece sua presença', 'se volta para você', 'interrompe suas atividades', 'se aproxima com determinação', 'responde ao seu cumprimento'])} com {random.choice(['hospitalidade genuína', 'curiosidade natural', 'respeito tradicional', 'entusiasmo contagiante', 'sabedoria antiga'])}. Sua {random.choice(['voz', 'presença', 'aura', 'energia', 'disposição'])} {random.choice(['transmite', 'revela', 'expressa', 'demonstra', 'mostra'])} {random.choice(['uma personalidade rica e complexa', 'experiência de vida valiosa', 'conhecimento profundo do local', 'conexão genuína com as pessoas', 'história interessante para compartilhar'])}. '{random.choice(['Que ventos favoráveis o trouxeram!', 'Sua chegada é uma bênção!', 'Que histórias você deve carregar!', 'Bem-vindo ao nosso refúgio!', 'Que aventuras o aguardam!'])}' {random.choice(['diz', 'exclama', 'murmura', 'anuncia', 'sussurra'])} com {random.choice(['olhos que brilham com interesse', 'um sorriso que ilumina o rosto', 'gestos que revelam emoção', 'voz que carrega emoção', 'presença que comanda atenção'])}."
        ]
        
        # Camada 3: Consequências práticas
        consequences = [
            f"Esta interação {random.choice(['abre portas', 'cria oportunidades', 'estabelece conexões', 'revela possibilidades', 'inicia uma jornada'])} que você {random.choice(['não poderia ter previsto', 'sempre sonhou', 'precisava desesperadamente', 'merecia encontrar', 'estava destinado a descobrir'])}. {random.choice(['Rumores de', 'Histórias sobre', 'Lendas de', 'Mistérios sobre', 'Aventuras em'])} {random.choice(['tesouros perdidos', 'criaturas misteriosas', 'locais sagrados', 'pessoas desaparecidas', 'artefatos mágicos'])} {random.choice(['começam a surgir', 'ganham nova vida', 'se tornam relevantes', 'despertam seu interesse', 'chamam sua atenção'])}. O {random.choice(['ar', 'ambiente', 'momento', 'local', 'clima'])} {random.choice(['muda sutilmente', 'se transforma', 'adquire nova energia', 'revela segredos', 'abre possibilidades'])}, {random.choice(['sugerindo', 'indicando', 'prometendo', 'anunciando', 'preparando'])} {random.choice(['aventuras por vir', 'descobertas importantes', 'encontros significativos', 'desafios emocionantes', 'recompensas valiosas'])}.",
            
            f"O momento {random.choice(['se transforma', 'adquire nova dimensão', 'ganha significado especial', 'revela possibilidades', 'abre caminhos'])} quando {random.choice(['informações valiosas', 'pistas importantes', 'oportunidades únicas', 'conexões significativas', 'segredos antigos'])} {random.choice(['começam a emergir', 'se tornam aparentes', 'ganham relevância', 'despertam interesse', 'chamam atenção'])}. {random.choice(['Histórias de', 'Rumores sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['terras distantes', 'criaturas lendárias', 'artefatos perdidos', 'pessoas extraordinárias', 'locais sagrados'])} {random.choice(['se entrelaçam', 'se conectam', 'se revelam', 'se manifestam', 'se materializam'])} com sua presença. O {random.choice(['destino', 'momento', 'local', 'ambiente', 'universo'])} {random.choice(['parece conspirar', 'se alinha', 'se prepara', 'se transforma', 'se revela'])} para {random.choice(['criar oportunidades', 'abrir caminhos', 'revelar segredos', 'conectar pessoas', 'iniciar aventuras'])} que {random.choice(['mudarão sua vida', 'transformarão sua jornada', 'revelarão verdades', 'abrirão portas', 'criarão possibilidades'])}.",
            
            f"Esta conexão {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} algo {random.choice(['especial', 'único', 'poderoso', 'significativo', 'transformador'])} entre vocês. {random.choice(['O conhecimento local', 'A sabedoria antiga', 'As histórias do lugar', 'Os segredos guardados', 'As tradições preservadas'])} {random.choice(['se tornam acessíveis', 'se revelam', 'ganham vida', 'se conectam', 'se manifestam'])} através desta interação. {random.choice(['Rumores de', 'Histórias sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['tesouros escondidos', 'criaturas mágicas', 'locais sagrados', 'pessoas extraordinárias', 'artefatos perdidos'])} {random.choice(['começam a fazer sentido', 'ganham nova perspectiva', 'se tornam relevantes', 'despertam curiosidade', 'chamam atenção'])}. O {random.choice(['ambiente', 'momento', 'local', 'clima', 'ar'])} {random.choice(['muda sutilmente', 'se transforma', 'adquire nova energia', 'revela possibilidades', 'abre caminhos'])}, {random.choice(['sugerindo', 'indicando', 'prometendo', 'anunciando', 'preparando'])} {random.choice(['aventuras emocionantes', 'descobertas importantes', 'encontros significativos', 'desafios únicos', 'recompensas valiosas'])} que {random.choice(['aguardam sua exploração', 'merecem sua atenção', 'precisam de sua coragem', 'exigem sua habilidade', 'recompensarão sua curiosidade'])}."
        ]
        
        # Combinar as três camadas
        narrative = f"Narrativa: {random.choice(environment_descriptions)}\n\nNPCs: {random.choice(npc_interactions)}\n\nSistema: {random.choice(consequences)}"
        
        return narrative
    
    def _generate_rich_conversation_narrative(self, action: str, context: GameContext) -> str:
        """Gera narrativa rica para conversas com 3 camadas"""
        npc = self._find_or_create_npc_for_action(action, context)
        
        # Camada 1: Descrição específica do ambiente
        environment_descriptions = [
            f"O ar em {context.current_location} está carregado com o aroma de {random.choice(['madeira envelhecida', 'ervas aromáticas', 'pão fresco', 'café torrado', 'flores silvestres'])}. Sons de {random.choice(['conversas distantes', 'música suave', 'passos sobre madeira', 'vento nas folhas', 'água corrente'])} preenchem o ambiente, criando uma atmosfera {random.choice(['acolhedora', 'misteriosa', 'agitada', 'tranquila', 'energética'])}. A luz {random.choice(['filtra suavemente pelas janelas', 'dança nas paredes', 'cria sombras intrigantes', 'ilumina detalhes dourados', 'banha tudo em tons dourados'])}.",
            
            f"Em {context.current_location}, você observa {random.choice(['mesas de madeira polida', 'cadeiras confortáveis', 'lareira crepitante', 'prateleiras com livros', 'quadros nas paredes'])}. {random.choice(['Cheiros de', 'Aromas de', 'Fragrâncias de'])} {random.choice(['especiarias exóticas', 'flores silvestres', 'madeira envelhecida', 'incenso místico', 'comida caseira'])} {random.choice(['invadem seus sentidos', 'preenchem o ar', 'criam uma atmosfera única', 'estimulam sua imaginação', 'transportam você para outro lugar'])}. {random.choice(['Sons de', 'Ecos de', 'Ritmos de'])} {random.choice(['vida cotidiana', 'atividade frenética', 'tranquilidade', 'preparação', 'celebração'])} {random.choice(['ecoam ao seu redor', 'preenchem o espaço', 'criam uma sinfonia urbana', 'trazem conforto familiar', 'estimulam seus sentidos'])}.",
            
            f"A atmosfera em {context.current_location} é {random.choice(['eletrizante', 'misteriosa', 'acolhedora', 'intrigante', 'energética'])}. {random.choice(['Pessoas conversam', 'Garçons servem bebidas', 'Músicos tocam', 'Comerciantes negociam', 'Viajantes descansam'])} ao seu redor. A {random.choice(['luz do sol', 'luz das velas', 'luz das lanternas', 'luz das estrelas', 'luz mágica'])} {random.choice(['dança nas superfícies', 'cria sombras dançantes', 'ilumina detalhes ocultos', 'banha tudo em calor', 'revela segredos antigos'])}."
        ]
        
        # Camada 2: Interações específicas com NPCs
        npc_interactions = [
            f"{npc['name']} {random.choice(['se vira lentamente', 'olha para você com interesse', 'se aproxima com passos decididos', 'pausa suas atividades', 'sorri genuinamente'])}. Seus olhos {random.choice(['brilham com curiosidade', 'revelam sabedoria antiga', 'mostram hospitalidade genuína', 'expressam surpresa agradável', 'transmitem confiança'])} enquanto {random.choice(['estende a mão em cumprimento', 'faz uma reverência respeitosa', 'acena com um sorriso', 'inclina a cabeça em saudação', 'se posiciona para conversar'])}. '{random.choice(['Bem-vindo, viajante!', 'Que os deuses o abençoem!', 'É um prazer conhecê-lo!', 'Que ventos o trouxeram até aqui?', 'Sinta-se em casa!'])}' {random.choice(['diz com voz', 'exclama com entusiasmo', 'murmura com reverência', 'anuncia com orgulho', 'sussurra com mistério'])} {random.choice(['calorosa e acolhedora', 'cheia de energia', 'profunda e respeitosa', 'alegre e contagiante', 'suave e misteriosa'])}.",
            
            f"Ao seu cumprimento, {npc['name']} {random.choice(['pausa suas atividades', 'se vira com graça', 'se aproxima com interesse', 'responde imediatamente', 'observa você atentamente'])}. Sua {random.choice(['expressão facial', 'postura corporal', 'linguagem gestual', 'aura pessoal', 'presença'])} {random.choice(['revela uma personalidade', 'transmite uma energia', 'expressa uma disposição', 'demonstra um caráter', 'mostra uma natureza'])} {random.choice(['amigável e acolhedora', 'curiosa e interessada', 'sábia e contemplativa', 'energética e entusiasta', 'reservada mas cordial'])}. '{random.choice(['Que alegria ter você aqui!', 'Os deuses o trouxeram no momento certo!', 'Sua presença ilumina este lugar!', 'Que histórias você deve ter para contar!', 'Bem-vindo à nossa comunidade!'])}' {random.choice(['responde', 'exclama', 'murmura', 'anuncia', 'sussurra'])} com {random.choice(['um sorriso genuíno', 'olhos brilhantes', 'gestos expressivos', 'voz melodiosa', 'presença marcante'])}.",
            
            f"{npc['name']} {random.choice(['reconhece sua presença', 'se volta para você', 'interrompe suas atividades', 'se aproxima com determinação', 'responde ao seu cumprimento'])} com {random.choice(['hospitalidade genuína', 'curiosidade natural', 'respeito tradicional', 'entusiasmo contagiante', 'sabedoria antiga'])}. Sua {random.choice(['voz', 'presença', 'aura', 'energia', 'disposição'])} {random.choice(['transmite', 'revela', 'expressa', 'demonstra', 'mostra'])} {random.choice(['uma personalidade rica e complexa', 'experiência de vida valiosa', 'conhecimento profundo do local', 'conexão genuína com as pessoas', 'história interessante para compartilhar'])}. '{random.choice(['Que ventos favoráveis o trouxeram!', 'Sua chegada é uma bênção!', 'Que histórias você deve carregar!', 'Bem-vindo ao nosso refúgio!', 'Que aventuras o aguardam!'])}' {random.choice(['diz', 'exclama', 'murmura', 'anuncia', 'sussurra'])} com {random.choice(['olhos que brilham com interesse', 'um sorriso que ilumina o rosto', 'gestos que revelam emoção', 'voz que carrega emoção', 'presença que comanda atenção'])}."
        ]
        
        # Camada 3: Consequências práticas específicas
        consequences = [
            f"Esta conversa {random.choice(['abre portas', 'cria oportunidades', 'estabelece conexões', 'revela possibilidades', 'inicia uma jornada'])} que você {random.choice(['não poderia ter previsto', 'sempre sonhou', 'precisava desesperadamente', 'merecia encontrar', 'estava destinado a descobrir'])}. {random.choice(['Rumores de', 'Histórias sobre', 'Lendas de', 'Mistérios sobre', 'Aventuras em'])} {random.choice(['tesouros perdidos', 'criaturas misteriosas', 'locais sagrados', 'pessoas desaparecidas', 'artefatos mágicos'])} {random.choice(['começam a surgir', 'ganham nova vida', 'se tornam relevantes', 'despertam seu interesse', 'chamam sua atenção'])}. O {random.choice(['ar', 'ambiente', 'momento', 'local', 'clima'])} {random.choice(['muda sutilmente', 'se transforma', 'adquire nova energia', 'revela segredos', 'abre possibilidades'])}, {random.choice(['sugerindo', 'indicando', 'prometendo', 'anunciando', 'preparando'])} {random.choice(['aventuras por vir', 'descobertas importantes', 'encontros significativos', 'desafios emocionantes', 'recompensas valiosas'])}.",
            
            f"O momento {random.choice(['se transforma', 'adquire nova dimensão', 'ganha significado especial', 'revela possibilidades', 'abre caminhos'])} quando {random.choice(['informações valiosas', 'pistas importantes', 'oportunidades únicas', 'conexões significativas', 'segredos antigos'])} {random.choice(['começam a emergir', 'se tornam aparentes', 'ganham relevância', 'despertam interesse', 'chamam atenção'])}. {random.choice(['Histórias de', 'Rumores sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['terras distantes', 'criaturas lendárias', 'artefatos perdidos', 'pessoas extraordinárias', 'locais sagrados'])} {random.choice(['se entrelaçam', 'se conectam', 'se revelam', 'se manifestam', 'se materializam'])} com sua presença. O {random.choice(['destino', 'momento', 'local', 'ambiente', 'universo'])} {random.choice(['parece conspirar', 'se alinha', 'se prepara', 'se transforma', 'se revela'])} para {random.choice(['criar oportunidades', 'abrir caminhos', 'revelar segredos', 'conectar pessoas', 'iniciar aventuras'])} que {random.choice(['mudarão sua vida', 'transformarão sua jornada', 'revelarão verdades', 'abrirão portas', 'criarão possibilidades'])}.",
            
            f"Esta conexão {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} algo {random.choice(['especial', 'único', 'poderoso', 'significativo', 'transformador'])} entre vocês. {random.choice(['O conhecimento local', 'A sabedoria antiga', 'As histórias do lugar', 'Os segredos guardados', 'As tradições preservadas'])} {random.choice(['se tornam acessíveis', 'se revelam', 'ganham vida', 'se conectam', 'se manifestam'])} através desta interação. {random.choice(['Rumores de', 'Histórias sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['tesouros escondidos', 'criaturas mágicas', 'locais sagrados', 'pessoas extraordinárias', 'artefatos perdidos'])} {random.choice(['começam a fazer sentido', 'ganham nova perspectiva', 'se tornam relevantes', 'despertam curiosidade', 'chamam atenção'])}. O {random.choice(['ambiente', 'momento', 'local', 'clima', 'ar'])} {random.choice(['muda sutilmente', 'se transforma', 'adquire nova energia', 'revela possibilidades', 'abre caminhos'])}, {random.choice(['sugerindo', 'indicando', 'prometendo', 'anunciando', 'preparando'])} {random.choice(['aventuras emocionantes', 'descobertas importantes', 'encontros significativos', 'desafios únicos', 'recompensas valiosas'])} que {random.choice(['aguardam sua exploração', 'merecem sua atenção', 'precisam de sua coragem', 'exigem sua habilidade', 'recompensarão sua curiosidade'])}."
        ]
        
        # Combinar as três camadas
        narrative = f"Narrativa: {random.choice(environment_descriptions)}\n\nNPCs: {random.choice(npc_interactions)}\n\nSistema: {random.choice(consequences)}"
        
        return narrative
    
    def _generate_rich_question_narrative(self, action: str, context: GameContext) -> str:
        """Gera narrativa rica para perguntas com 3 camadas"""
        npc = self._find_or_create_npc_for_action(action, context)
        
        # Extrair assunto da pergunta
        assunto = self._extract_question_topic(action)
        
        # Camada 1: Descrição do ambiente
        environment_descriptions = [
            f"O ambiente em {context.current_location} {random.choice(['se torna mais íntimo', 'adquire nova dimensão', 'se concentra', 'se intensifica', 'se transforma'])} quando a pergunta {random.choice(['se materializa', 'ganha vida', 'se desenvolve', 'se torna mais profunda', 'adquire significado'])}. {random.choice(['Sons de', 'Ecos de', 'Ritmos de'])} {random.choice(['concentração', 'reflexão', 'pensamento', 'contemplação', 'meditação'])} {random.choice(['preenchem o ar', 'invadem seus sentidos', 'estimulam sua imaginação', 'criam uma atmosfera única', 'transportam você para outro lugar'])}. A {random.choice(['luz', 'energia', 'aura', 'presença'])} {random.choice(['se adapta', 'se transforma', 'se intensifica', 'se concentra', 'se expande'])} ao redor de vocês, {random.choice(['criando intimidade', 'focando a atenção', 'isolando o momento', 'destacando a importância', 'reforçando a conexão'])}.",
            
            f"Em {context.current_location}, o {random.choice(['momento', 'espaço', 'tempo', 'ambiente'])} {random.choice(['se expande', 'se contrai', 'se transforma', 'se concentra', 'se intensifica'])} para {random.choice(['acomodar', 'celebrar', 'destacar', 'reforçar', 'amplificar'])} a {random.choice(['riqueza', 'profundidade', 'significado', 'importância', 'beleza'])} da pergunta que {random.choice(['se desenrola', 'se desenvolve', 'ganha vida', 'se torna mais rica', 'adquire dimensões'])}. {random.choice(['Elementos', 'Detalhes', 'Aspectos', 'Características', 'Qualidades'])} que antes passavam despercebidos {random.choice(['ganham nova relevância', 'se tornam significativos', 'chamam atenção', 'revelam sua importância', 'despertam interesse'])}. {random.choice(['Aromas de', 'Fragrâncias de', 'Cheiros de'])} {random.choice(['sabedoria antiga', 'conhecimento profundo', 'experiência acumulada', 'reflexão contemplativa', 'meditação profunda'])} {random.choice(['preenchem o ar', 'invadem seus sentidos', 'estimulam sua imaginação', 'transportam você para outro lugar', 'criam uma atmosfera única'])}.",
            
            f"O {context.current_location} {random.choice(['se revela', 'se desdobra', 'se manifesta', 'se apresenta', 'se expõe'])} como {random.choice(['espaço de aprendizado', 'portal de conhecimento', 'arena de sabedoria', 'templo de reflexão', 'santuário de meditação'])} quando a pergunta {random.choice(['se materializa', 'ganha vida', 'se desenvolve', 'se torna mais profunda', 'adquire significado'])}. {random.choice(['Cada detalhe', 'Cada aspecto', 'Cada elemento', 'Cada característica', 'Cada qualidade'])} {random.choice(['se torna', 'se revela', 'se mostra', 'se apresenta', 'se expõe'])} {random.choice(['significativo', 'importante', 'relevante', 'interessante', 'valioso'])}. A {random.choice(['luz', 'energia', 'aura', 'presença'])} {random.choice(['dança', 'pulsa', 'brilha', 'irradia', 'emanar'])} com {random.choice(['intensidade renovada', 'vida própria', 'significado especial', 'beleza única', 'poder transformador'])}."
        ]
        
        # Camada 2: Interações com NPCs
        npc_interactions = [
            f"{npc['name']} {random.choice(['pausa suas atividades', 'se concentra intensamente', 'se volta para você com atenção', 'revela uma disposição para compartilhar', 'demonstra interesse genuíno'])}. Seus olhos {random.choice(['brilham com sabedoria', 'revelam conhecimento profundo', 'mostram experiência acumulada', 'expressam curiosidade genuína', 'transmitem confiança'])} enquanto {random.choice(['organiza seus pensamentos', 'prepara uma resposta detalhada', 'se concentra na pergunta', 'se abre para compartilhar', 'se conecta com sua curiosidade'])}. '{random.choice(['Que pergunta interessante!', 'Deixe-me pensar sobre isso...', 'Isso me faz lembrar de algo importante...', 'Que curiosidade você demonstra!', 'Essa é uma questão que merece atenção!'])}' {random.choice(['diz com voz', 'exclama com entusiasmo', 'murmura com reverência', 'anuncia com orgulho', 'sussurra com mistério'])} {random.choice(['calorosa e acolhedora', 'cheia de sabedoria', 'profunda e respeitosa', 'alegre e contagiante', 'suave e misteriosa'])}.",
            
            f"Ao receber sua pergunta sobre {assunto}, {npc['name']} {random.choice(['revela uma personalidade rica e complexa', 'demonstra conhecimento profundo', 'compartilha experiências valiosas', 'oferece perspectivas únicas', 'abre portas para novas possibilidades'])}. Sua {random.choice(['voz', 'presença', 'aura', 'energia', 'disposição'])} {random.choice(['transmite', 'revela', 'expressa', 'demonstra', 'mostra'])} {random.choice(['sabedoria acumulada ao longo dos anos', 'experiência valiosa em diversos campos', 'conhecimento profundo sobre o assunto', 'perspectiva única sobre a questão', 'compreensão especial do tema'])}. '{random.choice(['Essa pergunta toca em algo fundamental!', 'Você demonstra uma curiosidade valiosa!', 'Isso me faz refletir sobre experiências passadas...', 'Que perspicácia você demonstra!', 'Essa questão merece uma resposta cuidadosa!'])}' {random.choice(['responde', 'exclama', 'murmura', 'anuncia', 'sussurra'])} com {random.choice(['um sorriso que ilumina o rosto', 'olhos que brilham com sabedoria', 'gestos que revelam emoção', 'voz que carrega conhecimento', 'presença que comanda atenção'])}.",
            
            f"{npc['name']} {random.choice(['se envolve completamente', 'se dedica totalmente', 'se concentra intensamente', 'se abre genuinamente', 'se conecta profundamente'])} na resposta, {random.choice(['revelando camadas de conhecimento', 'compartilhando experiências valiosas', 'oferecendo perspectivas únicas', 'abrindo portas para novas possibilidades', 'criando conexões significativas'])} que {random.choice(['enriquecem sua compreensão', 'expandem seus horizontes', 'despertam sua curiosidade', 'estimulam sua imaginação', 'transformam sua perspectiva'])}. Sua {random.choice(['presença', 'energia', 'aura', 'voz', 'disposição'])} {random.choice(['cria', 'estabelece', 'forja', 'inicia', 'desperta'])} uma {random.choice(['conexão genuína', 'empatia natural', 'compreensão mútua', 'respeito compartilhado', 'curiosidade recíproca'])} que {random.choice(['transcende', 'supera', 'ultrapassa', 'vai além de', 'se eleva acima de'])} a {random.choice(['simples troca de informações', 'pergunta casual', 'interação superficial', 'encontro fortuito', 'momento passageiro'])}."
        ]
        
        # Camada 3: Consequências e ganchos
        consequences = [
            f"Esta pergunta {random.choice(['abre portas', 'cria oportunidades', 'estabelece conexões', 'revela possibilidades', 'inicia uma jornada'])} que {random.choice(['mudará sua perspectiva', 'transformará sua jornada', 'revelará verdades ocultas', 'criará novas possibilidades', 'despertará seu potencial'])}. {random.choice(['Conhecimento valioso', 'Sabedoria antiga', 'Experiência acumulada', 'Perspectivas únicas', 'Informações importantes'])} {random.choice(['emergem', 'se revelam', 'ganham relevância', 'despertam interesse', 'chamam atenção'])} através desta {random.choice(['troca de conhecimento', 'compartilhamento de sabedoria', 'descoberta mútua', 'conexão genuína', 'momento de aprendizado'])}. O {random.choice(['conhecimento', 'sabedoria', 'experiência', 'aprendizado'])} {random.choice(['que você adquire', 'que se revela', 'que se manifesta', 'que se materializa'])} {random.choice(['se tornará valioso', 'provará ser essencial', 'revelará sua importância', 'demonstrará seu poder', 'confirmará sua relevância'])} em {random.choice(['momentos futuros', 'desafios por vir', 'aventuras aguardando', 'mistérios desvendando', 'descobertas importantes'])}.",
            
            f"O momento {random.choice(['se transforma', 'adquire nova dimensão', 'ganha significado especial', 'revela possibilidades', 'abre caminhos'])} quando {random.choice(['conhecimento valioso', 'sabedoria antiga', 'experiência acumulada', 'perspectivas únicas', 'informações importantes'])} {random.choice(['se entrelaçam', 'se conectam', 'se revelam', 'se manifestam', 'se materializam'])} com sua {random.choice(['curiosidade', 'experiência', 'perspectiva', 'energia', 'presença'])}. {random.choice(['Histórias de', 'Rumores sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['sábios lendários', 'conhecimentos perdidos', 'segredos antigos', 'pessoas extraordinárias', 'locais sagrados'])} {random.choice(['ganham nova vida', 'se tornam relevantes', 'despertam interesse', 'chamam atenção', 'se revelam importantes'])}. Esta {random.choice(['pergunta', 'troca', 'interação', 'experiência', 'descoberta'])} {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} uma {random.choice(['base sólida', 'fundação forte', 'ponte duradoura', 'ligação significativa', 'relacionamento valioso'])} para {random.choice(['futuras perguntas', 'descobertas maiores', 'aprendizados épicos', 'momentos de sabedoria', 'conhecimentos importantes'])}.",
            
            f"Esta interação {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} algo {random.choice(['especial', 'único', 'poderoso', 'significativo', 'transformador'])} entre vocês. {random.choice(['O conhecimento compartilhado', 'A sabedoria trocada', 'As experiências relatadas', 'As perspectivas oferecidas', 'As informações reveladas'])} {random.choice(['se tornam acessíveis', 'se revelam', 'ganham vida', 'se conectam', 'se manifestam'])} através desta {random.choice(['pergunta significativa', 'troca genuína', 'momento de aprendizado', 'descoberta mútua', 'compartilhamento autêntico'])}. {random.choice(['Rumores de', 'Histórias sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['sábios lendários', 'conhecimentos perdidos', 'segredos antigos', 'pessoas extraordinárias', 'artefatos mágicos'])} {random.choice(['começam a fazer sentido', 'ganham nova perspectiva', 'se tornam relevantes', 'despertam curiosidade', 'chamam atenção'])}. O {random.choice(['ambiente', 'momento', 'local', 'clima', 'ar'])} {random.choice(['muda sutilmente', 'se transforma', 'adquire nova energia', 'revela possibilidades', 'abre caminhos'])}, {random.choice(['sugerindo', 'indicando', 'prometendo', 'anunciando', 'preparando'])} {random.choice(['aventuras emocionantes', 'descobertas importantes', 'encontros significativos', 'desafios únicos', 'recompensas valiosas'])} que {random.choice(['aguardam sua exploração', 'merecem sua atenção', 'precisam de sua coragem', 'exigem sua habilidade', 'recompensarão sua curiosidade'])}."
        ]
        
        # Combinar as três camadas
        narrative = f"Narrativa: {random.choice(environment_descriptions)}\n\nNPCs: {random.choice(npc_interactions)}\n\nSistema: {random.choice(consequences)}"
        
        return narrative
    
    def _generate_rich_exploration_narrative(self, action: str, context: GameContext) -> str:
        """Gera narrativa rica para exploração com 3 camadas"""
        # Escolher objeto próximo aleatório
        nearby_object = random.choice(context.nearby_objects) if context.nearby_objects else 'ambiente'
        
        # Camada 1: Descrição do ambiente
        environment_descriptions = [
            f"O {context.current_location} {random.choice(['se revela', 'se desdobra', 'se manifesta', 'se apresenta', 'se expõe'])} diante de seus olhos com {random.choice(['riqueza de detalhes', 'profundidade de história', 'complexidade de estrutura', 'beleza de design', 'mistério de origens'])} que {random.choice(['capturam sua atenção', 'estimulam sua curiosidade', 'despertam sua imaginação', 'chamam sua observação', 'merecem sua exploração'])}. {random.choice(['Cada canto', 'Cada detalhe', 'Cada elemento', 'Cada aspecto', 'Cada característica'])} {random.choice(['conta uma história', 'revela um segredo', 'esconde um mistério', 'guarda uma memória', 'carrega uma tradição'])}. {random.choice(['Aromas de', 'Fragrâncias de', 'Cheiros de'])} {random.choice(['história antiga', 'vida cotidiana', 'atividade constante', 'tranquilidade preservada', 'energia pulsante'])} {random.choice(['preenchem o ar', 'invadem seus sentidos', 'estimulam sua imaginação', 'transportam você no tempo', 'criam uma atmosfera única'])}. {random.choice(['Sons de', 'Ecos de', 'Ritmos de'])} {random.choice(['vida em movimento', 'atividade constante', 'tranquilidade preservada', 'história se desenrolando', 'tempo fluindo'])} {random.choice(['ecoam ao redor', 'preenchem o espaço', 'criam uma sinfonia', 'estimulam os sentidos', 'chamam atenção'])}.",
            
            f"Conforme você {random.choice(['explora', 'investiga', 'examina', 'observa', 'mapeia'])} o {context.current_location}, {random.choice(['novos detalhes', 'aspectos ocultos', 'elementos sutis', 'características especiais', 'segredos guardados'])} {random.choice(['emergem', 'se revelam', 'ganham vida', 'chamam atenção', 'despertam interesse'])} com {random.choice(['cada passo', 'cada olhar', 'cada momento', 'cada descoberta', 'cada observação'])}. O {random.choice(['ambiente', 'local', 'espaço', 'lugar', 'território'])} {random.choice(['respira', 'pulsa', 'vive', 'existe', 'se manifesta'])} com {random.choice(['energia própria', 'vida independente', 'personalidade única', 'caráter distintivo', 'essência particular'])}. {random.choice(['Texturas', 'Superfícies', 'Materiais', 'Elementos', 'Detalhes'])} {random.choice(['revelam', 'contam', 'mostram', 'expressam', 'demonstram'])} {random.choice(['a história do lugar', 'as tradições preservadas', 'as pessoas que passaram por aqui', 'os eventos que moldaram este local', 'a cultura que floresceu neste espaço'])}. A {random.choice(['luz', 'energia', 'aura', 'presença'])} {random.choice(['dança', 'pulsa', 'brilha', 'irradia', 'emanar'])} com {random.choice(['intensidade renovada', 'vida própria', 'significado especial', 'beleza única', 'poder transformador'])}.",
            
            f"O {context.current_location} {random.choice(['se transforma', 'adquire nova dimensão', 'ganha vida própria', 'se torna mais rico', 'se revela mais profundo'])} conforme você {random.choice(['se move através dele', 'explora seus recantos', 'investiga seus segredos', 'observa seus detalhes', 'mapeia sua estrutura'])}. {random.choice(['Cada descoberta', 'Cada observação', 'Cada momento', 'Cada passo', 'Cada olhar'])} {random.choice(['revela', 'desvela', 'mostra', 'apresenta', 'expõe'])} {random.choice(['novas camadas de complexidade', 'aspectos ocultos da história', 'elementos sutis da cultura', 'detalhes finos da arquitetura', 'segredos guardados do passado'])}. {random.choice(['Aromas de', 'Fragrâncias de', 'Cheiros de'])} {random.choice(['experiência acumulada', 'sabedoria preservada', 'tradição mantida', 'vida em evolução', 'história em movimento'])} {random.choice(['preenchem o ar', 'invadem seus sentidos', 'estimulam sua imaginação', 'transportam você para outro tempo', 'criam uma conexão profunda'])}. {random.choice(['Sons de', 'Ecos de', 'Ritmos de'])} {random.choice(['vida pulsante', 'atividade constante', 'tranquilidade preservada', 'história se desenrolando', 'tempo fluindo'])} {random.choice(['ecoam ao redor', 'preenchem o espaço', 'criam uma sinfonia', 'estimulam os sentidos', 'chamam atenção'])}."
        ]
        
        # Camada 2: Interações com objetos e ambiente
        object_interactions = [
            f"Seus sentidos {random.choice(['se aguçam', 'se intensificam', 'se expandem', 'se refinam', 'se tornam mais sensíveis'])} enquanto você {random.choice(['examina', 'observa', 'investiga', 'explora', 'mapeia'])} o {nearby_object}. {random.choice(['Detalhes', 'Aspectos', 'Elementos', 'Características', 'Qualidades'])} que antes passavam despercebidos {random.choice(['ganham nova relevância', 'se tornam significativos', 'chamam atenção', 'revelam sua importância', 'despertam interesse'])}. {random.choice(['Texturas', 'Superfícies', 'Materiais', 'Estruturas', 'Formas'])} {random.choice(['revelam', 'contam', 'mostram', 'expressam', 'demonstram'])} {random.choice(['a história deste objeto', 'as tradições associadas', 'as pessoas que o usaram', 'os eventos que o moldaram', 'a cultura que o criou'])}. {random.choice(['Padrões', 'Marca', 'Sinais', 'Indícios', 'Vestígios'])} {random.choice(['sugerem', 'indicam', 'revelam', 'mostram', 'apontam para'])} {random.choice(['origens antigas', 'uso específico', 'valor cultural', 'significado especial', 'história rica'])} que {random.choice(['merece investigação', 'chama atenção', 'desperta curiosidade', 'estimula imaginação', 'recompensa observação'])}.",
            
            f"Ao {random.choice(['examinar', 'observar', 'investigar', 'explorar', 'mapear'])} o {nearby_object}, você {random.choice(['descobre', 'revela', 'encontra', 'identifica', 'percebe'])} {random.choice(['camadas de história', 'aspectos ocultos', 'detalhes sutis', 'elementos especiais', 'características únicas'])} que {random.choice(['contam uma história', 'revelam um segredo', 'escondem um mistério', 'guardam uma memória', 'carregam uma tradição'])}. {random.choice(['Cada detalhe', 'Cada aspecto', 'Cada elemento', 'Cada característica', 'Cada qualidade'])} {random.choice(['se torna', 'se revela', 'se mostra', 'se apresenta', 'se expõe'])} {random.choice(['significativo', 'importante', 'relevante', 'interessante', 'valioso'])} à medida que você {random.choice(['se aprofunda', 'investiga mais', 'observa com atenção', 'explora detalhadamente', 'examina cuidadosamente'])}. {random.choice(['A história', 'A tradição', 'A cultura', 'A experiência', 'O conhecimento'])} {random.choice(['que emerge', 'que se revela', 'que se manifesta', 'que se materializa', 'que se apresenta'])} {random.choice(['enriquece sua compreensão', 'expande seus horizontes', 'desperta sua curiosidade', 'estimula sua imaginação', 'transforma sua perspectiva'])}.",
            
            f"O {nearby_object} {random.choice(['se revela', 'se desdobra', 'se manifesta', 'se apresenta', 'se expõe'])} como {random.choice(['um testemunho', 'uma evidência', 'um registro', 'uma memória', 'uma tradição'])} de {random.choice(['tempos passados', 'pessoas que vieram antes', 'eventos que moldaram este lugar', 'culturas que floresceram aqui', 'histórias que se desenrolaram'])}. {random.choice(['Cada detalhe', 'Cada aspecto', 'Cada elemento', 'Cada característica', 'Cada qualidade'])} {random.choice(['conta', 'revela', 'mostra', 'expressa', 'demonstra'])} {random.choice(['uma parte da história', 'um aspecto da cultura', 'um elemento da tradição', 'uma característica da sociedade', 'uma qualidade da comunidade'])} que {random.choice(['merece ser preservada', 'deve ser lembrada', 'precisa ser compreendida', 'vale a pena ser explorada', 'recompensa a investigação'])}. {random.choice(['A sabedoria', 'O conhecimento', 'A experiência', 'A tradição', 'A cultura'])} {random.choice(['que emerge', 'que se revela', 'que se manifesta', 'que se materializa', 'que se apresenta'])} {random.choice(['enriquece sua compreensão', 'expande seus horizontes', 'desperta sua curiosidade', 'estimula sua imaginação', 'transforma sua perspectiva'])}."
        ]
        
        # Camada 3: Consequências e ganchos
        consequences = [
            f"Esta exploração {random.choice(['abre portas', 'cria oportunidades', 'estabelece conexões', 'revela possibilidades', 'inicia uma jornada'])} que {random.choice(['mudará sua perspectiva', 'transformará sua jornada', 'revelará verdades ocultas', 'criará novas possibilidades', 'despertará seu potencial'])}. {random.choice(['Pistas importantes', 'Informações valiosas', 'Oportunidades únicas', 'Conexões significativas', 'Segredos antigos'])} {random.choice(['emergem', 'se revelam', 'ganham relevância', 'despertam interesse', 'chamam atenção'])} através desta {random.choice(['investigação cuidadosa', 'observação atenta', 'exploração detalhada', 'exame minucioso', 'mapeamento sistemático'])}. O {random.choice(['conhecimento', 'sabedoria', 'experiência', 'aprendizado'])} {random.choice(['que você adquire', 'que se revela', 'que se manifesta', 'que se materializa'])} {random.choice(['se tornará valioso', 'provará ser essencial', 'revelará sua importância', 'demonstrará seu poder', 'confirmará sua relevância'])} em {random.choice(['momentos futuros', 'desafios por vir', 'aventuras aguardando', 'mistérios desvendando', 'descobertas importantes'])}.",
            
            f"O momento {random.choice(['se transforma', 'adquire nova dimensão', 'ganha significado especial', 'revela possibilidades', 'abre caminhos'])} quando {random.choice(['novos detalhes', 'aspectos ocultos', 'elementos sutis', 'características especiais', 'segredos guardados'])} {random.choice(['se entrelaçam', 'se conectam', 'se revelam', 'se manifestam', 'se materializam'])} com sua {random.choice(['curiosidade', 'experiência', 'perspectiva', 'energia', 'presença'])}. {random.choice(['Histórias de', 'Rumores sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['terras distantes', 'criaturas lendárias', 'artefatos perdidos', 'pessoas extraordinárias', 'locais sagrados'])} {random.choice(['ganham nova vida', 'se tornam relevantes', 'despertam interesse', 'chamam atenção', 'se revelam importantes'])}. Esta {random.choice(['descoberta', 'exploração', 'investigação', 'observação', 'experiência'])} {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} uma {random.choice(['base sólida', 'fundação forte', 'ponte duradoura', 'ligação significativa', 'relacionamento valioso'])} para {random.choice(['futuras investigações', 'explorações mais profundas', 'descobertas conjuntas', 'experiências enriquecedoras', 'momentos significativos'])}.",
            
            f"Esta investigação {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} algo {random.choice(['especial', 'único', 'poderoso', 'significativo', 'transformador'])} em sua {random.choice(['compreensão', 'perspectiva', 'experiência', 'conhecimento', 'sabedoria'])}. {random.choice(['O conhecimento adquirido', 'A sabedoria revelada', 'A experiência ganha', 'O aprendizado obtido', 'A descoberta feita'])} {random.choice(['se torna acessível', 'se revela', 'ganha vida', 'se conecta', 'se manifesta'])} através desta {random.choice(['exploração cuidadosa', 'investigação atenta', 'observação detalhada', 'exame minucioso', 'mapeamento sistemático'])}. {random.choice(['Rumores de', 'Histórias sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['tesouros escondidos', 'criaturas mágicas', 'locais sagrados', 'pessoas extraordinárias', 'artefatos perdidos'])} {random.choice(['começam a fazer sentido', 'ganham nova perspectiva', 'se tornam relevantes', 'despertam curiosidade', 'chamam atenção'])}. O {random.choice(['ambiente', 'momento', 'local', 'clima', 'ar'])} {random.choice(['muda sutilmente', 'se transforma', 'adquire nova energia', 'revela possibilidades', 'abre caminhos'])}, {random.choice(['sugerindo', 'indicando', 'prometendo', 'anunciando', 'preparando'])} {random.choice(['aventuras emocionantes', 'descobertas importantes', 'encontros significativos', 'desafios únicos', 'recompensas valiosas'])} que {random.choice(['aguardam sua exploração', 'merecem sua atenção', 'precisam de sua coragem', 'exigem sua habilidade', 'recompensarão sua curiosidade'])}."
        ]
        
        # Combinar as três camadas
        narrative = f"Narrativa: {random.choice(environment_descriptions)}\n\nNPCs: {random.choice(object_interactions)}\n\nSistema: {random.choice(consequences)}"
        
        return narrative
    
    def _generate_rich_combat_narrative(self, action: str, context: GameContext) -> str:
        """Gera narrativa rica para combate com 3 camadas"""
        # Extrair inimigo da ação
        enemy = self._extract_enemy_from_action(action)
        
        # Camada 1: Descrição do ambiente de combate
        environment_descriptions = [
            f"O ar em {context.current_location} {random.choice(['se torna pesado', 'se carrega de tensão', 'se enche de energia', 'se transforma', 'se intensifica'])} com a {random.choice(['promessa', 'ameaça', 'realidade', 'presença', 'aura'])} do combate. {random.choice(['Sons de', 'Ecos de', 'Ritmos de'])} {random.choice(['metal contra metal', 'passos rápidos', 'respiração pesada', 'gritos de batalha', 'movimento constante'])} {random.choice(['preenchem o ambiente', 'ecoam ao redor', 'criam uma sinfonia de guerra', 'estimulam os sentidos', 'chamam atenção'])}. A {random.choice(['luz', 'energia', 'aura', 'presença'])} {random.choice(['dança', 'pulsa', 'brilha', 'irradia', 'emanar'])} com {random.choice(['intensidade mortal', 'poder destrutivo', 'energia selvagem', 'força bruta', 'determinação feroz'])}. {random.choice(['Cada movimento', 'Cada respiração', 'Cada momento', 'Cada instante'])} {random.choice(['carrega', 'transporta', 'contém', 'revela', 'expressa'])} o {random.choice(['peso da vida e da morte', 'poder da determinação', 'energia da sobrevivência', 'força da vontade', 'essência do combate'])}.",
            
            f"O {context.current_location} {random.choice(['se transforma', 'adquire nova dimensão', 'ganha vida própria', 'se torna mais intenso', 'se revela mais perigoso'])} como {random.choice(['arena de combate', 'campo de batalha', 'palco de confronto', 'terreno de guerra', 'espaço de luta'])}. {random.choice(['Elementos', 'Detalhes', 'Aspectos', 'Características', 'Qualidades'])} que antes passavam despercebidos {random.choice(['ganham nova relevância', 'se tornam significativos', 'chamam atenção', 'revelam sua importância', 'despertam interesse'])} como {random.choice(['cobertura potencial', 'vantagem tática', 'desvantagem estratégica', 'oportunidade de movimento', 'ponto de fuga'])}. {random.choice(['Aromas de', 'Fragrâncias de', 'Cheiros de'])} {random.choice(['suor e determinação', 'metal e sangue', 'pó e movimento', 'medo e coragem', 'morte e vida'])} {random.choice(['preenchem o ar', 'invadem seus sentidos', 'estimulam sua adrenalina', 'transportam você para o momento', 'criam uma atmosfera única'])}.",
            
            f"Em {context.current_location}, o {random.choice(['momento', 'espaço', 'tempo', 'ambiente'])} {random.choice(['se expande', 'se contrai', 'se transforma', 'se concentra', 'se intensifica'])} para {random.choice(['acomodar', 'celebrar', 'destacar', 'reforçar', 'amplificar'])} a {random.choice(['intensidade', 'perigo', 'emoção', 'drama', 'realidade'])} do combate que {random.choice(['se desenrola', 'se desenvolve', 'ganha vida', 'se torna mais feroz', 'adquire dimensões'])}. {random.choice(['Sons de', 'Ecos de', 'Ritmos de'])} {random.choice(['movimento rápido', 'respiração pesada', 'metal contra metal', 'gritos de determinação', 'passos táticos'])} {random.choice(['ecoam ao redor', 'preenchem o espaço', 'criam uma sinfonia', 'estimulam os sentidos', 'chamam atenção'])}. A {random.choice(['luz', 'energia', 'aura', 'presença'])} {random.choice(['dança', 'pulsa', 'brilha', 'irradia', 'emanar'])} com {random.choice(['intensidade mortal', 'poder destrutivo', 'energia selvagem', 'força bruta', 'determinação feroz'])}."
        ]
        
        # Camada 2: Interações de combate
        combat_interactions = [
            f"Você {random.choice(['se posiciona', 'se prepara', 'se concentra', 'se foca', 'se alinha'])} para o combate com {random.choice(['determinação feroz', 'coragem inabalável', 'habilidade refinada', 'experiência acumulada', 'instinto aguçado'])}. Seus {random.choice(['músculos', 'sentidos', 'reflexos', 'instintos', 'habilidades'])} {random.choice(['se tensionam', 'se aguçam', 'se refinam', 'se intensificam', 'se tornam mais sensíveis'])} para {random.choice(['a ação que se aproxima', 'o perigo iminente', 'a batalha que se desenrola', 'o confronto que se desenvolve', 'o desafio que se apresenta'])}. O {enemy} {random.choice(['responde', 'reage', 'se adapta', 'se prepara', 'se posiciona'])} com {random.choice(['agressão selvagem', 'cautela calculada', 'movimento rápido', 'força bruta', 'estratégia refinada'])}. {random.choice(['Cada movimento', 'Cada respiração', 'Cada momento', 'Cada instante'])} {random.choice(['carrega', 'transporta', 'contém', 'revela', 'expressa'])} o {random.choice(['peso da vida e da morte', 'poder da determinação', 'energia da sobrevivência', 'força da vontade', 'essência do combate'])}.",
            
            f"Ao {random.choice(['se envolver', 'se dedicar', 'se concentrar', 'se focar', 'se alinhar'])} no combate, você {random.choice(['revela', 'demonstra', 'expressa', 'mostra', 'exibe'])} {random.choice(['habilidades refinadas', 'experiência acumulada', 'coragem inabalável', 'determinação feroz', 'instinto aguçado'])} que {random.choice(['impressionam', 'surpreendem', 'inspiram', 'motivam', 'estimulam'])}. O {enemy} {random.choice(['reconhece', 'respeita', 'tem', 'demonstra', 'expressa'])} {random.choice(['sua habilidade', 'sua determinação', 'sua coragem', 'sua experiência', 'seu poder'])} com {random.choice(['agressão renovada', 'cautela aumentada', 'movimento mais rápido', 'força mais intensa', 'estratégia mais refinada'])}. {random.choice(['Cada golpe', 'Cada esquiva', 'Cada movimento', 'Cada ação', 'Cada reação'])} {random.choice(['revela', 'demonstra', 'expressa', 'mostra', 'exibe'])} {random.choice(['a intensidade do momento', 'a seriedade da situação', 'a realidade do perigo', 'a importância da batalha', 'a essência do combate'])}.",
            
            f"O {enemy} {random.choice(['se revela', 'se desdobra', 'se manifesta', 'se apresenta', 'se expõe'])} como {random.choice(['um oponente formidável', 'uma ameaça real', 'um desafio significativo', 'um adversário digno', 'um inimigo perigoso'])} que {random.choice(['merece respeito', 'exige atenção', 'requer habilidade', 'demanda determinação', 'precisa de estratégia'])}. Sua {random.choice(['presença', 'energia', 'aura', 'voz', 'disposição'])} {random.choice(['transmite', 'revela', 'expressa', 'demonstra', 'mostra'])} {random.choice(['poder destrutivo', 'agressão selvagem', 'determinação feroz', 'habilidade refinada', 'experiência acumulada'])}. {random.choice(['Cada movimento', 'Cada ação', 'Cada reação', 'Cada golpe', 'Cada esquiva'])} {random.choice(['revela', 'demonstra', 'expressa', 'mostra', 'exibe'])} {random.choice(['a intensidade do momento', 'a seriedade da situação', 'a realidade do perigo', 'a importância da batalha', 'a essência do combate'])}."
        ]
        
        # Camada 3: Consequências e ganchos
        consequences = [
            f"Este combate {random.choice(['abre portas', 'cria oportunidades', 'estabelece conexões', 'revela possibilidades', 'inicia uma jornada'])} que {random.choice(['mudará sua perspectiva', 'transformará sua jornada', 'revelará verdades ocultas', 'criará novas possibilidades', 'despertará seu potencial'])}. {random.choice(['Habilidades refinadas', 'Experiência acumulada', 'Coragem demonstrada', 'Determinação provada', 'Poder revelado'])} {random.choice(['emergem', 'se revelam', 'ganham relevância', 'despertam interesse', 'chamam atenção'])} através desta {random.choice(['batalha intensa', 'confronto feroz', 'luta determinada', 'combate estratégico', 'guerra de vontades'])}. O {random.choice(['conhecimento', 'sabedoria', 'experiência', 'aprendizado'])} {random.choice(['que você adquire', 'que se revela', 'que se manifesta', 'que se materializa'])} {random.choice(['se tornará valioso', 'provará ser essencial', 'revelará sua importância', 'demonstrará seu poder', 'confirmará sua relevância'])} em {random.choice(['momentos futuros', 'desafios por vir', 'aventuras aguardando', 'mistérios desvendando', 'descobertas importantes'])}.",
            
            f"O momento {random.choice(['se transforma', 'adquire nova dimensão', 'ganha significado especial', 'revela possibilidades', 'abre caminhos'])} quando {random.choice(['habilidades refinadas', 'experiência acumulada', 'coragem demonstrada', 'determinação provada', 'poder revelado'])} {random.choice(['se entrelaçam', 'se conectam', 'se revelam', 'se manifestam', 'se materializam'])} com sua {random.choice(['vontade', 'determinação', 'coragem', 'habilidade', 'experiência'])}. {random.choice(['Histórias de', 'Rumores sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['guerreiros lendários', 'batalhas épicas', 'vitórias impossíveis', 'derrotas honrosas', 'combates memoráveis'])} {random.choice(['ganham nova vida', 'se tornam relevantes', 'despertam interesse', 'chamam atenção', 'se revelam importantes'])}. Esta {random.choice(['batalha', 'luta', 'combate', 'confronto', 'guerra'])} {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} uma {random.choice(['base sólida', 'fundação forte', 'ponte duradoura', 'ligação significativa', 'relacionamento valioso'])} para {random.choice(['futuras batalhas', 'desafios maiores', 'conquistas épicas', 'vitórias memoráveis', 'momentos de glória'])}.",
            
            f"Esta batalha {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} algo {random.choice(['especial', 'único', 'poderoso', 'significativo', 'transformador'])} em sua {random.choice(['compreensão', 'perspectiva', 'experiência', 'conhecimento', 'sabedoria'])}. {random.choice(['O conhecimento adquirido', 'A sabedoria revelada', 'A experiência ganha', 'O aprendizado obtido', 'A descoberta feita'])} {random.choice(['se torna acessível', 'se revela', 'ganha vida', 'se conecta', 'se manifesta'])} através desta {random.choice(['batalha intensa', 'confronto feroz', 'luta determinada', 'combate estratégico', 'guerra de vontades'])}. {random.choice(['Rumores de', 'Histórias sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['guerreiros lendários', 'batalhas épicas', 'vitórias impossíveis', 'derrotas honrosas', 'combates memoráveis'])} {random.choice(['começam a fazer sentido', 'ganham nova perspectiva', 'se tornam relevantes', 'despertam curiosidade', 'chamam atenção'])}. O {random.choice(['ambiente', 'momento', 'local', 'clima', 'ar'])} {random.choice(['muda sutilmente', 'se transforma', 'adquire nova energia', 'revela possibilidades', 'abre caminhos'])}, {random.choice(['sugerindo', 'indicando', 'prometendo', 'anunciando', 'preparando'])} {random.choice(['aventuras emocionantes', 'descobertas importantes', 'encontros significativos', 'desafios únicos', 'recompensas valiosas'])} que {random.choice(['aguardam sua exploração', 'merecem sua atenção', 'precisam de sua coragem', 'exigem sua habilidade', 'recompensarão sua determinação'])}."
        ]
        
        # Combinar as três camadas
        narrative = f"Narrativa: {random.choice(environment_descriptions)}\n\nNPCs: {random.choice(combat_interactions)}\n\nSistema: {random.choice(consequences)}"
        
        return narrative
    
    def _generate_rich_magic_narrative(self, action: str, context: GameContext) -> str:
        """Gera narrativa rica para magia com 3 camadas"""
        # Extrair tipo de magia da ação
        magic_type = self._extract_magic_type(action)
        
        # Camada 1: Descrição do ambiente mágico
        environment_descriptions = [
            f"O ar em {context.current_location} {random.choice(['se carrega', 'se enche', 'se satura', 'se impregna', 'se preenche'])} com {random.choice(['energia arcana', 'poder místico', 'força mágica', 'essência divina', 'magia primordial'])} que {random.choice(['pulsa', 'dança', 'brilha', 'irradia', 'emanar'])} com {random.choice(['intensidade crescente', 'poder avassalador', 'beleza sobrenatural', 'força transformadora', 'energia renovadora'])}. {random.choice(['Partículas', 'Fragmentos', 'Elementos', 'Componentes', 'Aspectos'])} de {random.choice(['magia antiga', 'poder ancestral', 'energia primordial', 'força divina', 'essência mística'])} {random.choice(['dançam', 'pulsam', 'brilham', 'irradiam', 'emanar'])} ao seu redor, {random.choice(['criando', 'formando', 'gerando', 'produzindo', 'manifestando'])} {random.choice(['padrões complexos', 'formas etéreas', 'estruturas mágicas', 'geometrias sagradas', 'símbolos antigos'])}. A {random.choice(['luz', 'energia', 'aura', 'presença'])} {random.choice(['se transforma', 'se intensifica', 'se concentra', 'se expande', 'se manifesta'])} com {random.choice(['cores sobrenaturais', 'brilho místico', 'aura divina', 'energia primordial', 'poder ancestral'])}.",
            
            f"O {context.current_location} {random.choice(['se transforma', 'adquire nova dimensão', 'ganha vida própria', 'se torna sagrado', 'se revela místico'])} como {random.choice(['portal para o sobrenatural', 'canal para o divino', 'ponte para o místico', 'vórtice de poder', 'nexo de energia'])}. {random.choice(['Elementos', 'Detalhes', 'Aspectos', 'Características', 'Qualidades'])} que antes passavam despercebidos {random.choice(['ganham nova relevância', 'se tornam significativos', 'chamam atenção', 'revelam sua importância', 'despertam interesse'])} como {random.choice(['canais de poder', 'vórtices de energia', 'pontos de força', 'nexos mágicos', 'portais sobrenaturais'])}. {random.choice(['Aromas de', 'Fragrâncias de', 'Cheiros de'])} {random.choice(['magia antiga', 'poder ancestral', 'energia primordial', 'força divina', 'essência mística'])} {random.choice(['preenchem o ar', 'invadem seus sentidos', 'estimulam sua imaginação', 'transportam você para outro plano', 'criam uma atmosfera única'])}.",
            
            f"Em {context.current_location}, o {random.choice(['momento', 'espaço', 'tempo', 'ambiente'])} {random.choice(['se expande', 'se contrai', 'se transforma', 'se concentra', 'se intensifica'])} para {random.choice(['acomodar', 'celebrar', 'destacar', 'reforçar', 'amplificar'])} a {random.choice(['presença', 'poder', 'energia', 'aura', 'essência'])} da magia que {random.choice(['se manifesta', 'se materializa', 'se revela', 'se desdobra', 'se apresenta'])}. {random.choice(['Sons de', 'Ecos de', 'Ritmos de'])} {random.choice(['poder arcano', 'energia mística', 'força divina', 'magia primordial', 'essência ancestral'])} {random.choice(['ecoam ao redor', 'preenchem o espaço', 'criam uma sinfonia', 'estimulam os sentidos', 'chamam atenção'])}. A {random.choice(['luz', 'energia', 'aura', 'presença'])} {random.choice(['dança', 'pulsa', 'brilha', 'irradia', 'emanar'])} com {random.choice(['intensidade sobrenatural', 'poder avassalador', 'beleza divina', 'força transformadora', 'energia renovadora'])}."
        ]
        
        # Camada 2: Interações mágicas
        magic_interactions = [
            f"Suas mãos {random.choice(['brilham', 'pulsam', 'cintilam', 'irradiam', 'emanar'])} com {random.choice(['energia arcana', 'poder místico', 'força mágica', 'essência divina', 'magia primordial'])} que {random.choice(['flui', 'pulsa', 'irradia', 'emanar', 'se manifesta'])} através de você com {random.choice(['intensidade crescente', 'poder avassalador', 'beleza sobrenatural', 'força transformadora', 'energia renovadora'])}. {random.choice(['Partículas', 'Fragmentos', 'Elementos', 'Componentes', 'Aspectos'])} de {random.choice(['magia antiga', 'poder ancestral', 'energia primordial', 'força divina', 'essência mística'])} {random.choice(['dançam', 'pulsam', 'brilham', 'irradiam', 'emanar'])} ao seu redor, {random.choice(['criando', 'formando', 'gerando', 'produzindo', 'manifestando'])} {random.choice(['padrões complexos', 'formas etéreas', 'estruturas mágicas', 'geometrias sagradas', 'símbolos antigos'])}. O {magic_type} {random.choice(['se manifesta', 'se materializa', 'se revela', 'se desdobra', 'se apresenta'])} com {random.choice(['poder avassalador', 'beleza sobrenatural', 'força transformadora', 'energia renovadora', 'essência divina'])}.",
            
            f"Ao {random.choice(['invocar', 'canalizar', 'manifestar', 'liberar', 'conjurar'])} a magia, você {random.choice(['se conecta', 'se alinha', 'se sintoniza', 'se harmoniza', 'se integra'])} com {random.choice(['forças primordiais', 'energias ancestrais', 'poderes divinos', 'essências místicas', 'magias antigas'])} que {random.choice(['pulsam', 'dançam', 'brilham', 'irradiam', 'emanar'])} através do {random.choice(['cosmos', 'universo', 'plano astral', 'reino divino', 'esfera mágica'])}. {random.choice(['Cada gesto', 'Cada palavra', 'Cada pensamento', 'Cada movimento', 'Cada respiração'])} {random.choice(['carrega', 'transporta', 'contém', 'revela', 'expressa'])} o {random.choice(['poder da magia', 'energia do cosmos', 'força do universo', 'essência divina', 'magia primordial'])}. O {magic_type} {random.choice(['se manifesta', 'se materializa', 'se revela', 'se desdobra', 'se apresenta'])} com {random.choice(['poder avassalador', 'beleza sobrenatural', 'força transformadora', 'energia renovadora', 'essência divina'])}.",
            
            f"Você {random.choice(['se torna', 'se transforma', 'se manifesta', 'se revela', 'se apresenta'])} como {random.choice(['canal de poder', 'vórtice de energia', 'portal mágico', 'nexo de força', 'ponte sobrenatural'])} através do qual {random.choice(['magia antiga', 'poder ancestral', 'energia primordial', 'força divina', 'essência mística'])} {random.choice(['flui', 'pulsa', 'irradia', 'emanar', 'se manifesta'])}. {random.choice(['Cada movimento', 'Cada gesto', 'Cada palavra', 'Cada pensamento', 'Cada respiração'])} {random.choice(['carrega', 'transporta', 'contém', 'revela', 'expressa'])} o {random.choice(['poder da magia', 'energia do cosmos', 'força do universo', 'essência divina', 'magia primordial'])}. O {magic_type} {random.choice(['se manifesta', 'se materializa', 'se revela', 'se desdobra', 'se apresenta'])} com {random.choice(['poder avassalador', 'beleza sobrenatural', 'força transformadora', 'energia renovadora', 'essência divina'])}."
        ]
        
        # Camada 3: Consequências e ganchos
        consequences = [
            f"Esta manifestação mágica {random.choice(['abre portas', 'cria oportunidades', 'estabelece conexões', 'revela possibilidades', 'inicia uma jornada'])} que {random.choice(['mudará sua perspectiva', 'transformará sua jornada', 'revelará verdades ocultas', 'criará novas possibilidades', 'despertará seu potencial'])}. {random.choice(['Poderes ocultos', 'Energias ancestrais', 'Forças divinas', 'Magias antigas', 'Essências místicas'])} {random.choice(['emergem', 'se revelam', 'ganham relevância', 'despertam interesse', 'chamam atenção'])} através desta {random.choice(['manifestação mágica', 'invocação divina', 'canalização de poder', 'liberação de energia', 'conjuração arcana'])}. O {random.choice(['conhecimento', 'sabedoria', 'experiência', 'aprendizado'])} {random.choice(['que você adquire', 'que se revela', 'que se manifesta', 'que se materializa'])} {random.choice(['se tornará valioso', 'provará ser essencial', 'revelará sua importância', 'demonstrará seu poder', 'confirmará sua relevância'])} em {random.choice(['momentos futuros', 'desafios por vir', 'aventuras aguardando', 'mistérios desvendando', 'descobertas importantes'])}.",
            
            f"O momento {random.choice(['se transforma', 'adquire nova dimensão', 'ganha significado especial', 'revela possibilidades', 'abre caminhos'])} quando {random.choice(['poderes ocultos', 'energias ancestrais', 'forças divinas', 'magias antigas', 'essências místicas'])} {random.choice(['se entrelaçam', 'se conectam', 'se revelam', 'se manifestam', 'se materializam'])} com sua {random.choice(['vontade', 'determinação', 'coragem', 'habilidade', 'experiência'])}. {random.choice(['Histórias de', 'Rumores sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['magos lendários', 'feitiços épicos', 'poderes impossíveis', 'energias divinas', 'artefatos mágicos'])} {random.choice(['ganham nova vida', 'se tornam relevantes', 'despertam interesse', 'chamam atenção', 'se revelam importantes'])}. Esta {random.choice(['manifestação', 'invocação', 'canalização', 'liberação', 'conjuração'])} {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} uma {random.choice(['base sólida', 'fundação forte', 'ponte duradoura', 'ligação significativa', 'relacionamento valioso'])} para {random.choice(['futuras manifestações', 'poderes maiores', 'energias divinas', 'magias épicas', 'momentos de poder'])}.",
            
            f"Esta magia {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} algo {random.choice(['especial', 'único', 'poderoso', 'significativo', 'transformador'])} em sua {random.choice(['compreensão', 'perspectiva', 'experiência', 'conhecimento', 'sabedoria'])}. {random.choice(['O conhecimento adquirido', 'A sabedoria revelada', 'A experiência ganha', 'O aprendizado obtido', 'A descoberta feita'])} {random.choice(['se torna acessível', 'se revela', 'ganha vida', 'se conecta', 'se manifesta'])} através desta {random.choice(['manifestação mágica', 'invocação divina', 'canalização de poder', 'liberação de energia', 'conjuração arcana'])}. {random.choice(['Rumores de', 'Histórias sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['magos lendários', 'feitiços épicos', 'poderes impossíveis', 'energias divinas', 'artefatos mágicos'])} {random.choice(['começam a fazer sentido', 'ganham nova perspectiva', 'se tornam relevantes', 'despertam curiosidade', 'chamam atenção'])}. O {random.choice(['ambiente', 'momento', 'local', 'clima', 'ar'])} {random.choice(['muda sutilmente', 'se transforma', 'adquire nova energia', 'revela possibilidades', 'abre caminhos'])}, {random.choice(['sugerindo', 'indicando', 'prometendo', 'anunciando', 'preparando'])} {random.choice(['aventuras emocionantes', 'descobertas importantes', 'encontros significativos', 'desafios únicos', 'recompensas valiosas'])} que {random.choice(['aguardam sua exploração', 'merecem sua atenção', 'precisam de sua coragem', 'exigem sua habilidade', 'recompensarão sua magia'])}."
        ]
        
        # Combinar as três camadas
        narrative = f"Narrativa: {random.choice(environment_descriptions)}\n\nNPCs: {random.choice(magic_interactions)}\n\nSistema: {random.choice(consequences)}"
        
        return narrative
    
    def _generate_rich_movement_narrative(self, action: str, context: GameContext) -> str:
        """Gera narrativa rica para movimento com 3 camadas"""
        # Extrair destino da ação
        destination = self._extract_destination_from_action(action)
        
        # Camada 1: Descrição do ambiente durante o movimento
        environment_descriptions = [
            f"Conforme você {random.choice(['se move', 'caminha', 'avança', 'se dirige', 'navega'])} através de {context.current_location}, o {random.choice(['ambiente', 'local', 'espaço', 'lugar', 'território'])} {random.choice(['se transforma', 'adquire nova dimensão', 'ganha vida própria', 'se revela', 'se desdobra'])} com {random.choice(['cada passo', 'cada movimento', 'cada momento', 'cada descoberta', 'cada observação'])}. {random.choice(['Elementos', 'Detalhes', 'Aspectos', 'Características', 'Qualidades'])} que antes passavam despercebidos {random.choice(['ganham nova relevância', 'se tornam significativos', 'chamam atenção', 'revelam sua importância', 'despertam interesse'])}. {random.choice(['Aromas de', 'Fragrâncias de', 'Cheiros de'])} {random.choice(['história em movimento', 'vida em evolução', 'tempo fluindo', 'energia pulsante', 'experiência acumulada'])} {random.choice(['preenchem o ar', 'invadem seus sentidos', 'estimulam sua imaginação', 'transportam você no tempo', 'criam uma atmosfera única'])}. {random.choice(['Sons de', 'Ecos de', 'Ritmos de'])} {random.choice(['vida em movimento', 'atividade constante', 'tempo fluindo', 'história se desenrolando', 'energia pulsante'])} {random.choice(['ecoam ao redor', 'preenchem o espaço', 'criam uma sinfonia', 'estimulam os sentidos', 'chamam atenção'])}.",
            
            f"O {context.current_location} {random.choice(['se revela', 'se desdobra', 'se manifesta', 'se apresenta', 'se expõe'])} diante de seus olhos com {random.choice(['riqueza de detalhes', 'profundidade de história', 'complexidade de estrutura', 'beleza de design', 'mistério de origens'])} que {random.choice(['capturam sua atenção', 'estimulam sua curiosidade', 'despertam sua imaginação', 'chamam sua observação', 'merecem sua exploração'])}. {random.choice(['Cada canto', 'Cada detalhe', 'Cada elemento', 'Cada aspecto', 'Cada característica'])} {random.choice(['conta uma história', 'revela um segredo', 'esconde um mistério', 'guarda uma memória', 'carrega uma tradição'])}. {random.choice(['Aromas de', 'Fragrâncias de', 'Cheiros de'])} {random.choice(['história antiga', 'vida cotidiana', 'atividade constante', 'tranquilidade preservada', 'energia pulsante'])} {random.choice(['preenchem o ar', 'invadem seus sentidos', 'estimulam sua imaginação', 'transportam você no tempo', 'criam uma atmosfera única'])}. {random.choice(['Sons de', 'Ecos de', 'Ritmos de'])} {random.choice(['vida em movimento', 'atividade constante', 'tranquilidade preservada', 'história se desenrolando', 'tempo fluindo'])} {random.choice(['ecoam ao redor', 'preenchem o espaço', 'criam uma sinfonia', 'estimulam os sentidos', 'chamam atenção'])}.",
            
            f"Em {context.current_location}, o {random.choice(['momento', 'espaço', 'tempo', 'ambiente'])} {random.choice(['se expande', 'se contrai', 'se transforma', 'se concentra', 'se intensifica'])} para {random.choice(['acomodar', 'celebrar', 'destacar', 'reforçar', 'amplificar'])} a {random.choice(['riqueza', 'profundidade', 'significado', 'importância', 'beleza'])} da jornada que {random.choice(['se desenrola', 'se desenvolve', 'ganha vida', 'se torna mais rica', 'adquire dimensões'])}. {random.choice(['Sons de', 'Ecos de', 'Ritmos de'])} {random.choice(['vida em movimento', 'atividade constante', 'tempo fluindo', 'história se desenrolando', 'energia pulsante'])} {random.choice(['ecoam ao redor', 'preenchem o espaço', 'criam uma sinfonia', 'estimulam os sentidos', 'chamam atenção'])}. A {random.choice(['luz', 'energia', 'aura', 'presença'])} {random.choice(['dança', 'pulsa', 'brilha', 'irradia', 'emanar'])} com {random.choice(['intensidade renovada', 'vida própria', 'significado especial', 'beleza única', 'poder transformador'])}."
        ]
        
        # Camada 2: Interações durante o movimento
        movement_interactions = [
            f"Seus {random.choice(['passos', 'movimentos', 'gestos', 'ações', 'movimentos'])} {random.choice(['ecoam', 'ressoam', 'soam', 'fazem barulho', 'criam ritmo'])} através do {random.choice(['ambiente', 'local', 'espaço', 'lugar', 'território'])} enquanto você {random.choice(['observa', 'nota', 'percebe', 'descobre', 'explora'])} {random.choice(['novos detalhes', 'aspectos ocultos', 'elementos sutis', 'características especiais', 'segredos guardados'])} que {random.choice(['emergem', 'se revelam', 'ganham vida', 'chamam atenção', 'despertam interesse'])}. {random.choice(['Cada movimento', 'Cada passo', 'Cada gesto', 'Cada ação', 'Cada momento'])} {random.choice(['carrega', 'transporta', 'contém', 'revela', 'expressa'])} o {random.choice(['peso da experiência', 'poder da descoberta', 'energia da exploração', 'força da curiosidade', 'essência da jornada'])}. O {destination or context.current_location} {random.choice(['se aproxima', 'se revela', 'se manifesta', 'se apresenta', 'se expõe'])} com {random.choice(['promessas de aventura', 'promessas de descoberta', 'promessas de mistério', 'promessas de experiência', 'promessas de conhecimento'])}.",
            
            f"Ao {random.choice(['se mover', 'caminhar', 'avançar', 'se dirigir', 'navegar'])} através do {context.current_location}, você {random.choice(['se conecta', 'se alinha', 'se sintoniza', 'se harmoniza', 'se integra'])} com {random.choice(['o ritmo do lugar', 'a energia do ambiente', 'a vida do local', 'a história do território', 'a essência do espaço'])}. {random.choice(['Cada passo', 'Cada movimento', 'Cada gesto', 'Cada ação', 'Cada momento'])} {random.choice(['revela', 'demonstra', 'expressa', 'mostra', 'exibe'])} {random.choice(['a riqueza da experiência', 'a profundidade da descoberta', 'a intensidade da exploração', 'a beleza da jornada', 'a importância do momento'])}. O {destination or context.current_location} {random.choice(['se revela', 'se desdobra', 'se manifesta', 'se apresenta', 'se expõe'])} como {random.choice(['um destino promissor', 'uma oportunidade única', 'uma experiência valiosa', 'uma descoberta importante', 'uma aventura emocionante'])}.",
            
            f"Conforme você {random.choice(['navega', 'explora', 'descobre', 'mapeia', 'percorre'])} o {context.current_location}, {random.choice(['novos horizontes', 'novas possibilidades', 'novas descobertas', 'novas experiências', 'novas aventuras'])} {random.choice(['se abrem', 'se revelam', 'se manifestam', 'se apresentam', 'se expõem'])} diante de seus olhos. {random.choice(['Cada movimento', 'Cada passo', 'Cada gesto', 'Cada ação', 'Cada momento'])} {random.choice(['carrega', 'transporta', 'contém', 'revela', 'expressa'])} o {random.choice(['peso da experiência', 'poder da descoberta', 'energia da exploração', 'força da curiosidade', 'essência da jornada'])}. O {destination or context.current_location} {random.choice(['se revela', 'se desdobra', 'se manifesta', 'se apresenta', 'se expõe'])} como {random.choice(['um destino promissor', 'uma oportunidade única', 'uma experiência valiosa', 'uma descoberta importante', 'uma aventura emocionante'])}."
        ]
        
        # Camada 3: Consequências e ganchos
        consequences = [
            f"Este movimento {random.choice(['abre portas', 'cria oportunidades', 'estabelece conexões', 'revela possibilidades', 'inicia uma jornada'])} que {random.choice(['mudará sua perspectiva', 'transformará sua jornada', 'revelará verdades ocultas', 'criará novas possibilidades', 'despertará seu potencial'])}. {random.choice(['Novos horizontes', 'Novas possibilidades', 'Novas descobertas', 'Novas experiências', 'Novas aventuras'])} {random.choice(['emergem', 'se revelam', 'ganham relevância', 'despertam interesse', 'chamam atenção'])} através desta {random.choice(['jornada de descoberta', 'exploração cuidadosa', 'navegação atenta', 'movimento determinado', 'caminhada curiosa'])}. O {random.choice(['conhecimento', 'sabedoria', 'experiência', 'aprendizado'])} {random.choice(['que você adquire', 'que se revela', 'que se manifesta', 'que se materializa'])} {random.choice(['se tornará valioso', 'provará ser essencial', 'revelará sua importância', 'demonstrará seu poder', 'confirmará sua relevância'])} em {random.choice(['momentos futuros', 'desafios por vir', 'aventuras aguardando', 'mistérios desvendando', 'descobertas importantes'])}.",
            
            f"O momento {random.choice(['se transforma', 'adquire nova dimensão', 'ganha significado especial', 'revela possibilidades', 'abre caminhos'])} quando {random.choice(['novos horizontes', 'novas possibilidades', 'novas descobertas', 'novas experiências', 'novas aventuras'])} {random.choice(['se entrelaçam', 'se conectam', 'se revelam', 'se manifestam', 'se materializam'])} com sua {random.choice(['curiosidade', 'experiência', 'perspectiva', 'energia', 'presença'])}. {random.choice(['Histórias de', 'Rumores sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['terras distantes', 'criaturas lendárias', 'artefatos perdidos', 'pessoas extraordinárias', 'locais sagrados'])} {random.choice(['ganham nova vida', 'se tornam relevantes', 'despertam interesse', 'chamam atenção', 'se revelam importantes'])}. Esta {random.choice(['jornada', 'exploração', 'descoberta', 'navegação', 'movimento'])} {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} uma {random.choice(['base sólida', 'fundação forte', 'ponte duradoura', 'ligação significativa', 'relacionamento valioso'])} para {random.choice(['futuras jornadas', 'explorações mais profundas', 'descobertas conjuntas', 'experiências enriquecedoras', 'momentos significativos'])}.",
            
            f"Esta jornada {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} algo {random.choice(['especial', 'único', 'poderoso', 'significativo', 'transformador'])} em sua {random.choice(['compreensão', 'perspectiva', 'experiência', 'conhecimento', 'sabedoria'])}. {random.choice(['O conhecimento adquirido', 'A sabedoria revelada', 'A experiência ganha', 'O aprendizado obtido', 'A descoberta feita'])} {random.choice(['se torna acessível', 'se revela', 'ganha vida', 'se conecta', 'se manifesta'])} através desta {random.choice(['jornada de descoberta', 'exploração cuidadosa', 'navegação atenta', 'movimento determinado', 'caminhada curiosa'])}. {random.choice(['Rumores de', 'Histórias sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['tesouros escondidos', 'criaturas mágicas', 'locais sagrados', 'pessoas extraordinárias', 'artefatos perdidos'])} {random.choice(['começam a fazer sentido', 'ganham nova perspectiva', 'se tornam relevantes', 'despertam curiosidade', 'chamam atenção'])}. O {random.choice(['ambiente', 'momento', 'local', 'clima', 'ar'])} {random.choice(['muda sutilmente', 'se transforma', 'adquire nova energia', 'revela possibilidades', 'abre caminhos'])}, {random.choice(['sugerindo', 'indicando', 'prometendo', 'anunciando', 'preparando'])} {random.choice(['aventuras emocionantes', 'descobertas importantes', 'encontros significativos', 'desafios únicos', 'recompensas valiosas'])} que {random.choice(['aguardam sua exploração', 'merecem sua atenção', 'precisam de sua coragem', 'exigem sua habilidade', 'recompensarão sua curiosidade'])}."
        ]
        
        # Combinar as três camadas
        narrative = f"Narrativa: {random.choice(environment_descriptions)}\n\nNPCs: {random.choice(movement_interactions)}\n\nSistema: {random.choice(consequences)}"
        
        return narrative
    
    def _generate_rich_generic_narrative(self, action: str, context: GameContext) -> str:
        """Gera narrativa rica genérica para ações não classificadas com 3 camadas"""
        npc = self._find_or_create_npc_for_action(action, context)
        
        # Camada 1: Descrição do ambiente
        environment_descriptions = [
            f"O ambiente em {context.current_location} {random.choice(['responde', 'reage', 'se adapta', 'se transforma', 'se manifesta'])} à sua {random.choice(['presença', 'ação', 'energia', 'aura', 'determinação'])} de forma {random.choice(['misteriosa e intrigante', 'poderosa e transformadora', 'suave e acolhedora', 'energética e estimulante', 'profunda e significativa'])}. {random.choice(['Elementos', 'Detalhes', 'Aspectos', 'Características', 'Qualidades'])} que antes passavam despercebidos {random.choice(['ganham nova relevância', 'se tornam significativos', 'chamam atenção', 'revelam sua importância', 'despertam interesse'])}. {random.choice(['Aromas de', 'Fragrâncias de', 'Cheiros de'])} {random.choice(['possibilidade', 'oportunidade', 'aventura', 'descoberta', 'mistério'])} {random.choice(['preenchem o ar', 'invadem seus sentidos', 'estimulam sua imaginação', 'transportam você para outro lugar', 'criam uma atmosfera única'])}. {random.choice(['Sons de', 'Ecos de', 'Ritmos de'])} {random.choice(['vida em movimento', 'atividade constante', 'tempo fluindo', 'história se desenrolando', 'energia pulsante'])} {random.choice(['ecoam ao redor', 'preenchem o espaço', 'criam uma sinfonia', 'estimulam os sentidos', 'chamam atenção'])}.",
            
            f"Em {context.current_location}, o {random.choice(['momento', 'espaço', 'tempo', 'ambiente'])} {random.choice(['se expande', 'se contrai', 'se transforma', 'se concentra', 'se intensifica'])} para {random.choice(['acomodar', 'celebrar', 'destacar', 'reforçar', 'amplificar'])} a {random.choice(['riqueza', 'profundidade', 'significado', 'importância', 'beleza'])} da sua {random.choice(['ação', 'presença', 'energia', 'determinação', 'curiosidade'])}. {random.choice(['Cada detalhe', 'Cada aspecto', 'Cada elemento', 'Cada característica', 'Cada qualidade'])} {random.choice(['se torna', 'se revela', 'se mostra', 'se apresenta', 'se expõe'])} {random.choice(['significativo', 'importante', 'relevante', 'interessante', 'valioso'])}. {random.choice(['Aromas de', 'Fragrâncias de', 'Cheiros de'])} {random.choice(['história antiga', 'vida cotidiana', 'atividade constante', 'tranquilidade preservada', 'energia pulsante'])} {random.choice(['preenchem o ar', 'invadem seus sentidos', 'estimulam sua imaginação', 'transportam você no tempo', 'criam uma atmosfera única'])}.",
            
            f"O {context.current_location} {random.choice(['se revela', 'se desdobra', 'se manifesta', 'se apresenta', 'se expõe'])} diante de seus olhos com {random.choice(['riqueza de detalhes', 'profundidade de história', 'complexidade de estrutura', 'beleza de design', 'mistério de origens'])} que {random.choice(['capturam sua atenção', 'estimulam sua curiosidade', 'despertam sua imaginação', 'chamam sua observação', 'merecem sua exploração'])}. {random.choice(['Cada canto', 'Cada detalhe', 'Cada elemento', 'Cada aspecto', 'Cada característica'])} {random.choice(['conta uma história', 'revela um segredo', 'esconde um mistério', 'guarda uma memória', 'carrega uma tradição'])}. A {random.choice(['luz', 'energia', 'aura', 'presença'])} {random.choice(['dança', 'pulsa', 'brilha', 'irradia', 'emanar'])} com {random.choice(['intensidade renovada', 'vida própria', 'significado especial', 'beleza única', 'poder transformador'])}."
        ]
        
        # Camada 2: Interações
        interactions = [
            f"Ao {action}, você {random.choice(['sente uma conexão profunda', 'experimenta uma sensação única', 'percebe mudanças sutis', 'observa reações interessantes', 'descobre novas possibilidades'])} com o mundo ao seu redor. {npc['name'] if npc else 'O ambiente'} {random.choice(['responde', 'reage', 'se adapta', 'se transforma', 'se manifesta'])} de forma {random.choice(['misteriosa e intrigante', 'poderosa e transformadora', 'suave e acolhedora', 'energética e estimulante', 'profunda e significativa'])}. {random.choice(['Elementos', 'Detalhes', 'Aspectos', 'Características'])} que antes passavam despercebidos {random.choice(['ganham nova vida', 'se tornam aparentes', 'chamam sua atenção', 'revelam sua importância', 'despertam sua curiosidade'])}.",
            
            f"Você {random.choice(['se envolve', 'se dedica', 'se concentra', 'se foca', 'se alinha'])} na {action} com {random.choice(['determinação feroz', 'coragem inabalável', 'habilidade refinada', 'experiência acumulada', 'instinto aguçado'])}. {npc['name'] if npc else 'O ambiente'} {random.choice(['reconhece', 'respeita', 'tem', 'demonstra', 'expressa'])} {random.choice(['sua habilidade', 'sua determinação', 'sua coragem', 'sua experiência', 'seu poder'])}. {random.choice(['Cada movimento', 'Cada ação', 'Cada reação', 'Cada momento'])} {random.choice(['revela', 'demonstra', 'expressa', 'mostra', 'exibe'])} {random.choice(['a intensidade do momento', 'a seriedade da situação', 'a realidade da experiência', 'a importância da ação', 'a essência da interação'])}.",
            
            f"{npc['name'] if npc else 'O ambiente'} {random.choice(['se revela', 'se desdobra', 'se manifesta', 'se apresenta', 'se expõe'])} como {random.choice(['um elemento ativo', 'uma presença significativa', 'uma força transformadora', 'uma energia vital', 'uma essência importante'])} que {random.choice(['merece respeito', 'exige atenção', 'requer habilidade', 'demanda determinação', 'precisa de compreensão'])}. Sua {random.choice(['presença', 'energia', 'aura', 'voz', 'disposição'])} {random.choice(['transmite', 'revela', 'expressa', 'demonstra', 'mostra'])} {random.choice(['poder transformador', 'energia vital', 'determinação feroz', 'habilidade refinada', 'experiência acumulada'])}."
        ]
        
        # Camada 3: Consequências e ganchos
        consequences = [
            f"Esta {action} {random.choice(['abre portas', 'cria oportunidades', 'estabelece conexões', 'revela possibilidades', 'inicia uma jornada'])} que {random.choice(['mudará sua perspectiva', 'transformará sua jornada', 'revelará verdades ocultas', 'criará novas possibilidades', 'despertará seu potencial'])}. {random.choice(['Novas possibilidades', 'Oportunidades únicas', 'Conexões significativas', 'Segredos antigos', 'Aventuras emocionantes'])} {random.choice(['emergem', 'se revelam', 'ganham relevância', 'despertam interesse', 'chamam atenção'])} através desta {random.choice(['interação significativa', 'ação determinada', 'experiência única', 'momento especial', 'descoberta importante'])}. O {random.choice(['conhecimento', 'sabedoria', 'experiência', 'aprendizado'])} {random.choice(['que você adquire', 'que se revela', 'que se manifesta', 'que se materializa'])} {random.choice(['se tornará valioso', 'provará ser essencial', 'revelará sua importância', 'demonstrará seu poder', 'confirmará sua relevância'])} em {random.choice(['momentos futuros', 'desafios por vir', 'aventuras aguardando', 'mistérios desvendando', 'descobertas importantes'])}.",
            
            f"O momento {random.choice(['se transforma', 'adquire nova dimensão', 'ganha significado especial', 'revela possibilidades', 'abre caminhos'])} quando {random.choice(['novas possibilidades', 'oportunidades únicas', 'conexões significativas', 'segredos antigos', 'aventuras emocionantes'])} {random.choice(['se entrelaçam', 'se conectam', 'se revelam', 'se manifestam', 'se materializam'])} com sua {random.choice(['vontade', 'determinação', 'coragem', 'habilidade', 'experiência'])}. {random.choice(['Histórias de', 'Rumores sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['terras distantes', 'criaturas lendárias', 'artefatos perdidos', 'pessoas extraordinárias', 'locais sagrados'])} {random.choice(['ganham nova vida', 'se tornam relevantes', 'despertam interesse', 'chamam atenção', 'se revelam importantes'])}. Esta {random.choice(['interação', 'ação', 'experiência', 'momento', 'descoberta'])} {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} uma {random.choice(['base sólida', 'fundação forte', 'ponte duradoura', 'ligação significativa', 'relacionamento valioso'])} para {random.choice(['futuras interações', 'ações maiores', 'experiências épicas', 'momentos memoráveis', 'descobertas importantes'])}.",
            
            f"Esta experiência {random.choice(['estabelece', 'cria', 'forja', 'inicia', 'desperta'])} algo {random.choice(['especial', 'único', 'poderoso', 'significativo', 'transformador'])} em sua {random.choice(['compreensão', 'perspectiva', 'experiência', 'conhecimento', 'sabedoria'])}. {random.choice(['O conhecimento adquirido', 'A sabedoria revelada', 'A experiência ganha', 'O aprendizado obtido', 'A descoberta feita'])} {random.choice(['se torna acessível', 'se revela', 'ganha vida', 'se conecta', 'se manifesta'])} através desta {random.choice(['interação significativa', 'ação determinada', 'experiência única', 'momento especial', 'descoberta importante'])}. {random.choice(['Rumores de', 'Histórias sobre', 'Lendas de', 'Mistérios de', 'Aventuras em'])} {random.choice(['tesouros escondidos', 'criaturas mágicas', 'locais sagrados', 'pessoas extraordinárias', 'artefatos perdidos'])} {random.choice(['começam a fazer sentido', 'ganham nova perspectiva', 'se tornam relevantes', 'despertam curiosidade', 'chamam atenção'])}. O {random.choice(['ambiente', 'momento', 'local', 'clima', 'ar'])} {random.choice(['muda sutilmente', 'se transforma', 'adquire nova energia', 'revela possibilidades', 'abre caminhos'])}, {random.choice(['sugerindo', 'indicando', 'prometendo', 'anunciando', 'preparando'])} {random.choice(['aventuras emocionantes', 'descobertas importantes', 'encontros significativos', 'desafios únicos', 'recompensas valiosas'])} que {random.choice(['aguardam sua exploração', 'merecem sua atenção', 'precisam de sua coragem', 'exigem sua habilidade', 'recompensarão sua curiosidade'])}."
        ]
        
        # Combinar as três camadas
        narrative = f"Narrativa: {random.choice(environment_descriptions)}\n\nNPCs: {random.choice(interactions)}\n\nSistema: {random.choice(consequences)}"
        
        return narrative
    
    def _find_or_create_npc_for_action(self, action: str, context: GameContext) -> Dict[str, Any]:
        """Encontra ou cria um NPC apropriado para a ação"""
        action_lower = action.lower()
        
        # Procurar por NPCs mencionados na ação
        for npc in context.available_npcs:
            if npc['name'].lower() in action_lower:
                return npc
        
        # Se não encontrar, usar NPC aleatório da localização
        if context.available_npcs:
            return random.choice(context.available_npcs)
        
        # Se não houver NPCs, criar um dinâmico
        return self.context_manager.create_dynamic_npc(context.current_location)
    

    
    def _extract_question_topic(self, action: str) -> str:
        """Extrai o tópico da pergunta da ação"""
        action_lower = action.lower()
        
        topics = {
            'missão': ['missão', 'tarefa', 'trabalho'],
            'história': ['história', 'passado', 'origem'],
            'perigo': ['perigo', 'ameaça', 'problema'],
            'tesouro': ['tesouro', 'riqueza', 'ouro'],
            'magia': ['magia', 'feitiço', 'poder'],
            'local': ['lugar', 'local', 'caminho']
        }
        
        for topic, keywords in topics.items():
            if any(keyword in action_lower for keyword in keywords):
                return topic
        
        return 'assunto'
    
    def _extract_enemy_from_action(self, action: str) -> str:
        """Extrai o inimigo da ação de combate"""
        action_lower = action.lower()
        
        enemies = ['goblin', 'orco', 'troll', 'dragão', 'bandido', 'monstro', 'criatura']
        
        for enemy in enemies:
            if enemy in action_lower:
                return enemy
        
        return 'inimigo'
    
    def _extract_magic_type(self, action: str) -> str:
        """Extrai o tipo de magia da ação"""
        action_lower = action.lower()
        
        magic_types = {
            'cura': ['cura', 'curar', 'curação'],
            'fogo': ['fogo', 'chamas', 'incendiar'],
            'gelo': ['gelo', 'congelar', 'frio'],
            'raio': ['raio', 'eletricidade', 'trovão'],
            'proteção': ['proteção', 'escudo', 'defesa']
        }
        
        for magic_type, keywords in magic_types.items():
            if any(keyword in action_lower for keyword in keywords):
                return magic_type
        
        return 'magia'
    
    def _extract_destination_from_action(self, action: str) -> str:
        """Extrai o destino da ação de movimento"""
        action_lower = action.lower()
        
        destinations = ['taverna', 'cidade', 'mercado', 'biblioteca', 'templo', 'floresta', 'masmorra']
        
        for dest in destinations:
            if dest in action_lower:
                return dest
        
        return None
    
    def _classify_action(self, action: str) -> str:
        """Classifica a ação do jogador"""
        action_lower = action.lower()
        
        # Cumprimentos
        if any(word in action_lower for word in ['olá', 'oi', 'oi', 'bom dia', 'boa tarde', 'boa noite']):
            return 'cumprimento'
        
        # Conversas
        if any(word in action_lower for word in ['falar', 'conversar', 'dialogar', 'socializar']):
            return 'conversa'
        
        # Perguntas
        if any(word in action_lower for word in ['perguntar', 'pergunta', 'questionar', 'investigar']):
            return 'pergunta'
        
        # Exploração
        if any(word in action_lower for word in ['explorar', 'examinar', 'observar', 'investigar', 'procurar']):
            return 'exploracao'
        
        # Combate
        if any(word in action_lower for word in ['atacar', 'lutar', 'combater', 'batalhar', 'matar']):
            return 'combate'
        
        # Magia
        if any(word in action_lower for word in ['magia', 'feitiço', 'encantamento', 'invocar', 'lançar']):
            return 'magia'
        
        # Movimento
        if any(word in action_lower for word in ['ir', 'andar', 'mover', 'chegar', 'entrar', 'sair']):
            return 'movimento'
        
        return 'generico'
    
    def _is_too_similar(self, player_id: str, new_narrative: str) -> bool:
        """Verifica se a nova narrativa é muito similar à última"""
        if player_id not in self.recent_narratives:
            self.recent_narratives[player_id] = []
            return False
        
        recent = self.recent_narratives[player_id]
        if not recent:
            return False
        
        # Comparar com as últimas 3 narrativas
        for old_narrative in recent[-3:]:
            similarity = SequenceMatcher(None, new_narrative.lower(), old_narrative.lower()).ratio()
            if similarity > self.max_similarity:
                return True
        
        return False
    
    def _generate_rich_fallback_narrative(self, action: str, context: GameContext) -> str:
        """Gera narrativa rica de fallback quando todas as tentativas falham"""
        # Camada 1: Descrição específica do ambiente
        environment = f"O ar em {context.current_location} está carregado com o aroma de {random.choice(['madeira envelhecida', 'ervas aromáticas', 'pão fresco', 'café torrado', 'flores silvestres'])}. Sons de {random.choice(['conversas distantes', 'música suave', 'passos sobre madeira', 'vento nas folhas', 'água corrente'])} preenchem o ambiente, criando uma atmosfera {random.choice(['acolhedora', 'misteriosa', 'agitada', 'tranquila', 'energética'])}. A luz {random.choice(['filtra suavemente pelas janelas', 'dança nas paredes', 'cria sombras intrigantes', 'ilumina detalhes dourados', 'banha tudo em tons dourados'])}."
        
        # Camada 2: Interações específicas
        interaction = f"Ao {action}, você observa {random.choice(['mesas de madeira polida', 'cadeiras confortáveis', 'lareira crepitante', 'prateleiras com livros', 'quadros nas paredes'])} ao seu redor. {random.choice(['Pessoas conversam', 'Garçons servem bebidas', 'Músicos tocam', 'Comerciantes negociam', 'Viajantes descansam'])} nas proximidades. {random.choice(['Detalhes', 'Aspectos', 'Elementos', 'Características'])} que antes passavam despercebidos {random.choice(['ganham nova relevância', 'se tornam significativos', 'chamam atenção', 'revelam sua importância', 'despertam interesse'])}."
        
        # Camada 3: Consequências práticas específicas
        consequences = f"Esta ação {random.choice(['abre portas', 'cria oportunidades', 'estabelece conexões', 'revela possibilidades', 'inicia uma jornada'])} que você {random.choice(['não poderia ter previsto', 'sempre sonhou', 'precisava desesperadamente', 'merecia encontrar', 'estava destinado a descobrir'])}. {random.choice(['Rumores de', 'Histórias sobre', 'Lendas de', 'Mistérios sobre', 'Aventuras em'])} {random.choice(['tesouros perdidos', 'criaturas misteriosas', 'locais sagrados', 'pessoas desaparecidas', 'artefatos mágicos'])} {random.choice(['começam a surgir', 'ganham nova vida', 'se tornam relevantes', 'despertam seu interesse', 'chamam sua atenção'])}. O {random.choice(['ar', 'ambiente', 'momento', 'local', 'clima'])} {random.choice(['muda sutilmente', 'se transforma', 'adquire nova energia', 'revela segredos', 'abre possibilidades'])}, {random.choice(['sugerindo', 'indicando', 'prometendo', 'anunciando', 'preparando'])} {random.choice(['aventuras por vir', 'descobertas importantes', 'encontros significativos', 'desafios emocionantes', 'recompensas valiosas'])}."
        
        return f"Narrativa: {environment}\n\nNPCs: {interaction}\n\nSistema: {consequences}"
    
    def get_suggestions(self, player_id: str, context: Optional[GameContext] = None) -> List[str]:
        """Obtém 3-5 sugestões de ações objetivas e interativas"""
        if context is None:
            context = self.context_manager.get_current_context(player_id)
        
        # Obter sugestões base do contexto
        base_suggestions = self.context_manager.get_suggested_actions(context)
        
        # Gerar sugestões adicionais baseadas no contexto atual
        contextual_suggestions = []
        
        # Sugestões baseadas na localização
        location_suggestions = {
            'taverna': ['perguntar sobre o quadro de missões', 'pedir bebida para Gareth', 'observar os clientes armados', 'jogar dados com os locais', 'procurar informações sobre a cidade'],
            'cidade': ['visitar o mercado central', 'procurar a guilda de aventureiros', 'investigar rumores no templo', 'encontrar um ferreiro para equipamentos', 'conversar com guardas sobre segurança'],
            'floresta': ['procurar ervas medicinais', 'rastrear pegadas de animais', 'explorar ruínas antigas', 'montar acampamento', 'caçar para comida'],
            'masmorra': ['procurar tesouros escondidos', 'investigar perigos à frente', 'mapear a área atual', 'procurar saída alternativa', 'enfrentar criaturas hostis'],
            'biblioteca': ['pesquisar magias antigas', 'estudar história local', 'procurar mapas de tesouros', 'conversar com sábios', 'encontrar segredos perdidos']
        }
        
        # Sugestões baseadas em NPCs disponíveis
        if context.available_npcs:
            for npc in context.available_npcs:
                npc_name = npc['name']
                contextual_suggestions.extend([
                    f'perguntar sobre missões para {npc_name}',
                    f'pedir conselhos sobre equipamentos a {npc_name}',
                    f'negociar preços com {npc_name}',
                    f'oferecer ajuda em troca de recompensa a {npc_name}',
                    f'perguntar sobre rumores locais para {npc_name}'
                ])
        
        # Sugestões baseadas no clima da sessão
        mood_suggestions = {
            'tenso': ['procurar aliados na cidade', 'preparar defesas no acampamento', 'investigar ameaças nos arredores', 'estocar suprimentos essenciais', 'planejar estratégias de combate'],
            'calmo': ['explorar tranquilamente a área', 'conversar com moradores locais', 'aprender novas habilidades', 'fazer amigos na taverna', 'descansar e recuperar energias'],
            'misterioso': ['investigar segredos antigos', 'seguir pistas deixadas', 'explorar ruínas abandonadas', 'procurar artefatos perdidos', 'desvendar mistérios locais'],
            'perigoso': ['procurar abrigo seguro', 'formar grupo de defesa', 'preparar armas e armaduras', 'estudar inimigos conhecidos', 'planejar rota de fuga']
        }
        
        # Sugestões baseadas no inventário e status do jogador
        if context.player_status:
            if context.player_status.get('health', 100) < 50:
                contextual_suggestions.extend(['procurar curandeiro na cidade', 'descansar para recuperar', 'usar poções de cura', 'encontrar ervas medicinais'])
            if context.player_status.get('magic', 0) > 0:
                contextual_suggestions.extend(['estudar magias no grimório', 'praticar feitiços em segurança', 'procurar grimório mais poderoso', 'visitar mago para treinamento'])
        
        # Combinar todas as sugestões
        all_suggestions = base_suggestions + contextual_suggestions
        
        # Adicionar sugestões baseadas na localização
        location_sugs = location_suggestions.get(context.current_location.lower(), [])
        all_suggestions.extend(location_sugs)
        
        # Adicionar sugestões baseadas no clima
        mood_sugs = mood_suggestions.get(context.session_mood, [])
        all_suggestions.extend(mood_sugs)
        
        # Remover duplicatas e selecionar 3-5 sugestões variadas
        unique_suggestions = list(set(all_suggestions))
        num_suggestions = min(random.randint(3, 5), len(unique_suggestions))
        
        return random.sample(unique_suggestions, num_suggestions)


# Funções de conveniência
def generate_narrative(player_id: str, action: str, db_handler=None) -> str:
    """Função de conveniência para gerar narrativa"""
    generator = AdvancedNarrativeGenerator(db_handler)
    return generator.generate_narrative(player_id, action)


def get_narrative_suggestions(player_id: str, db_handler=None) -> List[str]:
    """Função de conveniência para obter sugestões"""
    generator = AdvancedNarrativeGenerator(db_handler)
    return generator.get_suggestions(player_id)
