"""
Armor Class (AC) Calculations

Implements SRD 5.1 armor mechanics including:
- Base AC by armor type (light/medium/heavy)
- Shield bonuses
- DEX cap for medium armor
- Stealth disadvantage flags
- Unarmored defense hooks
- Natural armor hooks
- Temporary AC effects with stacking rules
"""

from typing import Optional, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field, validator


class ArmorType(Enum):
    """Armor categories from SRD"""
    LIGHT = "light"
    MEDIUM = "medium"
    HEAVY = "heavy"
    SHIELD = "shield"
    UNARMORED = "unarmored"


class ArmorClass(BaseModel):
    """Represents armor class calculation with all components"""
    
    base_ac: int = Field(..., ge=0, description="Base armor class")
    armor_type: ArmorType = Field(..., description="Type of armor")
    dex_modifier: int = Field(default=0, description="Dexterity modifier")
    dex_cap: Optional[int] = Field(default=None, description="Maximum DEX bonus allowed")
    shield_bonus: int = Field(default=0, description="Shield bonus")
    other_bonuses: int = Field(default=0, description="Other bonuses (spells, items, etc.)")
    stealth_disadvantage: bool = Field(default=False, description="Stealth disadvantage")
    
    @property
    def total_ac(self) -> int:
        """Calculate total AC following SRD rules"""
        # Start with base AC
        total = self.base_ac
        
        # Add DEX modifier (capped if applicable)
        if self.dex_cap is not None:
            dex_bonus = min(self.dex_modifier, self.dex_cap)
        else:
            dex_bonus = self.dex_modifier
        
        total += dex_bonus
        
        # Add shield bonus
        total += self.shield_bonus
        
        # Add other bonuses
        total += self.other_bonuses
        
        return max(1, total)  # Minimum AC of 1
    
    @property
    def effective_dex_bonus(self) -> int:
        """Get the effective DEX bonus after applying cap"""
        if self.dex_cap is not None:
            return min(self.dex_modifier, self.dex_cap)
        return self.dex_modifier


def calculate_ac(armor_type: ArmorType, base_ac: int, dex_modifier: int = 0,
                shield_bonus: int = 0, other_bonuses: int = 0,
                stealth_disadvantage: bool = False) -> ArmorClass:
    """
    Calculate armor class for a given armor type
    
    Args:
        armor_type: Type of armor being worn
        base_ac: Base armor class value
        dex_modifier: Character's dexterity modifier
        shield_bonus: Bonus from shield (if any)
        other_bonuses: Other bonuses (spells, items, etc.)
        stealth_disadvantage: Whether armor imposes stealth disadvantage
        
    Returns:
        ArmorClass object with calculated values
    """
    # Determine DEX cap based on armor type
    dex_cap = None
    if armor_type == ArmorType.MEDIUM:
        dex_cap = 2
    elif armor_type == ArmorType.HEAVY:
        dex_cap = 0
    
    return ArmorClass(
        base_ac=base_ac,
        armor_type=armor_type,
        dex_modifier=dex_modifier,
        dex_cap=dex_cap,
        shield_bonus=shield_bonus,
        other_bonuses=other_bonuses,
        stealth_disadvantage=stealth_disadvantage
    )


def calculate_unarmored_ac(dex_modifier: int, other_bonuses: int = 0) -> ArmorClass:
    """
    Calculate AC for unarmored defense (base 10 + DEX)
    
    Args:
        dex_modifier: Character's dexterity modifier
        other_bonuses: Other bonuses (spells, items, etc.)
        
    Returns:
        ArmorClass object for unarmored defense
    """
    return ArmorClass(
        base_ac=10,
        armor_type=ArmorType.UNARMORED,
        dex_modifier=dex_modifier,
        other_bonuses=other_bonuses
    )


def calculate_natural_armor_ac(base_ac: int, dex_modifier: int = 0,
                              other_bonuses: int = 0) -> ArmorClass:
    """
    Calculate AC for natural armor (creatures, some races)
    
    Args:
        base_ac: Base natural armor class
        dex_modifier: Character's dexterity modifier
        other_bonuses: Other bonuses (spells, items, etc.)
        
    Returns:
        ArmorClass object for natural armor
    """
    return ArmorClass(
        base_ac=base_ac,
        armor_type=ArmorType.UNARMORED,  # Natural armor doesn't restrict DEX
        dex_modifier=dex_modifier,
        other_bonuses=other_bonuses
    )


def apply_temporary_ac_bonus(armor_class: ArmorClass, bonus: int, 
                           source: str = "temporary") -> ArmorClass:
    """
    Apply a temporary AC bonus (spells, items, etc.)
    
    Args:
        armor_class: Current armor class
        bonus: Bonus to add
        source: Source of the bonus (for tracking)
        
    Returns:
        Updated ArmorClass object
    """
    # Create a copy and add the bonus
    updated_ac = armor_class.copy()
    updated_ac.other_bonuses += bonus
    return updated_ac


def get_armor_properties(armor_type: ArmorType) -> Dict[str, Any]:
    """
    Get properties for a specific armor type
    
    Args:
        armor_type: Type of armor
        
    Returns:
        Dictionary of armor properties
    """
    properties = {
        ArmorType.LIGHT: {
            "dex_cap": None,
            "stealth_disadvantage": False,
            "description": "Light armor allows full DEX bonus"
        },
        ArmorType.MEDIUM: {
            "dex_cap": 2,
            "stealth_disadvantage": False,
            "description": "Medium armor limits DEX bonus to +2"
        },
        ArmorType.HEAVY: {
            "dex_cap": 0,
            "stealth_disadvantage": True,
            "description": "Heavy armor provides no DEX bonus and imposes stealth disadvantage"
        },
        ArmorType.SHIELD: {
            "dex_cap": None,
            "stealth_disadvantage": False,
            "description": "Shield provides +2 AC bonus"
        },
        ArmorType.UNARMORED: {
            "dex_cap": None,
            "stealth_disadvantage": False,
            "description": "Unarmored defense allows full DEX bonus"
        }
    }
    
    return properties.get(armor_type, {})


# Common armor configurations
def create_chain_shirt_ac(dex_modifier: int = 0, shield_bonus: int = 0) -> ArmorClass:
    """Create AC for chain shirt (medium armor, base AC 13)"""
    return calculate_ac(
        armor_type=ArmorType.MEDIUM,
        base_ac=13,
        dex_modifier=dex_modifier,
        shield_bonus=shield_bonus,
        stealth_disadvantage=False
    )


def create_leather_ac(dex_modifier: int = 0, shield_bonus: int = 0) -> ArmorClass:
    """Create AC for leather armor (light armor, base AC 11)"""
    return calculate_ac(
        armor_type=ArmorType.LIGHT,
        base_ac=11,
        dex_modifier=dex_modifier,
        shield_bonus=shield_bonus,
        stealth_disadvantage=False
    )


def create_plate_mail_ac(dex_modifier: int = 0, shield_bonus: int = 0) -> ArmorClass:
    """Create AC for plate mail (heavy armor, base AC 18)"""
    return calculate_ac(
        armor_type=ArmorType.HEAVY,
        base_ac=18,
        dex_modifier=dex_modifier,
        shield_bonus=shield_bonus,
        stealth_disadvantage=True
    )
