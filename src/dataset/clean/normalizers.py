"""
Text normalization utilities for cleaning extracted PDF text.
"""
import re
from typing import List, Set, Tuple
from collections import Counter
import logging

logger = logging.getLogger(__name__)


class TextNormalizer:
    """Normalizes and cleans extracted text from PDFs."""
    
    def __init__(self):
        # Common footer/header patterns to remove
        self.common_patterns = [
            r'v\d+\.\d+',  # Version numbers
            r'Page \d+ of \d+',
            r'\d+',  # Standalone page numbers
            r'www\.\w+\.com',  # URLs
            r'by J\.?C\.? Connors?',  # Author attribution
            r'^\s*\d+\s*$',  # Page numbers on their own line
        ]
        
        # Hyphenation patterns
        self.hyphen_patterns = [
            (r'(\w+)-\s*\n\s*(\w+)', r'\1\2'),  # Word broken across lines
            (r'(\w+)-\s*\n\s*([a-z]+)', r'\1\2'),  # Specific case for lowercase continuation
        ]
        
        # Ligature corrections
        self.ligature_fixes = {
            'ﬁ': 'fi',
            'ﬂ': 'fl',
            'ﬀ': 'ff',
            'ﬃ': 'ffi',
            'ﬄ': 'ffl',
            '–': '-',  # En dash to hyphen
            '—': '--',  # Em dash to double hyphen
            '"': '"',  # Smart quotes to regular quotes
            '"': '"',
            ''': "'",
            ''': "'",
        }
    
    def normalize_text(self, text: str, remove_headers_footers: bool = True) -> str:
        """
        Full text normalization pipeline.
        
        Args:
            text: Raw extracted text
            remove_headers_footers: Whether to remove repetitive headers/footers
            
        Returns:
            Normalized text
        """
        # Step 1: Fix ligatures
        text = self._fix_ligatures(text)
        
        # Step 2: Fix hyphenation
        text = self._fix_hyphenation(text)
        
        # Step 3: Remove headers/footers if requested
        if remove_headers_footers:
            text = self._remove_repetitive_content(text)
        
        # Step 4: Clean up spacing and formatting
        text = self._normalize_spacing(text)
        
        # Step 5: Remove obvious layout artifacts
        text = self._remove_layout_artifacts(text)
        
        return text
    
    def _fix_ligatures(self, text: str) -> str:
        """Fix common ligatures and special characters."""
        for wrong, correct in self.ligature_fixes.items():
            text = text.replace(wrong, correct)
        return text
    
    def _fix_hyphenation(self, text: str) -> str:
        """Fix words broken by hyphens across lines."""
        for pattern, replacement in self.hyphen_patterns:
            text = re.sub(pattern, replacement, text, flags=re.MULTILINE)
        return text
    
    def _remove_repetitive_content(self, text: str) -> str:
        """Remove repetitive headers and footers using n-gram frequency analysis."""
        lines = text.split('\\n')
        
        # Find repetitive 3-grams (sequences of 3 consecutive lines)
        trigrams = []
        for i in range(len(lines) - 2):
            trigram = tuple(lines[i:i+3])
            if all(line.strip() for line in trigram):  # Skip empty lines
                trigrams.append((i, trigram))
        
        # Count trigram frequency
        trigram_counts = Counter(trigram for _, trigram in trigrams)
        
        # Mark lines that are part of frequent trigrams for removal
        lines_to_remove = set()
        for (start_idx, trigram), count in trigram_counts.items():
            # If trigram appears 3+ times, likely header/footer
            if count >= 3:
                for i, (line_idx, tri) in enumerate(trigrams):
                    if tri == trigram:
                        # Mark all 3 lines of this trigram
                        lines_to_remove.update(range(line_idx, line_idx + 3))
        
        # Remove marked lines
        cleaned_lines = [
            line for i, line in enumerate(lines) 
            if i not in lines_to_remove
        ]
        
        return '\\n'.join(cleaned_lines)
    
    def _normalize_spacing(self, text: str) -> str:
        """Normalize spacing and line breaks."""
        # Replace multiple spaces with single space
        text = re.sub(r' +', ' ', text)
        
        # Replace multiple newlines with double newline (paragraph break)
        text = re.sub(r'\\n\\s*\\n\\s*\\n+', '\\n\\n', text)
        
        # Clean up whitespace around newlines
        text = re.sub(r' *\\n *', '\\n', text)
        
        # Fix broken sentences that span multiple lines
        # Look for sentences that end with lowercase and continue on next line
        text = re.sub(r'([a-z])\\n([a-z])', r'\\1 \\2', text)
        
        # Fix broken sentences that span multiple lines (more aggressive)
        # Look for lines that end with lowercase and next line starts with lowercase
        lines = text.split('\\n')
        fixed_lines = []
        for i, line in enumerate(lines):
            if i > 0 and lines[i-1].strip() and line.strip():
                # If previous line ends with lowercase and current line starts with lowercase
                if (lines[i-1].strip()[-1].islower() and 
                    line.strip() and line.strip()[0].islower()):
                    # Merge with previous line
                    if fixed_lines:
                        fixed_lines[-1] = fixed_lines[-1] + ' ' + line.strip()
                    continue
            fixed_lines.append(line)
        text = '\\n'.join(fixed_lines)
        
        # Ensure proper line breaks around important markers
        # Add line breaks before numbered paragraphs
        text = re.sub(r'(\\S)\\s*(#\\d+)', r'\\1\\n\\2', text)
        
        # Add line breaks after certain patterns
        text = re.sub(r'(go to \\d+\\.)\\s*(\\w)', r'\\1\\n\\2', text)
        
        # Add line breaks before section headers
        text = re.sub(r'(\\S)\\s*(About the Adventure|Adventure Summary)', r'\\1\\n\\2', text, flags=re.IGNORECASE)
        
        return text.strip()
    
    def _remove_layout_artifacts(self, text: str) -> str:
        """Remove obvious layout artifacts and noise."""
        lines = text.split('\\n')
        cleaned_lines = []
        
        for line in lines:
            line = line.strip()
            
            # Skip obviously invalid lines
            if self._is_layout_artifact(line):
                continue
                
            cleaned_lines.append(line)
        
        return '\\n'.join(cleaned_lines)
    
    def _is_layout_artifact(self, line: str) -> bool:
        """Check if a line is likely a layout artifact."""
        line = line.strip()
        
        # Empty lines are fine
        if not line:
            return False
        
        # Check against common patterns
        for pattern in self.common_patterns:
            if re.fullmatch(pattern, line, re.IGNORECASE):
                return True
        
        # Very short lines with only punctuation/numbers
        if len(line) <= 3 and re.match(r'^[\\d\\W]+$', line):
            return True
            
        # Lines with only repeated characters
        if len(set(line.replace(' ', ''))) <= 2 and len(line) > 10:
            return True
        
        return False
    
    def preserve_structure_markers(self, text: str) -> str:
        """
        Ensure important structural markers are preserved.
        """
        # Protect paragraph numbers
        text = re.sub(r'^\\s*(#\\d+)\\s*$', r'\\n\\1\\n', text, flags=re.MULTILINE)
        
        # Protect DC checks
        text = re.sub(r'(DC\\s+\\d+)', r'\\n\\1', text)
        
        # Protect section headers
        text = re.sub(r'^\\s*(About the Adventure|Adventure Summary|The Beginning)\\s*$', 
                     r'\\n\\1\\n', text, flags=re.MULTILINE | re.IGNORECASE)
        
        return text
