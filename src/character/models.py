"""
Modelos de dados para personagens do sistema RPGIA
Classes para personagens do jogador e NPCs
"""

import json
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from pathlib import Path


@dataclass
class CharacterStats:
    """Atributos básicos de um personagem"""
    strength: int = 10      # Força
    dexterity: int = 10     # Destreza
    constitution: int = 10  # Constituição
    intelligence: int = 10  # Inteligência
    wisdom: int = 10        # Sabedoria
    charisma: int = 10      # Carisma
    
    def get_modifier(self, stat_name: str) -> int:
        """Calcula o modificador de um atributo (ex: +2, -1)"""
        stat_value = getattr(self, stat_name, 10)
        return (stat_value - 10) // 2
    
    def to_dict(self) -> Dict[str, int]:
        """Converte para dicionário"""
        return asdict(self)


@dataclass
class CharacterCombat:
    """Informações de combate do personagem"""
    max_hp: int = 10
    current_hp: int = 10
    max_mana: int = 0
    current_mana: int = 0
    armor_class: int = 10
    initiative: int = 0
    level: int = 1
    experience: int = 0
    
    def take_damage(self, damage: int) -> bool:
        """
        Aplica dano ao personagem
        Returns: True se o personagem ainda está vivo
        """
        self.current_hp = max(0, self.current_hp - damage)
        return self.current_hp > 0
    
    def heal(self, amount: int) -> int:
        """
        Cura o personagem
        Returns: Quantidade de HP realmente curada
        """
        old_hp = self.current_hp
        self.current_hp = min(self.max_hp, self.current_hp + amount)
        return self.current_hp - old_hp
    
    def is_alive(self) -> bool:
        """Verifica se o personagem está vivo"""
        return self.current_hp > 0
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário"""
        return asdict(self)


@dataclass
class CharacterInfo:
    """Informações básicas do personagem"""
    id: str
    name: str
    character_class: str
    race: str = "Human"
    background: str = ""
    personality_traits: str = ""
    ideals: str = ""
    bonds: str = ""
    flaws: str = ""
    created_at: str = ""
    updated_at: str = ""
    
    def __post_init__(self):
        """Inicializa timestamps se não fornecidos"""
        if not self.created_at:
            self.created_at = datetime.now().isoformat()
        if not self.updated_at:
            self.updated_at = datetime.now().isoformat()
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte para dicionário"""
        return asdict(self)


class Character:
    """
    Classe principal para personagens do jogador
    Combina stats, combate e informações básicas
    """
    
    def __init__(
        self,
        name: str,
        character_class: str,
        race: str = "Human",
        stats: Optional[CharacterStats] = None,
        combat: Optional[CharacterCombat] = None,
        character_id: Optional[str] = None
    ):
        # Gera ID único se não fornecido
        self.id = character_id or str(uuid.uuid4())
        
        # Informações básicas
        self.info = CharacterInfo(
            id=self.id,
            name=name,
            character_class=character_class,
            race=race
        )
        
        # Atributos e combate
        self.stats = stats or CharacterStats()
        self.combat = combat or CharacterCombat()
        
        # Calcula HP baseado na classe e constituição
        self._calculate_hp()
        
        # Status temporários (buffs/debuffs)
        self.temporary_effects: List[Dict[str, Any]] = []
        
        # Inventário (simplificado por enquanto)
        self.inventory: List[str] = []
    
    def _calculate_hp(self):
        """Calcula HP máximo baseado na classe e constituição"""
        base_hp = {
            "fighter": 10,
            "wizard": 6,
            "rogue": 8,
            "cleric": 8,
            "ranger": 10,
            "paladin": 10,
            "barbarian": 12,
            "monk": 8,
            "druid": 8,
            "bard": 8
        }
        
        # HP base da classe
        class_hp = base_hp.get(self.info.character_class.lower(), 8)
        
        # Modificador de constituição
        con_mod = self.stats.get_modifier("constitution")
        
        # HP máximo = HP da classe + modificador de constituição
        self.combat.max_hp = max(1, class_hp + con_mod)
        self.combat.current_hp = self.combat.max_hp
    
    def get_modifier(self, stat_name: str) -> int:
        """Obtém o modificador de um atributo"""
        return self.stats.get_modifier(stat_name)
    
    def take_damage(self, damage: int, damage_type: str = "physical") -> Dict[str, Any]:
        """
        Aplica dano ao personagem
        Returns: Dicionário com informações do resultado
        """
        # Aplica dano
        is_alive = self.combat.take_damage(damage)
        
        # Atualiza timestamp
        self.info.updated_at = datetime.now().isoformat()
        
        return {
            "damage_taken": damage,
            "damage_type": damage_type,
            "current_hp": self.combat.current_hp,
            "max_hp": self.combat.max_hp,
            "is_alive": is_alive,
            "is_unconscious": not is_alive
        }
    
    def heal(self, amount: int, heal_type: str = "magical") -> Dict[str, Any]:
        """
        Cura o personagem
        Returns: Dicionário com informações do resultado
        """
        # Aplica cura
        actual_heal = self.combat.heal(amount)
        
        # Atualiza timestamp
        self.info.updated_at = datetime.now().isoformat()
        
        return {
            "heal_amount": actual_heal,
            "heal_type": heal_type,
            "current_hp": self.combat.current_hp,
            "max_hp": self.combat.max_hp,
            "was_full_health": actual_heal == 0
        }
    
    def add_experience(self, amount: int) -> Dict[str, Any]:
        """
        Adiciona experiência ao personagem
        Returns: Dicionário com informações de level up
        """
        self.combat.experience += amount
        
        # Verifica se subiu de nível (simplificado)
        old_level = self.combat.level
        new_level = (self.combat.experience // 300) + 1
        
        if new_level > old_level:
            self.combat.level = new_level
            # Aumenta HP máximo
            self.combat.max_hp += 5
            self.combat.current_hp = self.combat.max_hp
            
            return {
                "level_up": True,
                "old_level": old_level,
                "new_level": new_level,
                "hp_increase": 5
            }
        
        return {
            "level_up": False,
            "current_level": self.combat.level,
            "experience": self.combat.experience
        }
    
    def add_temporary_effect(self, effect: Dict[str, Any]):
        """Adiciona um efeito temporário (buff/debuff)"""
        effect["id"] = str(uuid.uuid4())
        effect["applied_at"] = datetime.now().isoformat()
        self.temporary_effects.append(effect)
    
    def remove_temporary_effect(self, effect_id: str) -> bool:
        """Remove um efeito temporário"""
        for i, effect in enumerate(self.temporary_effects):
            if effect["id"] == effect_id:
                self.temporary_effects.pop(i)
                return True
        return False
    
    def get_status_summary(self) -> Dict[str, Any]:
        """Retorna um resumo do status do personagem"""
        return {
            "id": self.id,
            "name": self.info.name,
            "class": self.info.character_class,
            "level": self.combat.level,
            "hp": f"{self.combat.current_hp}/{self.combat.max_hp}",
            "mana": f"{self.combat.current_mana}/{self.combat.max_mana}",
            "armor_class": self.combat.armor_class,
            "experience": self.combat.experience,
            "is_alive": self.combat.is_alive(),
            "temporary_effects_count": len(self.temporary_effects)
        }
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte o personagem para dicionário"""
        return {
            "info": self.info.to_dict(),
            "stats": self.stats.to_dict(),
            "combat": self.combat.to_dict(),
            "temporary_effects": self.temporary_effects,
            "inventory": self.inventory
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Character':
        """Cria um personagem a partir de um dicionário"""
        # Cria o personagem
        char = cls(
            name=data["info"]["name"],
            character_class=data["info"]["character_class"],
            race=data["info"]["race"],
            character_id=data["info"]["id"]
        )
        
        # Restaura dados
        char.info = CharacterInfo(**data["info"])
        char.stats = CharacterStats(**data["stats"])
        char.combat = CharacterCombat(**data["combat"])
        char.temporary_effects = data.get("temporary_effects", [])
        char.inventory = data.get("inventory", [])
        
        return char


class NPC(Character):
    """
    Classe para NPCs (Non-Player Characters)
    Extensão da classe Character com funcionalidades específicas
    """
    
    def __init__(
        self,
        name: str,
        npc_type: str,  # 'ally', 'enemy', 'neutral', 'quest_giver'
        location: str,
        personality: str = "",
        background: str = "",
        character_class: str = "commoner",
        **kwargs
    ):
        super().__init__(name, character_class, **kwargs)
        
        # Propriedades específicas de NPC
        self.npc_type = npc_type
        self.location = location
        self.personality = personality
        self.background = background
        
        # Relacionamentos com outros NPCs
        self.relationships: Dict[str, str] = {}  # npc_id -> relationship_type
        
        # Diálogos disponíveis
        self.dialogue_options: List[Dict[str, Any]] = []
        
        # Estado de humor/atitude
        self.mood = "neutral"  # friendly, neutral, hostile, scared, etc.
    
    def get_npc_summary(self) -> Dict[str, Any]:
        """Retorna um resumo específico do NPC"""
        base_summary = self.get_status_summary()
        base_summary.update({
            "npc_type": self.npc_type,
            "location": self.location,
            "personality": self.personality,
            "mood": self.mood,
            "relationships_count": len(self.relationships)
        })
        return base_summary
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte o NPC para dicionário"""
        base_dict = super().to_dict()
        base_dict.update({
            "npc_type": self.npc_type,
            "location": self.location,
            "personality": self.personality,
            "background": self.background,
            "relationships": self.relationships,
            "dialogue_options": self.dialogue_options,
            "mood": self.mood
        })
        return base_dict
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'NPC':
        """Cria um NPC a partir de um dicionário"""
        # Cria o NPC base
        npc = cls(
            name=data["info"]["name"],
            npc_type=data["npc_type"],
            location=data["location"],
            personality=data.get("personality", ""),
            background=data.get("background", ""),
            character_class=data["info"]["character_class"],
            character_id=data["info"]["id"]
        )
        
        # Restaura dados da classe base
        npc.info = CharacterInfo(**data["info"])
        npc.stats = CharacterStats(**data["stats"])
        npc.combat = CharacterCombat(**data["combat"])
        npc.temporary_effects = data.get("temporary_effects", [])
        npc.inventory = data.get("inventory", [])
        
        # Restaura dados específicos do NPC
        npc.relationships = data.get("relationships", {})
        npc.dialogue_options = data.get("dialogue_options", [])
        npc.mood = data.get("mood", "neutral")
        
        return npc

