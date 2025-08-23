"""
Adventure-specific content extractors.
"""
import re
from typing import Dict, List, Optional, Set
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class AdventureData:
    """Structured adventure data."""
    title: Optional[str] = None
    author: Optional[str] = None
    adventure_type: str = "oneshot"
    setting: Optional[str] = None
    level_range: Optional[str] = None
    summary: Optional[str] = None
    npcs: List[Dict] = None
    monsters: List[Dict] = None
    locations: List[Dict] = None
    items: List[Dict] = None
    tables: Dict[str, List] = None
    nodes: Dict[int, str] = None
    dc_checks: List[Dict] = None
    special_rules: List[str] = None
    choices: List[Dict] = None
    
    def __post_init__(self):
        if self.npcs is None:
            self.npcs = []
        if self.monsters is None:
            self.monsters = []
        if self.locations is None:
            self.locations = []
        if self.items is None:
            self.items = []
        if self.tables is None:
            self.tables = {}
        if self.nodes is None:
            self.nodes = {}
        if self.dc_checks is None:
            self.dc_checks = []
        if self.special_rules is None:
            self.special_rules = []
        if self.choices is None:
            self.choices = []


class AdventureExtractor:
    """Extract adventure-specific content from segmented text."""
    
    def __init__(self):
        # Patterns for finding ALL-CAPS names
        self.caps_name_pattern = r'\\b[A-Z][A-Z\\s]{2,}[A-Z]\\b'
        
        # Level range patterns
        self.level_patterns = [
            r'(\\d+)(?:st|nd|rd|th)?\\s*(?:to|-)\\s*(\\d+)(?:st|nd|rd|th)?\\s*level',
            r'level\\s*(\\d+)(?:[-–]*(\\d+))?',
            r'characters?\\s*level\\s*(\\d+)(?:[-–]*(\\d+))?',
        ]
        
        # Setting indicators
        self.setting_keywords = [
            'fantasy', 'medieval', 'kingdom', 'magic', 'dungeon',
            'ancient', 'mystical', 'realm', 'empire', 'wilderness'
        ]
        
        # Table patterns
        self.table_patterns = [
            r'(\\d+)[-–](\\d+):\\s*(.+)',  # Range format: 1-3: goblins
            r'(\\d+):\\s*(.+)',  # Single number: 1: skeleton
            r'd(\\d+)\\s+(.+?)\\s*\\n([\\d\\s\\w\\n:.-]+)',  # Dice table format
        ]
    
    def extract_adventure_data(self, segmented_data: Dict) -> AdventureData:
        """
        Extract structured adventure data from segmented content.
        
        Args:
            segmented_data: Output from segmenter
            
        Returns:
            AdventureData object with extracted information
        """
        data = AdventureData()
        
        # Basic metadata
        data.title = self._clean_title(segmented_data.get('title'))
        data.author = segmented_data.get('author')
        
        # Extract from sections
        sections = segmented_data.get('sections', {})
        data.summary = self._extract_summary(sections)
        data.setting = self._extract_setting(sections, segmented_data.get('raw_text', ''))
        data.level_range = self._extract_level_range(segmented_data.get('raw_text', ''))
        
        # Extract NPCs and monsters
        data.npcs = self._extract_npcs(segmented_data.get('raw_text', ''))
        data.monsters = self._extract_monsters(segmented_data.get('stat_blocks', []))
        
        # Extract locations and items
        data.locations = self._extract_locations(segmented_data.get('raw_text', ''))
        data.items = self._extract_items(segmented_data.get('raw_text', ''))
        
        # Extract tables
        data.tables = self._extract_tables(segmented_data.get('raw_text', ''))
        
        # Copy processed data
        data.nodes = segmented_data.get('nodes', {})
        data.dc_checks = segmented_data.get('dc_checks', [])
        data.choices = segmented_data.get('choices', [])
        
        # Extract special rules
        data.special_rules = self._extract_special_rules(segmented_data.get('raw_text', ''))
        
        return data
    
    def _clean_title(self, title: Optional[str]) -> Optional[str]:
        """Clean and validate title."""
        if not title:
            return None
            
        title = title.strip()
        
        # Remove common artifacts
        title = re.sub(r'^(The\\s+)?', '', title)
        title = re.sub(r'\\s*v?\\d+\\.\\d+\\s*$', '', title)  # Remove version
        title = re.sub(r'\\s*by\\s+.+$', '', title, flags=re.IGNORECASE)  # Remove author
        
        # Skip obvious non-titles
        if (len(title) < 3 or 
            title.lower() in ['adventure', 'pdf', 'document'] or
            re.match(r'^\\d+$', title)):
            return None
            
        return title.strip()
    
    def _extract_summary(self, sections: Dict[str, str]) -> Optional[str]:
        """Extract adventure summary from sections."""
        # Try adventure summary section first
        if 'summary' in sections:
            summary = sections['summary'].strip()
            if len(summary) > 20:
                return summary[:500] + "..." if len(summary) > 500 else summary
        
        # Try about section
        if 'about' in sections:
            about = sections['about'].strip()
            # Look for summary-like content
            lines = about.split('\\n')
            summary_lines = []
            for line in lines:
                line = line.strip()
                if (len(line) > 30 and 
                    not line.startswith('The') and 
                    not 'version' in line.lower()):
                    summary_lines.append(line)
                if len(summary_lines) >= 3:  # Take first few good lines
                    break
            
            if summary_lines:
                summary = ' '.join(summary_lines)
                return summary[:500] + "..." if len(summary) > 500 else summary
        
        return None
    
    def _extract_setting(self, sections: Dict[str, str], full_text: str) -> Optional[str]:
        """Extract adventure setting/theme."""
        # Look in sections first
        for section_name, content in sections.items():
            content_lower = content.lower()
            for keyword in self.setting_keywords:
                if keyword in content_lower:
                    # Extract sentence containing the keyword
                    sentences = re.split(r'[.!?]', content)
                    for sentence in sentences:
                        if keyword in sentence.lower():
                            return sentence.strip()[:200]
        
        # Default fallback
        if any(word in full_text.lower() for word in ['magic', 'dragon', 'dungeon']):
            return "Fantasy adventure"
        
        return "Adventure setting"
    
    def _extract_level_range(self, text: str) -> Optional[str]:
        """Extract recommended character level range."""
        for pattern in self.level_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                if match.group(2):  # Range
                    return f"{match.group(1)}-{match.group(2)}"
                else:  # Single level
                    return match.group(1)
        
        return None
    
    def _extract_npcs(self, text: str) -> List[Dict]:
        """Extract NPC information using ALL-CAPS detection."""
        npcs = []
        
        # Find all ALL-CAPS names
        caps_names = set(re.findall(self.caps_name_pattern, text))
        
        # Filter out obvious non-names
        filtered_names = set()
        for name in caps_names:
            name = name.strip()
            if (len(name) >= 3 and 
                not re.match(r'^[A-Z\\s]*S$', name) and  # Plural markers
                not name in ['THE', 'AND', 'FOR', 'BUT', 'ALL', 'YOU', 'ARE']):
                filtered_names.add(name)
        
        # For each name, try to find context
        for name in filtered_names:
            context = self._find_npc_context(text, name)
            if context:
                npc = {
                    'name': name.title(),
                    'description': context,
                    'attributes': {},
                    'role': self._infer_npc_role(context)
                }
                npcs.append(npc)
        
        return npcs[:10]  # Limit to avoid noise
    
    def _find_npc_context(self, text: str, name: str) -> Optional[str]:
        """Find descriptive context around an NPC name."""
        # Find the first substantial mention
        pattern = rf'\\b{re.escape(name)}\\b'
        match = re.search(pattern, text)
        if not match:
            return None
        
        # Get surrounding context
        start = max(0, match.start() - 100)
        end = min(len(text), match.end() + 200)
        context = text[start:end]
        
        # Extract the most relevant sentence
        sentences = re.split(r'[.!?\\n]', context)
        for sentence in sentences:
            if name in sentence and len(sentence.strip()) > 10:
                return sentence.strip()[:200]
        
        return None
    
    def _infer_npc_role(self, description: str) -> str:
        """Infer NPC role from description."""
        description_lower = description.lower()
        
        if any(word in description_lower for word in ['king', 'queen', 'prince', 'ruler']):
            return 'nobility'
        elif any(word in description_lower for word in ['merchant', 'trader', 'sells']):
            return 'merchant'
        elif any(word in description_lower for word in ['guard', 'soldier', 'captain']):
            return 'guard'
        elif any(word in description_lower for word in ['wizard', 'mage', 'magic']):
            return 'spellcaster'
        elif any(word in description_lower for word in ['priest', 'cleric', 'temple']):
            return 'religious'
        else:
            return 'character'
    
    def _extract_monsters(self, stat_blocks: List[Dict]) -> List[Dict]:
        """Extract monster data from stat blocks."""
        monsters = []
        
        for block in stat_blocks:
            parsed = block.get('parsed', {})
            if parsed:  # Only include if we successfully parsed data
                
                # Try to extract monster name from the block text
                name = self._extract_monster_name(block.get('raw_text', ''))
                
                monster = {
                    'name': name or 'Unknown Creature',
                    'armor_class': parsed.get('ac'),
                    'hit_points': parsed.get('hp'),
                    'speed': parsed.get('speed'),
                    'abilities': {
                        'str': parsed.get('str'),
                        'dex': parsed.get('dex'),
                        'con': parsed.get('con'),
                        'int': parsed.get('int'),
                        'wis': parsed.get('wis'),
                        'cha': parsed.get('cha')
                    },
                    'challenge_rating': self._extract_challenge_rating(block.get('raw_text', ''))
                }
                
                # Remove None values
                monster = {k: v for k, v in monster.items() if v is not None}
                if monster.get('abilities'):
                    monster['abilities'] = {k: v for k, v in monster['abilities'].items() if v is not None}
                
                monsters.append(monster)
        
        return monsters
    
    def _extract_monster_name(self, block_text: str) -> Optional[str]:
        """Extract monster name from stat block text."""
        lines = block_text.split('\\n')
        for line in lines[:5]:  # Check first few lines
            line = line.strip()
            # Look for title-case names before stat block starts
            if (len(line) > 2 and 
                not 'Armor Class' in line and 
                not 'Hit Points' in line and
                re.match(r'^[A-Z][a-z]+(?:\\s+[A-Z][a-z]+)*', line)):
                return line
        return None
    
    def _extract_challenge_rating(self, block_text: str) -> Optional[str]:
        """Extract challenge rating from stat block."""
        cr_match = re.search(r'Challenge\\s+([\\d/]+)', block_text)
        if cr_match:
            return cr_match.group(1)
        return None
    
    def _extract_locations(self, text: str) -> List[Dict]:
        """Extract location information."""
        locations = []
        
        # Look for numbered areas/rooms
        room_pattern = r'(\\d+[a-z]?)[.:]?\\s+([A-Z][^\\n]+?)(?=\\n|$)'
        matches = re.finditer(room_pattern, text)
        
        for match in matches:
            room_num = match.group(1)
            room_name = match.group(2).strip()
            
            if len(room_name) > 5 and len(room_name) < 100:
                # Get more context
                context_start = match.end()
                context_end = min(len(text), context_start + 300)
                context = text[context_start:context_end]
                
                location = {
                    'name': room_name,
                    'identifier': room_num,
                    'description': context.split('\\n')[0][:200] if context else ""
                }
                locations.append(location)
        
        return locations[:15]  # Reasonable limit
    
    def _extract_items(self, text: str) -> List[Dict]:
        """Extract item information."""
        items = []
        
        # Look for bold-faced items (mentioned in instructions)
        bold_pattern = r'\\*\\*(.+?)\\*\\*|\\*(.+?)\\*'
        matches = re.finditer(bold_pattern, text)
        
        for match in matches:
            item_name = match.group(1) or match.group(2)
            if item_name and len(item_name) > 2:
                # Get context
                start = max(0, match.start() - 50)
                end = min(len(text), match.end() + 100)
                context = text[start:end]
                
                item = {
                    'name': item_name.strip(),
                    'description': context.strip()[:150]
                }
                
                # Try to extract damage/properties
                if re.search(r'1d\\d+', context):
                    damage_match = re.search(r'(1d\\d+)(?:\\s*(\\w+))?', context)
                    if damage_match:
                        item['damage'] = damage_match.group(1)
                        if damage_match.group(2):
                            item['damage_type'] = damage_match.group(2)
                
                # Try to extract weight
                weight_match = re.search(r'weighs?\\s+(\\d+)\\s*lbs?', context)
                if weight_match:
                    item['weight'] = f"{weight_match.group(1)} lbs"
                
                items.append(item)
        
        return items[:20]  # Reasonable limit
    
    def _extract_tables(self, text: str) -> Dict[str, List]:
        """Extract random tables."""
        tables = {}
        
        # Look for encounter tables
        for pattern in self.table_patterns:
            matches = list(re.finditer(pattern, text, re.MULTILINE))
            if matches:
                table_entries = []
                for match in matches:
                    if len(match.groups()) == 3:  # Range format
                        entry = f"{match.group(1)}-{match.group(2)}: {match.group(3)}"
                    else:  # Single number format
                        entry = f"{match.group(1)}: {match.group(2)}"
                    table_entries.append(entry)
                
                if table_entries:
                    tables['encounters'] = table_entries[:20]  # Limit entries
                break
        
        return tables
    
    def _extract_special_rules(self, text: str) -> List[str]:
        """Extract special rules and mechanics."""
        rules = []
        
        # Look for rule-like patterns
        rule_patterns = [
            r'Rule[s]?:\\s*(.+?)(?=\\n\\n|\\n[A-Z]|$)',
            r'Special\\s*:\\s*(.+?)(?=\\n\\n|\\n[A-Z]|$)',
            r'Note[s]?:\\s*(.+?)(?=\\n\\n|\\n[A-Z]|$)',
        ]
        
        for pattern in rule_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE | re.DOTALL)
            for match in matches:
                rule = match.group(1).strip()
                if len(rule) > 10:
                    rules.append(rule[:300])  # Limit length
        
        return rules[:10]  # Reasonable limit

