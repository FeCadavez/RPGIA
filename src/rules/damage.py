"""
Damage Types and Resistance/Vulnerability System

Implements SRD 5.1 damage mechanics including:
- Damage types (slashing, piercing, bludgeoning, fire, cold, etc.)
- Resistances, vulnerabilities, and immunities
- Damage calculation with modifiers
- Critical hit damage doubling
"""

from typing import Dict, List, Optional, Set
from enum import Enum
from pydantic import BaseModel, Field


class DamageType(Enum):
    """Standard D&D damage types from SRD"""
    SLASHING = "slashing"
    PIERCING = "piercing"
    BLUDGEONING = "bludgeoning"
    FIRE = "fire"
    COLD = "cold"
    LIGHTNING = "lightning"
    THUNDER = "thunder"
    ACID = "acid"
    POISON = "poison"
    NECROTIC = "necrotic"
    RADIANT = "radiant"
    PSYCHIC = "psychic"
    FORCE = "force"


class DamageResult(BaseModel):
    """Result of a damage calculation"""
    
    damage_type: DamageType
    base_damage: int = Field(..., ge=0, description="Base damage before modifiers")
    final_damage: int = Field(..., ge=0, description="Final damage after all modifiers")
    is_critical: bool = Field(default=False, description="Whether this was a critical hit")
    resistances_applied: List[DamageType] = Field(default_factory=list)
    vulnerabilities_applied: List[DamageType] = Field(default_factory=list)
    immunities_applied: List[DamageType] = Field(default_factory=list)
    damage_modifiers: Dict[str, int] = Field(default_factory=dict)
    
    class Config:
        use_enum_values = True


class DamageProfile(BaseModel):
    """Represents a creature's damage resistances, vulnerabilities, and immunities"""
    
    resistances: Set[DamageType] = Field(default_factory=set)
    vulnerabilities: Set[DamageType] = Field(default_factory=set)
    immunities: Set[DamageType] = Field(default_factory=set)
    
    class Config:
        use_enum_values = True
    
    def is_resistant_to(self, damage_type: DamageType) -> bool:
        """Check if resistant to a specific damage type"""
        return damage_type in self.resistances
    
    def is_vulnerable_to(self, damage_type: DamageType) -> bool:
        """Check if vulnerable to a specific damage type"""
        return damage_type in self.vulnerabilities
    
    def is_immune_to(self, damage_type: DamageType) -> bool:
        """Check if immune to a specific damage type"""
        return damage_type in self.immunities


def apply_resistance_vulnerability(base_damage: int, damage_type: DamageType, 
                                 target_profile: DamageProfile) -> DamageResult:
    """
    Apply resistance, vulnerability, and immunity to damage
    
    Args:
        base_damage: Base damage amount
        damage_type: Type of damage being dealt
        target_profile: Target's damage profile
        
    Returns:
        DamageResult with final damage and applied effects
    """
    final_damage = base_damage
    resistances_applied = []
    vulnerabilities_applied = []
    immunities_applied = []
    damage_modifiers = {}
    
    # Check for immunity first (overrides everything)
    if target_profile.is_immune_to(damage_type):
        final_damage = 0
        immunities_applied.append(damage_type)
        damage_modifiers["immunity"] = -base_damage
    
    # Check for vulnerability (doubles damage)
    elif target_profile.is_vulnerable_to(damage_type):
        final_damage = base_damage * 2
        vulnerabilities_applied.append(damage_type)
        damage_modifiers["vulnerability"] = base_damage
    
    # Check for resistance (halves damage)
    elif target_profile.is_resistant_to(damage_type):
        final_damage = base_damage // 2
        resistances_applied.append(damage_type)
        damage_modifiers["resistance"] = -(base_damage - final_damage)
    
    return DamageResult(
        damage_type=damage_type,
        base_damage=base_damage,
        final_damage=final_damage,
        resistances_applied=resistances_applied,
        vulnerabilities_applied=vulnerabilities_applied,
        immunities_applied=immunities_applied,
        damage_modifiers=damage_modifiers
    )


def calculate_critical_damage(base_damage: int, damage_type: DamageType,
                            target_profile: DamageProfile) -> DamageResult:
    """
    Calculate damage for a critical hit (double damage dice)
    
    Args:
        base_damage: Base damage amount
        damage_type: Type of damage being dealt
        target_profile: Target's damage profile
        
    Returns:
        DamageResult with critical damage applied
    """
    # For critical hits, double the base damage
    critical_damage = base_damage * 2
    
    # Apply resistance/vulnerability/immunity
    result = apply_resistance_vulnerability(critical_damage, damage_type, target_profile)
    result.is_critical = True
    result.damage_modifiers["critical"] = base_damage  # Additional damage from crit
    
    return result


def combine_damage_results(results: List[DamageResult]) -> DamageResult:
    """
    Combine multiple damage results into a single result
    
    Args:
        results: List of damage results to combine
        
    Returns:
        Combined DamageResult
    """
    if not results:
        raise ValueError("Cannot combine empty list of damage results")
    
    # Use the first result as base
    combined = results[0].copy()
    
    # Sum up all damage
    combined.base_damage = sum(r.base_damage for r in results)
    combined.final_damage = sum(r.final_damage for r in results)
    
    # Combine all applied effects
    for result in results[1:]:
        combined.resistances_applied.extend(result.resistances_applied)
        combined.vulnerabilities_applied.extend(result.vulnerabilities_applied)
        combined.immunities_applied.extend(result.immunities_applied)
        
        # Combine damage modifiers
        for key, value in result.damage_modifiers.items():
            if key in combined.damage_modifiers:
                combined.damage_modifiers[key] += value
            else:
                combined.damage_modifiers[key] = value
    
    return combined


# Common damage profiles
def create_standard_profile() -> DamageProfile:
    """Create a standard damage profile with no special resistances"""
    return DamageProfile()


def create_fire_resistant_profile() -> DamageProfile:
    """Create a profile resistant to fire damage"""
    return DamageProfile(resistances={DamageType.FIRE})


def create_undead_profile() -> DamageProfile:
    """Create a typical undead damage profile"""
    return DamageProfile(
        resistances={DamageType.NECROTIC, DamageType.POISON},
        immunities={DamageType.POISON},
        vulnerabilities={DamageType.RADIANT}
    )


def create_construct_profile() -> DamageProfile:
    """Create a typical construct damage profile"""
    return DamageProfile(
        immunities={DamageType.POISON, DamageType.PSYCHIC}
    )


def create_dragon_profile(dragon_type: str) -> DamageProfile:
    """
    Create a dragon damage profile based on type
    
    Args:
        dragon_type: Type of dragon (red, blue, green, etc.)
        
    Returns:
        DamageProfile for the dragon type
    """
    profiles = {
        "red": DamageProfile(
            immunities={DamageType.FIRE},
            vulnerabilities={DamageType.COLD}
        ),
        "blue": DamageProfile(
            immunities={DamageType.LIGHTNING},
            vulnerabilities={DamageType.THUNDER}
        ),
        "green": DamageProfile(
            immunities={DamageType.POISON},
            vulnerabilities={DamageType.FIRE}
        ),
        "white": DamageProfile(
            immunities={DamageType.COLD},
            vulnerabilities={DamageType.FIRE}
        ),
        "black": DamageProfile(
            immunities={DamageType.ACID},
            vulnerabilities={DamageType.LIGHTNING}
        )
    }
    
    return profiles.get(dragon_type.lower(), create_standard_profile())
