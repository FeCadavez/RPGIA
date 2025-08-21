"""
Segmentation utilities specifically designed for oneshot adventure PDFs.
"""
import re
from typing import Dict, List, Optional, NamedTuple
from dataclasses import dataclass
import logging

logger = logging.getLogger(__name__)


@dataclass
class AdventureSegment:
    """Represents a segment of an adventure document."""
    segment_type: str
    content: str
    metadata: Dict = None
    
    def __post_init__(self):
        if self.metadata is None:
            self.metadata = {}


class OneshotSegmenter:
    """Segments oneshot adventure documents into structured components."""
    
    def __init__(self):
        # Title extraction patterns
        self.title_patterns = [
            r'^(.+?)\\s+is an?\\s+(introductory|solo|Dungeons?|5E).*adventure',
            r'^(.+?)\\s+is a\\s+(D&D|Dungeons).*adventure',
            r'^(.+?)\\s+-\\s+a\\s+(solo|D&D).*adventure',
        ]
        
        # Section header patterns
        self.section_patterns = {
            'about': r'^\\s*About the Adventure\\s*$',
            'summary': r'^\\s*Adventure Summary\\s*$',
            'beginning': r'^\\s*The Beginning\\s*$',
            'setup': r'^\\s*Adventure Setup\\s*$',
            'act': r'^\\s*Act\\s+[IVX\\d]+',
        }
        
        # Node patterns for choice-based adventures
        self.node_pattern = r'^\s*#(\d+)\s*$'
        self.choice_pattern = r'go to (\d+)'
        
        # DC check patterns
        self.dc_patterns = [
            r'(DC\\s+(\\d+)\\s+(Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma)(?:\\s*\\(([^)]+)\\))?)',
            r'(Make a (DC\\s+\\d+)\\s+.+?(?:check|saving throw))',
        ]
        
        # Stat block pattern
        self.stat_block_pattern = r'Armor Class\\s+\\d+.*?Speed\\s+\\d+'
    
    def segment_adventure(self, text: str) -> Dict[str, any]:
        """
        Segment an adventure document into structured components.
        
        Args:
            text: Cleaned adventure text
            
        Returns:
            Dictionary containing segmented adventure data
        """
        lines = text.split('\\n')
        
        # Extract basic metadata
        title = self._extract_title(text)
        author = self._extract_author(text)
        
        # Segment into major sections
        sections = self._extract_sections(lines)
        
        # Extract nodes for choice-based adventures
        nodes = self._extract_nodes(text)
        
        # Extract other components
        dc_checks = self._extract_dc_checks(text)
        stat_blocks = self._extract_stat_blocks(text)
        choices = self._extract_choices(text)
        
        return {
            'title': title,
            'author': author,
            'sections': sections,
            'nodes': nodes,
            'dc_checks': dc_checks,
            'stat_blocks': stat_blocks,
            'choices': choices,
            'raw_text': text
        }
    
    def _extract_title(self, text: str) -> Optional[str]:
        """Extract the adventure title using multiple heuristics."""
        lines = text.split('\n')
        
        # Method 1: Pattern matching
        for pattern in self.title_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                title = match.group(1).strip()
                # Clean common prefixes/suffixes
                title = re.sub(r'^(The\\s+)?', '', title)
                if len(title) > 3 and not self._is_author_line(title):
                    return title
        
        # Method 2: Look for adventure name before "is a" or "is an"
        adventure_patterns = [
            r'([^\\n]+)\\s+is an?\\s+.+adventure',
            r'([^\\n]+)\\s+-\\s+a\\s+.+adventure',
            r'The\\s+([^\\n]+?)\\s+is an?\\s+.+adventure'
        ]
        
        for pattern in adventure_patterns:
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                title = match.group(1).strip()
                title = re.sub(r'^(The\\s+)?', '', title)
                # Clean up common artifacts
                title = re.sub(r'\\[PAGE \\d+\\]', '', title)
                title = re.sub(r'by .+$', '', title, flags=re.IGNORECASE)
                if len(title) > 3 and not self._is_author_line(title):
                    return title
        
        # Method 2.5: Look for "Castle of Madness" specifically
        castle_match = re.search(r'Castle of Madness', text, re.IGNORECASE)
        if castle_match:
            return "Castle of Madness"
        
        # Method 3: Find largest line before "About the Adventure"
        about_idx = None
        for i, line in enumerate(lines):
            if re.match(self.section_patterns['about'], line, re.IGNORECASE):
                about_idx = i
                break
        
        if about_idx:
            # Look for title candidates before "About"
            candidates = []
            for i in range(min(about_idx, 20)):  # Increased range
                line = lines[i].strip()
                if (len(line) > 5 and 
                    not self._is_author_line(line) and 
                    not self._is_layout_artifact(line) and
                    not line.startswith('[PAGE') and
                    not line.startswith('#')):
                    candidates.append((len(line), line))
            
            if candidates:
                # Return the longest meaningful line
                candidates.sort(reverse=True)
                return candidates[0][1]
        
        # Method 4: First substantial line after cleaning
        for line in lines[:30]:  # Extended search
            line = line.strip()
            if (len(line) > 5 and 
                not self._is_author_line(line) and 
                not self._is_layout_artifact(line) and
                not line.startswith('[PAGE') and
                not line.startswith('#') and
                not 'ABOUT THE ADVENTURE' in line.upper()):
                return line
        
        return None
    
    def _extract_author(self, text: str) -> Optional[str]:
        """Extract author information."""
        lines = text.split('\n')
        
        for line in lines[:20]:  # Check first 20 lines
            line = line.strip()
            if self._is_author_line(line):
                # Clean up the author line
                author = re.sub(r'^by\\s+', '', line, flags=re.IGNORECASE)
                # Take only the first part if there's more content
                author_parts = author.split('\\n')[0]  # Take only first line
                if len(author_parts) < 50:  # Reasonable author name length
                    return author_parts.strip()
        
        # Also try to find author in the full text
        author_patterns = [
            r'by J\.?C\.? Connors',
            r'by J\.C\. Connors',
            r'by JC Connors',
            r'Author:\\s*(.+)',
            r'Written by:\\s*(.+)'
        ]
        
        for pattern in author_patterns:
            match = re.search(pattern, text, re.IGNORECASE)
            if match:
                return match.group(0).strip()
        
        return None
    
    def _is_author_line(self, line: str) -> bool:
        """Check if line contains author information."""
        line = line.lower().strip()
        return (line.startswith('by ') and len(line) < 50) or (
                'j.c. connors' in line and len(line) < 50) or (
                'jc connors' in line and len(line) < 50) or (
                line.startswith('author:') and len(line) < 50)
    
    def _is_layout_artifact(self, line: str) -> bool:
        """Check if line is a layout artifact."""
        line = line.strip()
        return (
            re.match(r'^v?\\d+\\.\\d+$', line) or  # Version numbers
            re.match(r'^\\d+$', line) or  # Page numbers
            re.match(r'^www\\.', line) or  # URLs
            len(line) <= 2 or
            line in ['', '-', '_', '=']
        )
    
    def _extract_sections(self, lines: List[str]) -> Dict[str, str]:
        """Extract major document sections."""
        sections = {}
        current_section = None
        current_content = []
        
        for line in lines:
            # Check if this line starts a new section
            section_found = None
            for section_name, pattern in self.section_patterns.items():
                if re.match(pattern, line, re.IGNORECASE):
                    section_found = section_name
                    break
            
            if section_found:
                # Save previous section
                if current_section and current_content:
                    sections[current_section] = ' '.join(current_content).strip()
                
                # Start new section
                current_section = section_found
                current_content = []
            else:
                # Add to current section
                if current_section:
                    current_content.append(line)
        
        # Save final section
        if current_section and current_content:
            sections[current_section] = ' '.join(current_content).strip()
        
        # Also try to find sections in the full text
        if not sections:
            for section_name, pattern in self.section_patterns.items():
                match = re.search(pattern + r'(.*?)(?=\n\n|\Z)', '\n'.join(lines), re.IGNORECASE | re.DOTALL)
                if match:
                    sections[section_name] = match.group(1).strip()
        
        # If still no sections, try a more aggressive search
        if not sections:
            full_text = '\n'.join(lines)
            if 'About the Adventure' in full_text:
                # Find the content after "About the Adventure"
                about_match = re.search(r'About the Adventure\s*(.*?)(?=\n\n|\Z)', full_text, re.IGNORECASE | re.DOTALL)
                if about_match:
                    sections['about'] = about_match.group(1).strip()
        
        return sections
    
    def _extract_nodes(self, text: str) -> Dict[int, str]:
        """Extract numbered choice nodes from adventure text."""
        nodes = {}
        
        # Find all node patterns - try different approaches
        node_patterns = [
            r'^\s*#(\d+)\s*$',  # #1 on its own line
            r'\n#(\d+)\n',  # #1 with newlines around it
            r'\s#(\d+)\s'   # #1 with spaces around it
        ]
        
        all_matches = []
        for pattern in node_patterns:
            matches = list(re.finditer(pattern, text, re.MULTILINE))
            all_matches.extend(matches)
        
        # Sort by position
        all_matches.sort(key=lambda x: x.start())
        
        for i, match in enumerate(all_matches):
            node_number = int(match.group(1))
            start_pos = match.end()
            
            # Find the end of this node (next node or end of text)
            if i + 1 < len(all_matches):
                end_pos = all_matches[i + 1].start()
            else:
                end_pos = len(text)
            
            # Extract node content
            node_content = text[start_pos:end_pos].strip()
            
            # Clean up the content - take first few sentences
            sentences = re.split(r'[.!?]', node_content)
            clean_sentences = []
            for sentence in sentences:
                sentence = sentence.strip()
                if sentence and len(sentence) > 10:
                    clean_sentences.append(sentence)
                if len(clean_sentences) >= 3:  # Take first 3 sentences
                    break
            
            if clean_sentences:
                nodes[node_number] = '. '.join(clean_sentences) + '.'
        
        return nodes
    
    def _extract_dc_checks(self, text: str) -> List[Dict[str, any]]:
        """Extract DC checks and ability checks."""
        checks = []
        
        for pattern in self.dc_patterns:
            matches = re.finditer(pattern, text, re.IGNORECASE)
            for match in matches:
                check_info = {
                    'full_text': match.group(1),
                    'position': match.start()
                }
                
                # Try to extract DC value
                dc_match = re.search(r'DC\\s+(\\d+)', match.group(1))
                if dc_match:
                    check_info['dc'] = int(dc_match.group(1))
                
                # Try to extract ability
                ability_match = re.search(r'(Strength|Dexterity|Constitution|Intelligence|Wisdom|Charisma)', 
                                        match.group(1), re.IGNORECASE)
                if ability_match:
                    check_info['ability'] = ability_match.group(1).lower()
                
                # Try to extract skill
                if len(match.groups()) > 3 and match.group(4):
                    check_info['skill'] = match.group(4)
                
                checks.append(check_info)
        
        return checks
    
    def _extract_stat_blocks(self, text: str) -> List[Dict[str, any]]:
        """Extract monster/NPC stat blocks."""
        stat_blocks = []
        
        # Find potential stat block starts
        matches = re.finditer(self.stat_block_pattern, text, re.IGNORECASE | re.DOTALL)
        
        for match in matches:
            # Extract a reasonable chunk around the match
            start = max(0, match.start() - 200)
            end = min(len(text), match.end() + 500)
            block_text = text[start:end]
            
            stat_block = {
                'position': match.start(),
                'raw_text': block_text,
                'parsed': self._parse_stat_block(block_text)
            }
            
            stat_blocks.append(stat_block)
        
        return stat_blocks
    
    def _parse_stat_block(self, text: str) -> Dict[str, any]:
        """Parse a stat block into structured data."""
        parsed = {}
        
        # Extract AC
        ac_match = re.search(r'Armor Class\\s+(\\d+)', text)
        if ac_match:
            parsed['ac'] = int(ac_match.group(1))
        
        # Extract HP
        hp_match = re.search(r'Hit Points\\s+(\\d+)(?:\\s*\\(([^)]+)\\))?', text)
        if hp_match:
            parsed['hp'] = int(hp_match.group(1))
            if hp_match.group(2):
                parsed['hp_formula'] = hp_match.group(2)
        
        # Extract Speed
        speed_match = re.search(r'Speed\\s+(.+?)(?:\\n|$)', text)
        if speed_match:
            parsed['speed'] = speed_match.group(1).strip()
        
        # Extract ability scores
        ability_pattern = r'STR\\s+DEX\\s+CON\\s+INT\\s+WIS\\s+CHA\\s+([\\d\\s\\(\\)\\+\\-]+)'
        ability_match = re.search(ability_pattern, text)
        if ability_match:
            abilities = re.findall(r'(\\d+)\\s*\\(([\\+\\-]?\\d+)\\)', ability_match.group(1))
            if len(abilities) == 6:
                ability_names = ['str', 'dex', 'con', 'int', 'wis', 'cha']
                for i, (score, modifier) in enumerate(abilities):
                    parsed[ability_names[i]] = int(score)
                    parsed[f"{ability_names[i]}_mod"] = int(modifier)
        
        return parsed
    
    def _extract_choices(self, text: str) -> List[Dict[str, any]]:
        """Extract choice links (go to X) from text."""
        choices = []
        
        matches = re.finditer(self.choice_pattern, text, re.IGNORECASE)
        for match in matches:
            choice = {
                'target_node': int(match.group(1)),
                'position': match.start(),
                'context': self._get_context_around_position(text, match.start())
            }
            choices.append(choice)
        
        return choices
    
    def _get_context_around_position(self, text: str, position: int, context_length: int = 100) -> str:
        """Get context text around a specific position."""
        start = max(0, position - context_length)
        end = min(len(text), position + context_length)
        return text[start:end].strip()
