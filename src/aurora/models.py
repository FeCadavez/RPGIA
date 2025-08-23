"""
Modelos de dados para representar informações do Aurora Builder
"""
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Any
from datetime import datetime
import uuid


@dataclass
class AuroraAbilityScores:
    """Atributos básicos de um personagem"""
    strength: int = 10
    dexterity: int = 10
    constitution: int = 10
    intelligence: int = 10
    wisdom: int = 10
    charisma: int = 10


@dataclass
class AuroraProficiency:
    """Proficiência (arma, armadura, habilidade, etc.)"""
    name: str
    type: str  # weapon, armor, skill, tool, language
    source: str = ""  # class, race, background, feat
    description: str = ""


@dataclass
class AuroraSpell:
    """Magia do Aurora Builder"""
    name: str
    level: int
    school: str = ""
    casting_time: str = ""
    range: str = ""
    components: List[str] = field(default_factory=list)
    duration: str = ""
    description: str = ""
    source: str = ""
    spell_id: str = ""


@dataclass
class AuroraClass:
    """Classe do Aurora Builder"""
    name: str
    level: int
    hit_die: int = 6
    proficiencies: List[AuroraProficiency] = field(default_factory=list)
    features: List[str] = field(default_factory=list)
    spellcasting: Optional[Dict[str, Any]] = None
    archetype: str = ""


@dataclass
class AuroraRace:
    """Raça do Aurora Builder"""
    name: str
    subrace: str = ""
    size: str = "Medium"
    speed: int = 30
    ability_score_bonuses: Dict[str, int] = field(default_factory=dict)
    traits: List[str] = field(default_factory=list)
    languages: List[str] = field(default_factory=list)
    proficiencies: List[AuroraProficiency] = field(default_factory=list)


@dataclass
class AuroraBackground:
    """Background do Aurora Builder"""
    name: str
    feature: str = ""
    proficiencies: List[AuroraProficiency] = field(default_factory=list)
    traits: List[str] = field(default_factory=list)
    ideals: List[str] = field(default_factory=list)
    bonds: List[str] = field(default_factory=list)
    flaws: List[str] = field(default_factory=list)


@dataclass
class AuroraItem:
    """Item do Aurora Builder"""
    name: str
    type: str  # weapon, armor, tool, gear, etc.
    rarity: str = "Common"
    cost: Dict[str, int] = field(default_factory=dict)
    weight: float = 0.0
    description: str = ""
    properties: List[str] = field(default_factory=list)
    source: str = ""


@dataclass
class AuroraCharacter:
    """Personagem completo do Aurora Builder"""
    # Informações básicas
    name: str
    character_id: str = field(default_factory=lambda: str(uuid.uuid4()))
    player_name: str = ""
    level: int = 1
    experience: int = 0
    gender: str = ""
    
    # Atributos e características
    ability_scores: AuroraAbilityScores = field(default_factory=AuroraAbilityScores)
    race: AuroraRace = field(default_factory=lambda: AuroraRace("Human"))
    character_class: AuroraClass = field(default_factory=lambda: AuroraClass("Fighter", 1))
    background: AuroraBackground = field(default_factory=lambda: AuroraBackground("Acolyte"))
    
    # Aparência
    height: str = ""
    weight: str = ""
    age: str = ""
    eyes: str = ""
    skin: str = ""
    hair: str = ""
    
    # Proficiências e habilidades
    proficiencies: List[AuroraProficiency] = field(default_factory=list)
    skills: Dict[str, int] = field(default_factory=dict)
    saving_throws: Dict[str, int] = field(default_factory=dict)
    
    # Magias
    spells: List[AuroraSpell] = field(default_factory=list)
    spell_slots: Dict[str, int] = field(default_factory=dict)
    
    # Equipamento e recursos
    equipment: List[AuroraItem] = field(default_factory=list)
    currency: Dict[str, int] = field(default_factory=dict)
    inventory: List[str] = field(default_factory=list)
    
    # Informações adicionais
    backstory: str = ""
    notes: str = ""
    quest: str = ""
    allies: str = ""
    
    # Metadados
    source_file: str = ""
    created_at: datetime = field(default_factory=datetime.now)
    updated_at: datetime = field(default_factory=datetime.now)
    
    def to_dict(self) -> Dict[str, Any]:
        """Converte o personagem para dicionário"""
        return {
            "character_id": self.character_id,
            "name": self.name,
            "player_name": self.player_name,
            "level": self.level,
            "experience": self.experience,
            "gender": self.gender,
            "ability_scores": {
                "strength": self.ability_scores.strength,
                "dexterity": self.ability_scores.dexterity,
                "constitution": self.ability_scores.constitution,
                "intelligence": self.ability_scores.intelligence,
                "wisdom": self.ability_scores.wisdom,
                "charisma": self.ability_scores.charisma
            },
            "race": {
                "name": self.race.name,
                "subrace": self.race.subrace,
                "size": self.race.size,
                "speed": self.race.speed,
                "ability_score_bonuses": self.race.ability_score_bonuses,
                "traits": self.race.traits,
                "languages": self.race.languages
            },
            "class": {
                "name": self.character_class.name,
                "level": self.character_class.level,
                "hit_die": self.character_class.hit_die,
                "archetype": self.character_class.archetype,
                "features": self.character_class.features
            },
            "background": {
                "name": self.background.name,
                "feature": self.background.feature,
                "traits": self.background.traits
            },
            "appearance": {
                "height": self.height,
                "weight": self.weight,
                "age": self.age,
                "eyes": self.eyes,
                "skin": self.skin,
                "hair": self.hair
            },
            "proficiencies": [
                {
                    "name": p.name,
                    "type": p.type,
                    "source": p.source,
                    "description": p.description
                }
                for p in self.proficiencies
            ],
            "skills": self.skills,
            "saving_throws": self.saving_throws,
            "spells": [
                {
                    "name": s.name,
                    "level": s.level,
                    "school": s.school,
                    "casting_time": s.casting_time,
                    "range": s.range,
                    "components": s.components,
                    "duration": s.duration,
                    "description": s.description,
                    "source": s.source,
                    "spell_id": s.spell_id
                }
                for s in self.spells
            ],
            "spell_slots": self.spell_slots,
            "equipment": [
                {
                    "name": e.name,
                    "type": e.type,
                    "rarity": e.rarity,
                    "cost": e.cost,
                    "weight": e.weight,
                    "description": e.description,
                    "properties": e.properties,
                    "source": e.source
                }
                for e in self.equipment
            ],
            "currency": self.currency,
            "inventory": self.inventory,
            "backstory": self.backstory,
            "notes": self.notes,
            "quest": self.quest,
            "allies": self.allies,
            "source_file": self.source_file,
            "created_at": self.created_at.isoformat(),
            "updated_at": self.updated_at.isoformat()
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'AuroraCharacter':
        """Cria um personagem a partir de um dicionário"""
        # Reconstruir objetos aninhados
        ability_scores = AuroraAbilityScores(**data.get("ability_scores", {}))
        
        race_data = data.get("race", {})
        race = AuroraRace(
            name=race_data.get("name", "Human"),
            subrace=race_data.get("subrace", ""),
            size=race_data.get("size", "Medium"),
            speed=race_data.get("speed", 30),
            ability_score_bonuses=race_data.get("ability_score_bonuses", {}),
            traits=race_data.get("traits", []),
            languages=race_data.get("languages", [])
        )
        
        class_data = data.get("class", {})
        character_class = AuroraClass(
            name=class_data.get("name", "Fighter"),
            level=class_data.get("level", 1),
            hit_die=class_data.get("hit_die", 6),
            archetype=class_data.get("archetype", ""),
            features=class_data.get("features", [])
        )
        
        background_data = data.get("background", {})
        background = AuroraBackground(
            name=background_data.get("name", "Acolyte"),
            feature=background_data.get("feature", ""),
            traits=background_data.get("traits", [])
        )
        
        # Reconstruir listas de objetos
        proficiencies = [
            AuroraProficiency(**p) for p in data.get("proficiencies", [])
        ]
        
        spells = [
            AuroraSpell(**s) for s in data.get("spells", [])
        ]
        
        equipment = [
            AuroraItem(**e) for e in data.get("equipment", [])
        ]
        
        return cls(
            character_id=data.get("character_id", str(uuid.uuid4())),
            name=data.get("name", ""),
            player_name=data.get("player_name", ""),
            level=data.get("level", 1),
            experience=data.get("experience", 0),
            gender=data.get("gender", ""),
            ability_scores=ability_scores,
            race=race,
            character_class=character_class,
            background=background,
            height=data.get("appearance", {}).get("height", ""),
            weight=data.get("appearance", {}).get("weight", ""),
            age=data.get("appearance", {}).get("age", ""),
            eyes=data.get("appearance", {}).get("eyes", ""),
            skin=data.get("appearance", {}).get("skin", ""),
            hair=data.get("appearance", {}).get("hair", ""),
            proficiencies=proficiencies,
            skills=data.get("skills", {}),
            saving_throws=data.get("saving_throws", {}),
            spells=spells,
            spell_slots=data.get("spell_slots", {}),
            equipment=equipment,
            currency=data.get("currency", {}),
            inventory=data.get("inventory", []),
            backstory=data.get("backstory", ""),
            notes=data.get("notes", ""),
            quest=data.get("quest", ""),
            allies=data.get("allies", ""),
            source_file=data.get("source_file", ""),
            created_at=datetime.fromisoformat(data.get("created_at", datetime.now().isoformat())),
            updated_at=datetime.fromisoformat(data.get("updated_at", datetime.now().isoformat()))
        )

