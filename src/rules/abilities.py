"""
Ability Scores and Proficiency Bonus Calculations

Implements SRD 5.1 ability score mechanics including:
- Ability score modifiers (floor((score-10)/2))
- Proficiency bonus by level (SRD table)
- Skill checks and saving throws
- Passive perception calculation
"""

from typing import Dict, Optional
from pydantic import BaseModel, Field, validator
import math


class AbilityScores(BaseModel):
    """Represents a character's ability scores"""
    
    strength: int = Field(..., ge=1, le=30, description="Strength score")
    dexterity: int = Field(..., ge=1, le=30, description="Dexterity score")
    constitution: int = Field(..., ge=1, le=30, description="Constitution score")
    intelligence: int = Field(..., ge=1, le=30, description="Intelligence score")
    wisdom: int = Field(..., ge=1, le=30, description="Wisdom score")
    charisma: int = Field(..., ge=1, le=30, description="Charisma score")
    
    @validator('*')
    def validate_ability_score(cls, v):
        """Validate ability scores are within valid range"""
        if not 1 <= v <= 30:
            raise ValueError(f"Ability score must be between 1 and 30, got {v}")
        return v
    
    def get_modifier(self, ability: str) -> int:
        """Get the modifier for a specific ability score"""
        score = getattr(self, ability.lower(), None)
        if score is None:
            raise ValueError(f"Invalid ability: {ability}")
        return calculate_modifier(score)
    
    def get_all_modifiers(self) -> Dict[str, int]:
        """Get all ability modifiers as a dictionary"""
        return {
            'strength': self.get_modifier('strength'),
            'dexterity': self.get_modifier('dexterity'),
            'constitution': self.get_modifier('constitution'),
            'intelligence': self.get_modifier('intelligence'),
            'wisdom': self.get_modifier('wisdom'),
            'charisma': self.get_modifier('charisma')
        }


def calculate_modifier(score: int) -> int:
    """
    Calculate ability modifier using SRD formula: floor((score-10)/2)
    
    Args:
        score: Ability score (1-30)
        
    Returns:
        Ability modifier (can be negative)
        
    Examples:
        >>> calculate_modifier(10)
        0
        >>> calculate_modifier(16)
        3
        >>> calculate_modifier(8)
        -1
    """
    if not 1 <= score <= 30:
        raise ValueError(f"Ability score must be between 1 and 30, got {score}")
    
    return math.floor((score - 10) / 2)


def calculate_proficiency_bonus(level: int) -> int:
    """
    Calculate proficiency bonus by level using SRD table
    
    Args:
        level: Character level (1-20)
        
    Returns:
        Proficiency bonus
        
    Examples:
        >>> calculate_proficiency_bonus(1)
        2
        >>> calculate_proficiency_bonus(5)
        3
        >>> calculate_proficiency_bonus(20)
        6
    """
    if not 1 <= level <= 20:
        raise ValueError(f"Level must be between 1 and 20, got {level}")
    
    # SRD proficiency bonus table
    if level <= 4:
        return 2
    elif level <= 8:
        return 3
    elif level <= 12:
        return 4
    elif level <= 16:
        return 5
    else:  # 17-20
        return 6


def calculate_passive_perception(wisdom_modifier: int, proficiency_bonus: int = 0, 
                               is_proficient: bool = False, expertise_bonus: int = 0) -> int:
    """
    Calculate passive perception: 10 + wisdom modifier + proficiency (if proficient) + expertise
    
    Args:
        wisdom_modifier: Wisdom ability modifier
        proficiency_bonus: Character's proficiency bonus
        is_proficient: Whether character is proficient in perception
        expertise_bonus: Additional bonus from expertise feature
        
    Returns:
        Passive perception score
        
    Examples:
        >>> calculate_passive_perception(2, 3, True)
        15
        >>> calculate_passive_perception(0, 2, False)
        10
    """
    base = 10 + wisdom_modifier
    
    if is_proficient:
        base += proficiency_bonus
    
    base += expertise_bonus
    
    return max(1, base)  # Minimum passive perception of 1


def calculate_skill_check(ability_modifier: int, proficiency_bonus: int = 0,
                         is_proficient: bool = False, expertise_bonus: int = 0,
                         other_bonuses: int = 0) -> int:
    """
    Calculate total skill check modifier
    
    Args:
        ability_modifier: Relevant ability modifier
        proficiency_bonus: Character's proficiency bonus
        is_proficient: Whether character is proficient in the skill
        expertise_bonus: Additional bonus from expertise feature
        other_bonuses: Any other bonuses (items, spells, etc.)
        
    Returns:
        Total skill check modifier
    """
    total = ability_modifier
    
    if is_proficient:
        total += proficiency_bonus
    
    total += expertise_bonus
    total += other_bonuses
    
    return total


def calculate_saving_throw(ability_modifier: int, proficiency_bonus: int = 0,
                          is_proficient: bool = False, other_bonuses: int = 0) -> int:
    """
    Calculate saving throw modifier
    
    Args:
        ability_modifier: Relevant ability modifier
        proficiency_bonus: Character's proficiency bonus
        is_proficient: Whether character is proficient in the save
        other_bonuses: Any other bonuses (items, spells, etc.)
        
    Returns:
        Total saving throw modifier
    """
    total = ability_modifier
    
    if is_proficient:
        total += proficiency_bonus
    
    total += other_bonuses
    
    return total
