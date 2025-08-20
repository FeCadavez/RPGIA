"""
Gerenciador de personagens para o sistema RPGIA
Responsável por criar, carregar, salvar e gerenciar personagens
"""

import json
import os
from pathlib import Path
from typing import Dict, List, Optional, Any
from loguru import logger

from .models import Character, NPC, CharacterStats, CharacterCombat


class CharacterManager:
    """
    Gerenciador principal de personagens
    Controla criação, carregamento e salvamento de personagens
    """
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Arquivos de dados
        self.characters_file = self.data_dir / "characters.json"
        self.npcs_file = self.data_dir / "npcs.json"
        
        # Cache de personagens
        self.characters: Dict[str, Character] = {}
        self.npcs: Dict[str, NPC] = {}
        
        # Carrega dados existentes
        self._load_data()
    
    def _load_data(self):
        """Carrega personagens e NPCs dos arquivos JSON"""
        try:
            # Carrega personagens do jogador
            if self.characters_file.exists():
                with open(self.characters_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for char_data in data:
                        char = Character.from_dict(char_data)
                        self.characters[char.id] = char
                logger.info(f"Carregados {len(self.characters)} personagens")
            
            # Carrega NPCs
            if self.npcs_file.exists():
                with open(self.npcs_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    for npc_data in data:
                        npc = NPC.from_dict(npc_data)
                        self.npcs[npc.id] = npc
                logger.info(f"Carregados {len(self.npcs)} NPCs")
                
        except Exception as e:
            logger.error(f"Erro ao carregar dados: {e}")
    
    def _save_data(self):
        """Salva personagens e NPCs nos arquivos JSON"""
        try:
            # Salva personagens
            characters_data = [char.to_dict() for char in self.characters.values()]
            with open(self.characters_file, 'w', encoding='utf-8') as f:
                json.dump(characters_data, f, indent=2, ensure_ascii=False)
            
            # Salva NPCs
            npcs_data = [npc.to_dict() for npc in self.npcs.values()]
            with open(self.npcs_file, 'w', encoding='utf-8') as f:
                json.dump(npcs_data, f, indent=2, ensure_ascii=False)
                
            logger.info("Dados salvos com sucesso")
            
        except Exception as e:
            logger.error(f"Erro ao salvar dados: {e}")
    
    def create_character(
        self,
        name: str,
        character_class: str,
        race: str = "Human",
        stats: Optional[CharacterStats] = None,
        **kwargs
    ) -> Character:
        """
        Cria um novo personagem do jogador
        
        Args:
            name: Nome do personagem
            character_class: Classe do personagem
            race: Raça do personagem
            stats: Atributos personalizados (opcional)
            **kwargs: Outros parâmetros
            
        Returns:
            Character: Personagem criado
        """
        # Verifica se o nome já existe
        if any(char.info.name.lower() == name.lower() for char in self.characters.values()):
            raise ValueError(f"Já existe um personagem com o nome '{name}'")
        
        # Cria o personagem
        character = Character(
            name=name,
            character_class=character_class,
            race=race,
            stats=stats,
            **kwargs
        )
        
        # Adiciona ao cache e salva
        self.characters[character.id] = character
        self._save_data()
        
        logger.info(f"Personagem criado: {name} ({character_class})")
        return character
    
    def create_npc(
        self,
        name: str,
        npc_type: str,
        location: str,
        character_class: str = "commoner",
        personality: str = "",
        background: str = "",
        **kwargs
    ) -> NPC:
        """
        Cria um novo NPC
        
        Args:
            name: Nome do NPC
            npc_type: Tipo do NPC (ally, enemy, neutral, quest_giver)
            location: Localização do NPC
            character_class: Classe do NPC
            personality: Personalidade do NPC
            background: Histórico do NPC
            **kwargs: Outros parâmetros
            
        Returns:
            NPC: NPC criado
        """
        # Verifica se o nome já existe
        if any(npc.info.name.lower() == name.lower() for npc in self.npcs.values()):
            raise ValueError(f"Já existe um NPC com o nome '{name}'")
        
        # Cria o NPC
        npc = NPC(
            name=name,
            npc_type=npc_type,
            location=location,
            character_class=character_class,
            personality=personality,
            background=background,
            **kwargs
        )
        
        # Adiciona ao cache e salva
        self.npcs[npc.id] = npc
        self._save_data()
        
        logger.info(f"NPC criado: {name} ({npc_type}) em {location}")
        return npc
    
    def get_character(self, character_id: str) -> Optional[Character]:
        """Obtém um personagem pelo ID"""
        return self.characters.get(character_id)
    
    def get_character_by_name(self, name: str) -> Optional[Character]:
        """Obtém um personagem pelo nome"""
        for char in self.characters.values():
            if char.info.name.lower() == name.lower():
                return char
        return None
    
    def get_npc(self, npc_id: str) -> Optional[NPC]:
        """Obtém um NPC pelo ID"""
        return self.npcs.get(npc_id)
    
    def get_npc_by_name(self, name: str) -> Optional[NPC]:
        """Obtém um NPC pelo nome"""
        for npc in self.npcs.values():
            if npc.info.name.lower() == name.lower():
                return npc
        return None
    
    def get_npcs_by_location(self, location: str) -> List[NPC]:
        """Obtém todos os NPCs em uma localização"""
        return [npc for npc in self.npcs.values() if npc.location.lower() == location.lower()]
    
    def get_npcs_by_type(self, npc_type: str) -> List[NPC]:
        """Obtém todos os NPCs de um tipo específico"""
        return [npc for npc in self.npcs.values() if npc.npc_type.lower() == npc_type.lower()]
    
    def update_character(self, character: Character):
        """Atualiza um personagem no sistema"""
        if character.id in self.characters:
            self.characters[character.id] = character
            self._save_data()
            logger.info(f"Personagem atualizado: {character.info.name}")
    
    def update_npc(self, npc: NPC):
        """Atualiza um NPC no sistema"""
        if npc.id in self.npcs:
            self.npcs[npc.id] = npc
            self._save_data()
            logger.info(f"NPC atualizado: {npc.info.name}")
    
    def delete_character(self, character_id: str) -> bool:
        """Remove um personagem do sistema"""
        if character_id in self.characters:
            char_name = self.characters[character_id].info.name
            del self.characters[character_id]
            self._save_data()
            logger.info(f"Personagem removido: {char_name}")
            return True
        return False
    
    def delete_npc(self, npc_id: str) -> bool:
        """Remove um NPC do sistema"""
        if npc_id in self.npcs:
            npc_name = self.npcs[npc_id].info.name
            del self.npcs[npc_id]
            self._save_data()
            logger.info(f"NPC removido: {npc_name}")
            return True
        return False
    
    def get_all_characters(self) -> List[Character]:
        """Retorna todos os personagens"""
        return list(self.characters.values())
    
    def load_characters(self) -> List[Character]:
        """Alias para get_all_characters() - mantém compatibilidade"""
        return self.get_all_characters()
    
    def get_all_npcs(self) -> List[NPC]:
        """Retorna todos os NPCs"""
        return list(self.npcs.values())
    
    def get_character_summaries(self) -> List[Dict[str, Any]]:
        """Retorna resumos de todos os personagens"""
        return [char.get_status_summary() for char in self.characters.values()]
    
    def get_npc_summaries(self) -> List[Dict[str, Any]]:
        """Retorna resumos de todos os NPCs"""
        return [npc.get_npc_summary() for npc in self.npcs.values()]
    
    def create_sample_characters(self):
        """Cria personagens de exemplo para teste"""
        if not self.characters:  # Só cria se não houver personagens
            # Personagem de exemplo
            sample_char = self.create_character(
                name="Aragorn",
                character_class="ranger",
                race="Human",
                stats=CharacterStats(
                    strength=16,
                    dexterity=14,
                    constitution=14,
                    intelligence=12,
                    wisdom=16,
                    charisma=14
                )
            )
            logger.info("Personagem de exemplo criado: Aragorn")
    
    def create_sample_npcs(self):
        """Cria NPCs de exemplo para teste"""
        if not self.npcs:  # Só cria se não houver NPCs
            # Gareth, o Taverneiro (já existe nos dados iniciais)
            gareth = self.create_npc(
                name="Gareth, o Taverneiro",
                npc_type="ally",
                location="Taverna do Dragão Dourado",
                character_class="commoner",
                personality="Gareth é um homem robusto de meia-idade com uma barba bem cuidada. Ele é amigável e sempre tem uma história para contar sobre aventureiros que passaram por sua taverna.",
                background="Gareth herdou a taverna de seu pai e tem servido aventureiros por mais de 20 anos. Ele conhece todos os rumores da cidade e pode ser uma fonte valiosa de informações.",
                stats=CharacterStats(
                    strength=12,
                    dexterity=10,
                    constitution=14,
                    intelligence=13,
                    wisdom=15,
                    charisma=16
                )
            )
            
            # Adiciona algumas opções de diálogo para Gareth
            gareth.dialogue_options = [
                {
                    "id": "greeting",
                    "text": "Bem-vindo à Taverna do Dragão Dourado! Que posso fazer por você hoje?",
                    "triggers": ["oi", "olá", "bom dia", "boa tarde", "boa noite"]
                },
                {
                    "id": "rumors",
                    "text": "Ah, você quer saber dos rumores da cidade? Bem, ouvi dizer que há problemas nas ruínas antigas ao norte...",
                    "triggers": ["rumores", "notícias", "fofocas", "problemas"]
                },
                {
                    "id": "quest",
                    "text": "Na verdade, tenho um pequeno problema que você poderia ajudar. Alguns ratos grandes apareceram no porão...",
                    "triggers": ["trabalho", "quest", "missão", "ajuda", "problema"]
                }
            ]
            
            # Guarda da cidade
            guard = self.create_npc(
                name="Marcus, o Guarda",
                npc_type="neutral",
                location="Portão da Cidade",
                character_class="fighter",
                personality="Marcus é um guarda experiente e cauteloso. Ele leva seu trabalho a sério e sempre está atento a possíveis ameaças.",
                background="Marcus serviu na guarda da cidade por 15 anos. Ele conhece todos os habitantes locais e é respeitado por sua justiça.",
                stats=CharacterStats(
                    strength=15,
                    dexterity=12,
                    constitution=14,
                    intelligence=10,
                    wisdom=13,
                    charisma=11
                )
            )
            
            # Mercador
            merchant = self.create_npc(
                name="Elena, a Mercadora",
                npc_type="neutral",
                location="Mercado Central",
                character_class="commoner",
                personality="Elena é uma mercadora astuta e amigável. Ela sempre tem as melhores ofertas e gosta de fazer negócios.",
                background="Elena herdou a loja de seu pai e expandiu o negócio para incluir itens de todo o reino. Ela tem contatos em todas as cidades principais.",
                stats=CharacterStats(
                    strength=8,
                    dexterity=14,
                    constitution=10,
                    intelligence=16,
                    wisdom=12,
                    charisma=18
                )
            )
            
            logger.info("NPCs de exemplo criados: Gareth, Marcus, Elena")
    
    def initialize_sample_data(self):
        """Inicializa dados de exemplo se não existirem"""
        self.create_sample_characters()
        self.create_sample_npcs()
