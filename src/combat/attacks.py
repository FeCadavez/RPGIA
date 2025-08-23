"""
Attack Resolution System

Implements SRD 5.1 attack mechanics including:
- Attack rolls with modifiers
- Critical hits (natural 20)
- Damage calculation
- Hit/miss determination
"""

import logging
from typing import Optional, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field

from rules.dice import DiceRoller, DiceType, roll_d20
from rules.damage import DamageType, DamageResult, apply_resistance_vulnerability
from rules.armor import ArmorClass

logger = logging.getLogger(__name__)


class AttackType(Enum):
    """Types of attacks"""
    MELEE = "melee"
    RANGED = "ranged"
    SPELL = "spell"


class AttackRoll(BaseModel):
    """Represents an attack roll with all modifiers"""
    
    attacker_name: str
    target_name: str
    attack_type: AttackType
    attack_bonus: int = Field(..., description="Total attack bonus")
    damage_dice: str = Field(..., description="Damage dice (e.g., '1d8')")
    damage_type: DamageType
    damage_modifier: int = Field(default=0, description="Damage modifier")
    advantage_type: Optional[str] = Field(default=None, description="advantage, disadvantage, or None")
    target_ac: int = Field(..., description="Target's armor class")
    seed: Optional[int] = Field(default=None, description="RNG seed for deterministic rolls")
    
    class Config:
        use_enum_values = False


class AttackResult(BaseModel):
    """Result of an attack resolution"""
    
    attacker_name: str
    target_name: str
    attack_type: AttackType
    attack_roll: int
    attack_bonus: int
    total_attack: int
    target_ac: int
    hit: bool
    critical_hit: bool
    critical_miss: bool
    damage_roll: Optional[int] = None
    damage_modifier: int = 0
    total_damage: Optional[int] = None
    damage_type: DamageType
    damage_result: Optional[DamageResult] = None
    advantage_type: Optional[str] = None
    roll_details: Dict[str, Any] = Field(default_factory=dict)
    
    class Config:
        use_enum_values = False


def resolve_attack(attack_roll: AttackRoll, target_damage_profile=None) -> AttackResult:
    """
    Resolve a complete attack from roll to damage
    
    Args:
        attack_roll: AttackRoll object with all attack details
        target_damage_profile: Optional damage profile for resistance/vulnerability
        
    Returns:
        AttackResult with complete attack resolution
    """
    # Use global dice roller if no seed provided, otherwise create new one
    if attack_roll.seed is not None:
        dice_roller = DiceRoller(seed=attack_roll.seed)
    else:
        from rules.dice import get_global_roller
        dice_roller = get_global_roller()
    
    # Roll attack
    if attack_roll.advantage_type:
        if attack_roll.advantage_type == "advantage":
            roll_result = dice_roller.roll_with_advantage(DiceType.D20, attack_roll.attack_bonus)
        else:  # disadvantage
            roll_result = dice_roller.roll_with_disadvantage(DiceType.D20, attack_roll.attack_bonus)
    else:
        roll_result = dice_roller.roll_d20(attack_roll.attack_bonus)
    
    attack_roll_value = roll_result.result
    total_attack = roll_result.total
    
    # Determine hit/miss and critical
    hit = total_attack >= attack_roll.target_ac
    critical_hit = attack_roll_value == 20
    critical_miss = attack_roll_value == 1
    
    # If hit, roll damage
    damage_roll = None
    total_damage = None
    damage_result = None
    
    if hit:
        # Parse damage dice (simple format like "1d8", "2d6")
        dice_parts = attack_roll.damage_dice.lower().split('d')
        if len(dice_parts) != 2:
            raise ValueError(f"Invalid damage dice format: {attack_roll.damage_dice}")
        
        count = int(dice_parts[0])
        dice_size = int(dice_parts[1])
        
        # Map dice size to DiceType
        dice_type_map = {4: DiceType.D4, 6: DiceType.D6, 8: DiceType.D8, 
                        10: DiceType.D10, 12: DiceType.D12, 20: DiceType.D20, 100: DiceType.D100}
        
        if dice_size not in dice_type_map:
            raise ValueError(f"Unsupported dice size: {dice_size}")
        
        dice_type = dice_type_map[dice_size]
        
        # Roll damage (double dice for critical hits)
        if critical_hit:
            count *= 2
            logger.info(f"Critical hit! Rolling {count} damage dice")
        
        # Roll multiple dice and sum
        damage_rolls = dice_roller.roll_multiple(dice_type, count)
        damage_roll = sum(roll.total for roll in damage_rolls)
        total_damage = damage_roll + attack_roll.damage_modifier
        
        # Apply resistance/vulnerability if target profile provided
        if target_damage_profile:
            damage_result = apply_resistance_vulnerability(
                total_damage, attack_roll.damage_type, target_damage_profile
            )
            total_damage = damage_result.final_damage
        else:
            # Create basic damage result
            damage_result = DamageResult(
                damage_type=attack_roll.damage_type,
                base_damage=total_damage,
                final_damage=total_damage,
                is_critical=critical_hit
            )
    
    # Create attack result
    result = AttackResult(
        attacker_name=attack_roll.attacker_name,
        target_name=attack_roll.target_name,
        attack_type=attack_roll.attack_type,
        attack_roll=attack_roll_value,
        attack_bonus=attack_roll.attack_bonus,
        total_attack=total_attack,
        target_ac=attack_roll.target_ac,
        hit=hit,
        critical_hit=critical_hit,
        critical_miss=critical_miss,
        damage_roll=damage_roll,
        damage_modifier=attack_roll.damage_modifier,
        total_damage=total_damage,
        damage_type=attack_roll.damage_type,
        damage_result=damage_result,
        advantage_type=attack_roll.advantage_type,
        roll_details={
            "attack_roll_details": roll_result.roll_details,
            "damage_roll_details": [roll.roll_details for roll in damage_rolls] if hit else None
        }
    )
    
    # Log the attack
    _log_attack_result(result)
    
    return result


def _log_attack_result(result: AttackResult) -> None:
    """Log attack result for transparency"""
    if result.critical_hit:
        log_msg = f"🎯 CRITICAL HIT! {result.attacker_name} → {result.target_name}"
    elif result.critical_miss:
        log_msg = f"💥 CRITICAL MISS! {result.attacker_name} → {result.target_name}"
    elif result.hit:
        log_msg = f"✅ HIT! {result.attacker_name} → {result.target_name}"
    else:
        log_msg = f"❌ MISS! {result.attacker_name} → {result.target_name}"
    
    log_msg += f" (Attack: {result.attack_roll} + {result.attack_bonus} = {result.total_attack} vs AC {result.target_ac})"
    
    if result.hit and result.total_damage is not None:
        log_msg += f" | Damage: {result.damage_roll} + {result.damage_modifier} = {result.total_damage} {result.damage_type.value}"
        
        if result.damage_result:
            if result.damage_result.resistances_applied:
                log_msg += f" (Resistant: {[d.value for d in result.damage_result.resistances_applied]})"
            if result.damage_result.vulnerabilities_applied:
                log_msg += f" (Vulnerable: {[d.value for d in result.damage_result.vulnerabilities_applied]})"
            if result.damage_result.immunities_applied:
                log_msg += f" (Immune: {[d.value for d in result.damage_result.immunities_applied]})"
    
    logger.info(log_msg)


def calculate_attack_bonus(ability_modifier: int, proficiency_bonus: int = 0,
                          is_proficient: bool = False, other_bonuses: int = 0) -> int:
    """
    Calculate total attack bonus
    
    Args:
        ability_modifier: Relevant ability modifier (STR for melee, DEX for ranged/finesse)
        proficiency_bonus: Character's proficiency bonus
        is_proficient: Whether proficient with the weapon
        other_bonuses: Other bonuses (magic weapons, spells, etc.)
        
    Returns:
        Total attack bonus
    """
    total = ability_modifier
    
    if is_proficient:
        total += proficiency_bonus
    
    total += other_bonuses
    
    return total


def determine_attack_ability(weapon_properties: list, is_ranged: bool) -> str:
    """
    Determine which ability modifier to use for attack
    
    Args:
        weapon_properties: List of weapon properties
        is_ranged: Whether this is a ranged attack
        
    Returns:
        Ability name to use ("strength" or "dexterity")
    """
    if is_ranged:
        return "dexterity"
    
    if "finesse" in weapon_properties:
        return "dexterity"  # Default to DEX for finesse, but player can choose
    else:
        return "strength"
