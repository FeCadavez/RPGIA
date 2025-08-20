"""
Parser para arquivos XML do Aurora Builder
"""
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime

from .models import (
    AuroraCharacter, AuroraAbilityScores, AuroraProficiency,
    AuroraSpell, AuroraClass, AuroraRace, AuroraBackground,
    AuroraItem
)

logger = logging.getLogger(__name__)


class AuroraParser:
    """
    Parser para arquivos XML do Aurora Builder
    """
    
    def __init__(self, aurora_dir: str = "Aurora"):
        """
        Inicializa o parser
        
        Args:
            aurora_dir: Diretório onde estão os arquivos do Aurora Builder
        """
        self.aurora_dir = Path(aurora_dir)
        self.characters_dir = self.aurora_dir / "Characters"
        
    def parse_character_file(self, file_path: str) -> AuroraCharacter:
        """
        Faz o parse de um arquivo de personagem do Aurora Builder
        
        Args:
            file_path: Caminho para o arquivo .dnd5e
            
        Returns:
            AuroraCharacter: Personagem parseado
        """
        file_path = Path(file_path)
        
        if not file_path.exists():
            raise FileNotFoundError(f"Arquivo não encontrado: {file_path}")
        
        try:
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Extrair informações básicas
            character = self._parse_basic_info(root, str(file_path))
            
            # Extrair atributos
            character.ability_scores = self._parse_ability_scores(root)
            
            # Extrair raça
            character.race = self._parse_race(root)
            
            # Extrair classe
            character.character_class = self._parse_class(root)
            
            # Extrair background
            character.background = self._parse_background(root)
            
            # Extrair aparência
            self._parse_appearance(root, character)
            
            # Extrair proficiências
            character.proficiencies = self._parse_proficiencies(root)
            
            # Extrair magias
            character.spells = self._parse_spells(root)
            character.spell_slots = self._parse_spell_slots(root)
            
            # Extrair equipamento
            character.equipment = self._parse_equipment(root)
            character.currency = self._parse_currency(root)
            
            # Extrair informações adicionais
            self._parse_additional_info(root, character)
            
            logger.info(f"Personagem '{character.name}' parseado com sucesso")
            return character
            
        except Exception as e:
            logger.error(f"Erro ao fazer parse do arquivo {file_path}: {e}")
            raise
    
    def parse_all_characters(self) -> List[AuroraCharacter]:
        """
        Faz o parse de todos os arquivos de personagem no diretório
        
        Returns:
            List[AuroraCharacter]: Lista de personagens parseados
        """
        characters = []
        
        if not self.characters_dir.exists():
            logger.warning(f"Diretório de personagens não encontrado: {self.characters_dir}")
            return characters
        
        for file_path in self.characters_dir.glob("*.dnd5e"):
            try:
                character = self.parse_character_file(str(file_path))
                characters.append(character)
            except Exception as e:
                logger.error(f"Erro ao processar {file_path}: {e}")
                continue
        
        logger.info(f"Processados {len(characters)} personagens")
        return characters
    
    def _parse_basic_info(self, root: ET.Element, source_file: str) -> AuroraCharacter:
        """Extrai informações básicas do personagem"""
        # Informações de display
        display = root.find("display-properties")
        name = display.find("name").text if display.find("name") is not None else "Unknown"
        race = display.find("race").text if display.find("race") is not None else "Human"
        character_class = display.find("class").text if display.find("class") is not None else "Fighter"
        level = int(display.find("level").text) if display.find("level") is not None else 1
        
        # Informações de input
        input_elem = root.find("build/input")
        player_name = ""
        experience = 0
        gender = ""
        backstory = ""
        
        if input_elem is not None:
            player_name = input_elem.find("player-name").text if input_elem.find("player-name") is not None else ""
            experience = int(input_elem.find("experience").text) if input_elem.find("experience") is not None else 0
            gender = input_elem.find("gender").text if input_elem.find("gender") is not None else ""
            backstory = input_elem.find("backstory").text if input_elem.find("backstory") is not None else ""
        
        return AuroraCharacter(
            name=name,
            player_name=player_name,
            level=level,
            experience=experience,
            gender=gender,
            backstory=backstory,
            source_file=source_file
        )
    
    def _parse_ability_scores(self, root: ET.Element) -> AuroraAbilityScores:
        """Extrai os atributos do personagem"""
        abilities = root.find("build/abilities")
        if abilities is None:
            return AuroraAbilityScores()
        
        return AuroraAbilityScores(
            strength=int(abilities.find("strength").text) if abilities.find("strength") is not None else 10,
            dexterity=int(abilities.find("dexterity").text) if abilities.find("dexterity") is not None else 10,
            constitution=int(abilities.find("constitution").text) if abilities.find("constitution") is not None else 10,
            intelligence=int(abilities.find("intelligence").text) if abilities.find("intelligence") is not None else 10,
            wisdom=int(abilities.find("wisdom").text) if abilities.find("wisdom") is not None else 10,
            charisma=int(abilities.find("charisma").text) if abilities.find("charisma") is not None else 10
        )
    
    def _parse_race(self, root: ET.Element) -> AuroraRace:
        """Extrai informações da raça"""
        # Procurar por elementos de raça nos níveis
        race_name = "Human"
        subrace = ""
        size = "Medium"
        speed = 30
        traits = []
        languages = []
        
        # Procurar nos elementos do primeiro nível
        elements = root.find("build/elements")
        if elements is not None:
            for element in elements.findall("element[@type='Race']"):
                race_name = element.get("name", "Human")
                break
            
            # Procurar por subraça
            for element in elements.findall("element[@type='Sub Race']"):
                subrace = element.get("name", "")
                break
        
        # Extrair idiomas e características da raça
        for element in elements.findall("element[@type='Language']") if elements else []:
            lang_name = element.get("name", "")
            if lang_name:
                languages.append(lang_name)
        
        for element in elements.findall("element[@type='Racial Trait']") if elements else []:
            trait_name = element.get("name", "")
            if trait_name:
                traits.append(trait_name)
        
        return AuroraRace(
            name=race_name,
            subrace=subrace,
            size=size,
            speed=speed,
            traits=traits,
            languages=languages
        )
    
    def _parse_class(self, root: ET.Element) -> AuroraClass:
        """Extrai informações da classe"""
        class_name = "Fighter"
        level = 1
        archetype = ""
        features = []
        
        # Procurar por elementos de classe
        elements = root.find("build/elements")
        if elements is not None:
            for element in elements.findall("element[@type='Class']"):
                class_name = element.get("name", "Fighter")
                level = int(element.get("requiredLevel", "1"))
                break
            
            # Procurar por arquétipo
            for element in elements.findall("element[@type='Archetype']"):
                archetype = element.get("name", "")
                break
            
            # Procurar por características de classe
            for element in elements.findall("element[@type='Class Feature']"):
                feature_name = element.get("name", "")
                if feature_name:
                    features.append(feature_name)
        
        return AuroraClass(
            name=class_name,
            level=level,
            archetype=archetype,
            features=features
        )
    
    def _parse_background(self, root: ET.Element) -> AuroraBackground:
        """Extrai informações do background"""
        background_name = "Acolyte"
        feature = ""
        traits = []
        
        # Procurar por elementos de background
        elements = root.find("build/elements")
        if elements is not None:
            for element in elements.findall("element[@type='Background']"):
                background_name = element.get("name", "Acolyte")
                break
            
            # Procurar por características de background
            for element in elements.findall("element[@type='Background Feature']"):
                feature = element.get("name", "")
                break
        
        return AuroraBackground(
            name=background_name,
            feature=feature,
            traits=traits
        )
    
    def _parse_appearance(self, root: ET.Element, character: AuroraCharacter):
        """Extrai informações de aparência"""
        appearance = root.find("build/appearance")
        if appearance is None:
            return
        
        character.height = appearance.find("height").text if appearance.find("height") is not None else ""
        character.weight = appearance.find("weight").text if appearance.find("weight") is not None else ""
        character.age = appearance.find("age").text if appearance.find("age") is not None else ""
        character.eyes = appearance.find("eyes").text if appearance.find("eyes") is not None else ""
        character.skin = appearance.find("skin").text if appearance.find("skin") is not None else ""
        character.hair = appearance.find("hair").text if appearance.find("hair") is not None else ""
    
    def _parse_proficiencies(self, root: ET.Element) -> List[AuroraProficiency]:
        """Extrai proficienciências"""
        proficiencies = []
        
        elements = root.find("build/elements")
        if elements is None:
            return proficiencies
        
        for element in elements.findall("element[@type='Proficiency']"):
            name = element.get("name", "")
            if not name:
                continue
            
            # Determinar tipo baseado no nome
            prof_type = "skill"
            if "weapon" in name.lower():
                prof_type = "weapon"
            elif "armor" in name.lower():
                prof_type = "armor"
            elif "tool" in name.lower():
                prof_type = "tool"
            elif "language" in name.lower():
                prof_type = "language"
            
            proficiencies.append(AuroraProficiency(
                name=name,
                type=prof_type,
                source="class"  # Simplificado
            ))
        
        return proficiencies
    
    def _parse_spells(self, root: ET.Element) -> List[AuroraSpell]:
        """Extrai magias"""
        spells = []
        
        # Procurar na seção de magias
        magic = root.find("build/magic")
        if magic is None:
            return spells
        
        # Procurar por cantrips
        spellcasting = magic.find("spellcasting")
        if spellcasting is not None:
            cantrips = spellcasting.find("cantrips")
            if cantrips is not None:
                for spell in cantrips.findall("spell"):
                    spells.append(AuroraSpell(
                        name=spell.get("name", ""),
                        level=0,
                        spell_id=spell.get("id", "")
                    ))
            
            # Procurar por magias de nível
            spells_elem = spellcasting.find("spells")
            if spells_elem is not None:
                for spell in spells_elem.findall("spell"):
                    level = int(spell.get("level", "1"))
                    spells.append(AuroraSpell(
                        name=spell.get("name", ""),
                        level=level,
                        spell_id=spell.get("id", "")
                    ))
        
        return spells
    
    def _parse_spell_slots(self, root: ET.Element) -> Dict[str, int]:
        """Extrai slots de magia"""
        spell_slots = {}
        
        magic = root.find("build/magic")
        if magic is None:
            return spell_slots
        
        spellcasting = magic.find("spellcasting")
        if spellcasting is None:
            return spell_slots
        
        slots = spellcasting.find("slots")
        if slots is None:
            return spell_slots
        
        # Extrair slots por nível
        for i in range(1, 10):
            slot_key = f"s{i}"
            if slot_key in slots.attrib:
                spell_slots[f"level_{i}"] = int(slots.get(slot_key, "0"))
        
        return spell_slots
    
    def _parse_equipment(self, root: ET.Element) -> List[AuroraItem]:
        """Extrai equipamento"""
        equipment = []
        
        # Procurar por equipamento na seção de input
        input_elem = root.find("build/input")
        if input_elem is None:
            return equipment
        
        # Procurar por moeda
        currency_elem = input_elem.find("currency")
        if currency_elem is not None:
            equipment_elem = currency_elem.find("equipment")
            if equipment_elem is not None and equipment_elem.text:
                # Parsear equipamento como texto
                equipment_text = equipment_elem.text.strip()
                if equipment_text:
                    # Dividir por linhas e criar itens básicos
                    for line in equipment_text.split('\n'):
                        line = line.strip()
                        if line:
                            equipment.append(AuroraItem(
                                name=line,
                                type="gear"
                            ))
        
        return equipment
    
    def _parse_currency(self, root: ET.Element) -> Dict[str, int]:
        """Extrai moeda"""
        currency = {}
        
        input_elem = root.find("build/input")
        if input_elem is None:
            return currency
        
        currency_elem = input_elem.find("currency")
        if currency_elem is None:
            return currency
        
        currency["copper"] = int(currency_elem.find("copper").text) if currency_elem.find("copper") is not None else 0
        currency["silver"] = int(currency_elem.find("silver").text) if currency_elem.find("silver") is not None else 0
        currency["electrum"] = int(currency_elem.find("electrum").text) if currency_elem.find("electrum") is not None else 0
        currency["gold"] = int(currency_elem.find("gold").text) if currency_elem.find("gold") is not None else 0
        currency["platinum"] = int(currency_elem.find("platinum").text) if currency_elem.find("platinum") is not None else 0
        
        return currency
    
    def _parse_additional_info(self, root: ET.Element, character: AuroraCharacter):
        """Extrai informações adicionais"""
        input_elem = root.find("build/input")
        if input_elem is None:
            return
        
        # Procurar por notas
        notes = input_elem.find("notes")
        if notes is not None:
            left_note = notes.find("note[@column='left']")
            right_note = notes.find("note[@column='right']")
            
            if left_note is not None and left_note.text:
                character.notes += left_note.text + "\n"
            if right_note is not None and right_note.text:
                character.notes += right_note.text + "\n"
        
        # Procurar por quest
        quest = input_elem.find("quest")
        if quest is not None and quest.text:
            character.quest = quest.text
        
        # Procurar por aliados
        organization = input_elem.find("organization")
        if organization is not None:
            allies = organization.find("allies")
            if allies is not None and allies.text:
                character.allies = allies.text
