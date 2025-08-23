"""
Aurora Builder XML Parser

Parses .dnd5e character files from Aurora Builder to extract character data
for use in the RPGIA combat system.
"""

import logging
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, Optional, List, Any
from dataclasses import dataclass

logger = logging.getLogger(__name__)


@dataclass
class AuroraCharacter:
    """Basic character data extracted from Aurora files"""
    name: str
    race: str
    character_class: str
    background: str
    level: int
    strength: int
    dexterity: int
    constitution: int
    intelligence: int
    wisdom: int
    charisma: int
    armor_class: Optional[int] = None
    hit_points: Optional[int] = None
    speed: Optional[int] = None
    proficiency_bonus: Optional[int] = None
    source_file: Optional[Path] = None
    spells: List[str] = None  # List of spell IDs the character knows
    
    def get_ability_modifier(self, ability: str) -> int:
        """Get ability modifier using D&D 5e formula"""
        ability_scores = {
            'strength': self.strength,
            'dexterity': self.dexterity,
            'constitution': self.constitution,
            'intelligence': self.intelligence,
            'wisdom': self.wisdom,
            'charisma': self.charisma
        }
        score = ability_scores.get(ability.lower(), 10)
        return (score - 10) // 2
    
    def get_spellcasting_ability(self) -> str:
        """Get the primary spellcasting ability for this character class"""
        spellcasting_abilities = {
            'wizard': 'intelligence',
            'sorcerer': 'charisma',
            'warlock': 'charisma',
            'cleric': 'wisdom',
            'druid': 'wisdom',
            'ranger': 'wisdom',
            'paladin': 'charisma',
            'bard': 'charisma',
            'artificer': 'intelligence'
        }
        return spellcasting_abilities.get(self.character_class.lower(), 'intelligence')
    
    def get_spell_save_dc(self) -> int:
        """Calculate spell save DC"""
        spellcasting_ability = self.get_spellcasting_ability()
        ability_modifier = self.get_ability_modifier(spellcasting_ability)
        return 8 + ability_modifier + self.proficiency_bonus
    
    def get_spell_attack_bonus(self) -> int:
        """Calculate spell attack bonus"""
        spellcasting_ability = self.get_spellcasting_ability()
        ability_modifier = self.get_ability_modifier(spellcasting_ability)
        return ability_modifier + self.proficiency_bonus


class AuroraParser:
    """Parser for Aurora Builder .dnd5e character files"""
    
    def __init__(self):
        self.logger = logging.getLogger(__name__)
    
    def parse_character_file(self, file_path: Path) -> Optional[AuroraCharacter]:
        """Parse a .dnd5e character file and extract basic character data"""
        try:
            self.logger.info(f"Parsing Aurora character file: {file_path}")
            
            # Parse XML
            tree = ET.parse(file_path)
            root = tree.getroot()
            
            # Extract basic character info
            name = self._get_text_content(root, ".//name", "Unknown")
            race = self._get_text_content(root, ".//race", "Unknown")
            character_class = self._get_text_content(root, ".//class", "Unknown")
            background = self._get_text_content(root, ".//background", "Unknown")
            level = int(self._get_text_content(root, ".//level", "1"))
            
            # Extract ability scores
            abilities_section = root.find(".//abilities")
            if abilities_section is None:
                self.logger.warning(f"No abilities section found in {file_path}")
                return None
            
            strength = int(self._get_text_content(abilities_section, "strength", "10"))
            dexterity = int(self._get_text_content(abilities_section, "dexterity", "10"))
            constitution = int(self._get_text_content(abilities_section, "constitution", "10"))
            intelligence = int(self._get_text_content(abilities_section, "intelligence", "10"))
            wisdom = int(self._get_text_content(abilities_section, "wisdom", "10"))
            charisma = int(self._get_text_content(abilities_section, "charisma", "10"))
            
            # Calculate proficiency bonus based on level
            proficiency_bonus = self._calculate_proficiency_bonus(level)
            
            # Extract spells
            spells = self._extract_spells(root)
            
            character = AuroraCharacter(
                name=name,
                race=race,
                character_class=character_class,
                background=background,
                level=level,
                strength=strength,
                dexterity=dexterity,
                constitution=constitution,
                intelligence=intelligence,
                wisdom=wisdom,
                charisma=charisma,
                spells=spells,
                proficiency_bonus=proficiency_bonus,
                source_file=file_path
            )
            
            self.logger.info(f"Successfully parsed character: {name}")
            return character
            
        except Exception as e:
            self.logger.error(f"Error parsing character file {file_path}: {e}")
            return None
    
    def _get_text_content(self, parent: ET.Element, xpath: str, default: str = "") -> str:
        """Get text content of an element, with fallback to default"""
        element = parent.find(xpath)
        if element is not None and element.text:
            return element.text.strip()
        return default
    
    def _calculate_proficiency_bonus(self, level: int) -> int:
        """Calculate proficiency bonus based on character level"""
        if level >= 17:
            return 6
        elif level >= 13:
            return 5
        elif level >= 9:
            return 4
        elif level >= 5:
            return 3
        else:
            return 2
    
    def _extract_spells(self, root: ET.Element) -> List[str]:
        """Extract spell IDs from character XML"""
        spells = []
        
        # Look for spell elements
        for spell_elem in root.findall(".//spell"):
            spell_id = spell_elem.get("id")
            if spell_id:
                spells.append(spell_id)
        
        # Also look for spell elements in other formats
        for spell_elem in root.findall(".//element[@type='Spell']"):
            spell_id = spell_elem.get("registered")
            if spell_id:
                spells.append(spell_id)
        
        return spells
    
    def discover_character_files(self, directory: Path) -> List[Path]:
        """Find all .dnd5e character files in a directory"""
        try:
            if not directory.exists():
                self.logger.warning(f"Directory does not exist: {directory}")
                return []
            
            character_files = list(directory.glob("*.dnd5e"))
            self.logger.info(f"Found {len(character_files)} character files in {directory}")
            return character_files
            
        except Exception as e:
            self.logger.error(f"Error discovering character files in {directory}: {e}")
            return []


if __name__ == "__main__":
    import sys
    
    logging.basicConfig(level=logging.INFO)
    
    if len(sys.argv) < 2:
        print("Usage: python src/aurora/parser.py <path_to_dnd5e_file_or_directory>")
        sys.exit(1)
    
    path = Path(sys.argv[1])
    parser = AuroraParser()
    
    if path.is_file() and path.suffix == '.dnd5e':
        # Parse single file
        character = parser.parse_character_file(path)
        if character:
            print(f"Parsed character: {character.name} (Level {character.level} {character.race} {character.character_class})")
            print(f"  STR: {character.strength} ({character.get_ability_modifier('strength'):+d})")
            print(f"  DEX: {character.dexterity} ({character.get_ability_modifier('dexterity'):+d})")
            print(f"  CON: {character.constitution} ({character.get_ability_modifier('constitution'):+d})")
            print(f"  INT: {character.intelligence} ({character.get_ability_modifier('intelligence'):+d})")
            print(f"  WIS: {character.wisdom} ({character.get_ability_modifier('wisdom'):+d})")
            print(f"  CHA: {character.charisma} ({character.get_ability_modifier('charisma'):+d})")
            print(f"  Proficiency Bonus: +{character.proficiency_bonus}")
        else:
            print("Failed to parse character file")
    elif path.is_dir():
        # Discover and parse all files in directory
        files = parser.discover_character_files(path)
        print(f"Found {len(files)} character files:")
        for file_path in files:
            character = parser.parse_character_file(file_path)
            if character:
                print(f"  - {character.name} (Level {character.level} {character.race} {character.character_class})")
            else:
                print(f"  - FAILED: {file_path.name}")
    else:
        print("Path must be a .dnd5e file or directory containing .dnd5e files")