"""
Integrador de Narrativas para RPGIA
Conecta o dataset narrativo com o sistema de jogo
"""

import json
import random
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class NarrativeIntegrator:
    """
    Integrador que conecta o dataset narrativo com o sistema RPGIA
    """
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.narrative_data = self._load_narrative_data()
        self.training_data = self._load_training_data()
        
        # Cache de narrativas por tipo
        self.narrative_cache = self._build_cache()
        
        # Dados dinâmicos para substituição de placeholders
        self.dynamic_data = {
            'npcs': [
                'Gareth', 'Elena', 'Marcus', 'Thorin', 'Lyra', 'Kael', 'Sara', 'Duncan',
                'Isabella', 'Ragnar', 'Mira', 'Aldric', 'Fiona', 'Grimm', 'Aria'
            ],
            'locations': [
                'taverna', 'castelo', 'floresta', 'caverna', 'cidade', 'torre', 'biblioteca',
                'mercado', 'templo', 'masmorra', 'aldeia', 'fortaleza', 'ruínas', 'porto'
            ],
            'climates': [
                'acolhedor', 'misterioso', 'perigoso', 'tranquilo', 'tenso', 'melancólico',
                'energético', 'sombrio', 'vibrante', 'silencioso', 'agitado', 'sereno'
            ]
        }
    
    def _load_narrative_data(self) -> Dict[str, Any]:
        """Carrega o dataset narrativo completo"""
        dataset_file = self.data_dir / "narrative_dataset.json"
        if dataset_file.exists():
            with open(dataset_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"narrative_examples": [], "metadata": {}}
    
    def _load_training_data(self) -> List[Dict[str, str]]:
        """Carrega os dados de treinamento simplificados"""
        training_file = self.data_dir / "training_data.json"
        if training_file.exists():
            with open(training_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return []
    
    def _build_cache(self) -> Dict[str, List[Dict[str, Any]]]:
        """Constrói cache de narrativas organizadas por tipo"""
        cache = {}
        for example in self.narrative_data.get("narrative_examples", []):
            tipo = example.get("tipo", "geral")
            if tipo not in cache:
                cache[tipo] = []
            cache[tipo].append(example)
        return cache
    
    def _substitute_placeholders(self, text: str, context: Dict[str, Any] = None) -> str:
        """Substitui placeholders no texto por valores dinâmicos"""
        if context is None:
            context = {}
        
        # Substituir {npc}
        if '{npc}' in text:
            npc = context.get('npc') or random.choice(self.dynamic_data['npcs'])
            text = text.replace('{npc}', npc)
        
        # Substituir {local}
        if '{local}' in text:
            local = context.get('local') or random.choice(self.dynamic_data['locations'])
            text = text.replace('{local}', local)
        
        # Substituir {clima}
        if '{clima}' in text:
            clima = context.get('clima') or random.choice(self.dynamic_data['climates'])
            text = text.replace('{clima}', clima)
        
        return text
    
    def get_narrative_by_type(self, tipo: str) -> Optional[Dict[str, Any]]:
        """Obtém uma narrativa aleatória por tipo"""
        if tipo in self.narrative_cache and self.narrative_cache[tipo]:
            return random.choice(self.narrative_cache[tipo])
        return None
    
    def get_narrative_by_context(self, contexto: str) -> Optional[Dict[str, Any]]:
        """Obtém uma narrativa baseada no contexto"""
        # Buscar por palavras-chave no contexto
        keywords = contexto.lower().split()
        matches = []
        
        for example in self.narrative_data.get("narrative_examples", []):
            example_context = example.get("contexto", "").lower()
            example_response = example.get("resposta_IA", "").lower()
            example_input = example.get("entrada_jogador", "").lower()
            
            # Contar palavras-chave que coincidem
            match_count = sum(1 for keyword in keywords 
                            if keyword in example_context or 
                               keyword in example_response or 
                               keyword in example_input)
            if match_count > 0:
                matches.append((example, match_count))
        
        # Retornar o melhor match
        if matches:
            matches.sort(key=lambda x: x[1], reverse=True)
            return matches[0][0]
        
        return None
    
    def generate_response(self, player_action: str, context: str = "") -> str:
        """Gera uma resposta narrativa baseada na ação do jogador"""
        # Primeiro, tentar encontrar uma narrativa específica baseada na ação
        action_narrative = self._find_action_specific_narrative(player_action)
        if action_narrative:
            return self._substitute_placeholders(action_narrative["resposta_IA"])
        
        # Se não encontrar, tentar por contexto
        context_narrative = self.get_narrative_by_context(context)
        if context_narrative:
            return self._substitute_placeholders(context_narrative["resposta_IA"])
        
        # Se não encontrar, usar uma baseada no tipo de ação
        action_type = self._classify_action(player_action)
        narrative = self.get_narrative_by_type(action_type)
        
        if narrative:
            return self._substitute_placeholders(narrative["resposta_IA"])
        
        # Fallback: resposta genérica melhorada
        return self._generate_fallback_response(player_action)
    
    def _find_action_specific_narrative(self, player_action: str) -> Optional[Dict[str, Any]]:
        """Encontra uma narrativa específica para a ação do jogador"""
        action_lower = player_action.lower()
        
        # Buscar por correspondência exata ou parcial
        for example in self.narrative_data.get("narrative_examples", []):
            example_input = example.get("entrada_jogador", "").lower()
            
            # Correspondência exata
            if action_lower == example_input:
                return example
            
            # Correspondência parcial (palavras-chave)
            action_words = action_lower.split()
            example_words = example_input.split()
            
            if any(word in example_words for word in action_words):
                return example
        
        return None
    
    def _classify_action(self, action: str) -> str:
        """Classifica a ação do jogador em um tipo"""
        action_lower = action.lower()
        
        # Combate
        if any(word in action_lower for word in ["atacar", "lutar", "combater", "batalhar", "matar", "ataque"]):
            return "combate"
        
        # Exploração
        if any(word in action_lower for word in ["explorar", "investigar", "procurar", "examinar", "olhar", "ver"]):
            return "exploracao"
        
        # Social
        if any(word in action_lower for word in ["falar", "conversar", "negociar", "socializar", "olá", "oi", "perguntar"]):
            return "interacao_social"
        
        # Cura/Magia
        if any(word in action_lower for word in ["curar", "magia", "feitiço", "encantamento", "cura"]):
            return "cura"
        
        # Movimento
        if any(word in action_lower for word in ["andar", "correr", "entrar", "sair", "subir", "descer", "ir", "chegar"]):
            return "exploracao"
        
        # Padrão
        return "exploracao"
    
    def _generate_fallback_response(self, action: str) -> str:
        """Gera uma resposta de fallback quando não há narrativa específica"""
        action_lower = action.lower()
        
        # Respostas específicas baseadas em palavras-chave
        if any(word in action_lower for word in ["olá", "oi", "oi"]):
            return f"Um NPC próximo responde ao seu cumprimento com um aceno amigável."
        
        if any(word in action_lower for word in ["falar", "conversar"]):
            return f"Você inicia uma conversa e sente que pode aprender algo interessante."
        
        if any(word in action_lower for word in ["explorar", "investigar", "procurar"]):
            return f"Você examina o ambiente cuidadosamente, procurando por pistas ou perigos."
        
        if any(word in action_lower for word in ["atacar", "lutar", "combater"]):
            return f"Você se prepara para o combate, avaliando a situação."
        
        # Respostas genéricas
        fallback_responses = [
            f"Você {action} e observa como o ambiente reage à sua presença.",
            f"Ao {action}, você sente que algo está prestes a acontecer.",
            f"Você decide {action}, e o ar ao seu redor parece mudar sutilmente.",
            f"Com determinação, você {action} e sente a presença da aventura.",
            f"Você {action} com cautela, seus sentidos alertas para qualquer perigo.",
            f"Suas ações chamam a atenção de alguns NPCs próximos.",
            f"O ambiente parece responder à sua presença de forma misteriosa.",
            f"Você sente que está no caminho certo para descobrir algo importante."
        ]
        
        return random.choice(fallback_responses)
    
    def get_narrative_statistics(self) -> Dict[str, Any]:
        """Retorna estatísticas do dataset narrativo"""
        examples = self.narrative_data.get("narrative_examples", [])
        
        # Contar por tipo
        type_counts = {}
        for example in examples:
            tipo = example.get("tipo", "desconhecido")
            type_counts[tipo] = type_counts.get(tipo, 0) + 1
        
        # Contar por local
        location_counts = {}
        for example in examples:
            local = example.get("local", "desconhecido")
            location_counts[local] = location_counts.get(local, 0) + 1
        
        return {
            "total_examples": len(examples),
            "type_distribution": type_counts,
            "location_distribution": location_counts,
            "training_data_count": len(self.training_data)
        }
    
    def search_narratives(self, query: str) -> List[Dict[str, Any]]:
        """Busca narrativas por palavra-chave"""
        query_lower = query.lower()
        results = []
        
        for example in self.narrative_data.get("narrative_examples", []):
            # Buscar no contexto, entrada do jogador e resposta
            searchable_text = (
                example.get("contexto", "") + " " +
                example.get("entrada_jogador", "") + " " +
                example.get("resposta_IA", "")
            ).lower()
            
            if query_lower in searchable_text:
                results.append(example)
        
        return results
    
    def get_random_narrative(self) -> Optional[Dict[str, Any]]:
        """Obtém uma narrativa aleatória"""
        examples = self.narrative_data.get("narrative_examples", [])
        if examples:
            return random.choice(examples)
        return None
    
    def get_narratives_by_climate(self, climate: str) -> List[Dict[str, Any]]:
        """Obtém narrativas por clima emocional"""
        results = []
        for example in self.narrative_data.get("narrative_examples", []):
            if example.get("clima") == climate:
                results.append(example)
        return results
    
    def get_narratives_by_location(self, location: str) -> List[Dict[str, Any]]:
        """Obtém narrativas por local"""
        results = []
        for example in self.narrative_data.get("narrative_examples", []):
            if example.get("local") == location:
                results.append(example)
        return results


def create_narrative_response(player_action: str, context: str = "", integrator: Optional[NarrativeIntegrator] = None) -> str:
    """
    Função de conveniência para criar respostas narrativas
    
    Args:
        player_action: Ação do jogador
        context: Contexto da situação
        integrator: Instância do integrador (opcional)
        
    Returns:
        Resposta narrativa
    """
    if integrator is None:
        integrator = NarrativeIntegrator()
    
    return integrator.generate_response(player_action, context)


def get_narrative_suggestions(player_action: str, integrator: Optional[NarrativeIntegrator] = None) -> List[str]:
    """
    Obtém sugestões de ações baseadas na ação do jogador
    
    Args:
        player_action: Ação do jogador
        integrator: Instância do integrador (opcional)
        
    Returns:
        Lista de sugestões
    """
    if integrator is None:
        integrator = NarrativeIntegrator()
    
    # Buscar narrativas similares
    similar_narratives = integrator.search_narratives(player_action)
    
    suggestions = []
    for narrative in similar_narratives[:5]:  # Top 5
        suggestions.append(narrative.get("entrada_jogador", ""))
    
    # Adicionar sugestões específicas baseadas na ação
    action_lower = player_action.lower()
    
    if any(word in action_lower for word in ["falar", "conversar", "olá", "oi"]):
        suggestions.extend([
            "perguntar sobre missões",
            "negociar preços",
            "pedir informações",
            "fazer amizade"
        ])
    elif any(word in action_lower for word in ["explorar", "investigar", "procurar"]):
        suggestions.extend([
            "examinar objetos",
            "procurar tesouros",
            "investigar ruídos",
            "mapear a área"
        ])
    elif any(word in action_lower for word in ["atacar", "lutar", "combater"]):
        suggestions.extend([
            "preparar defesa",
            "usar magia",
            "recuar",
            "chamar ajuda"
        ])
    else:
        # Sugestões genéricas
        suggestions.extend([
            "explorar o ambiente",
            "falar com NPCs próximos",
            "investigar objetos",
            "usar magia",
            "preparar para combate"
        ])
    
    return list(set(suggestions))  # Remover duplicatas
