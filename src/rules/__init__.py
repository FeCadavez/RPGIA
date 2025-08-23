"""
RPGIA Rules Engine - Core D&D 5.1 SRD Mechanics

This package implements the core rules mechanics for the RPGIA system,
following SRD 5.1 guidelines and maintaining legal compliance.
"""

from .abilities import AbilityScores, calculate_modifier, calculate_proficiency_bonus
from .armor import ArmorClass, calculate_ac, ArmorType
from .dice import DiceRoller, roll_d20, roll_with_advantage, roll_with_disadvantage
from .damage import DamageType, DamageResult, apply_resistance_vulnerability

__all__ = [
    # Abilities
    'AbilityScores',
    'calculate_modifier', 
    'calculate_proficiency_bonus',
    
    # Armor
    'ArmorClass',
    'calculate_ac',
    'ArmorType',
    
    # Dice
    'DiceRoller',
    'roll_d20',
    'roll_with_advantage',
    'roll_with_disadvantage',
    
    # Damage
    'DamageType',
    'DamageResult',
    'apply_resistance_vulnerability',
]
