"""
Dice Rolling and Random Number Generation

Implements SRD 5.1 dice mechanics including:
- Standard dice (d4, d6, d8, d10, d12, d20, d100)
- Advantage and disadvantage
- Deterministic seeding for tests
- Transparent logging of rolls
"""

import random
import logging
from typing import Optional, Tuple, List, Dict, Any
from enum import Enum
from pydantic import BaseModel, Field

logger = logging.getLogger(__name__)


class DiceType(Enum):
    """Standard D&D dice types"""
    D4 = 4
    D6 = 6
    D8 = 8
    D10 = 10
    D12 = 12
    D20 = 20
    D100 = 100


class RollResult(BaseModel):
    """Result of a dice roll with metadata"""
    
    dice_type: DiceType
    result: int
    modifier: int = 0
    total: int
    advantage_type: Optional[str] = None  # "advantage", "disadvantage", or None
    roll_details: List[int] = Field(default_factory=list)
    seed: Optional[int] = None
    
    class Config:
        use_enum_values = False


class DiceRoller:
    """Dice rolling system with deterministic seeding and logging"""
    
    def __init__(self, seed: Optional[int] = None):
        """
        Initialize dice roller
        
        Args:
            seed: Optional seed for deterministic rolls (useful for tests)
        """
        self.seed = seed
        if seed is not None:
            random.seed(seed)
            logger.info(f"DiceRoller initialized with seed: {seed}")
        else:
            logger.info("DiceRoller initialized with random seed")
    
    def roll(self, dice_type: DiceType, modifier: int = 0, 
             advantage_type: Optional[str] = None) -> RollResult:
        """
        Roll dice with optional advantage/disadvantage
        
        Args:
            dice_type: Type of dice to roll
            modifier: Modifier to add to the roll
            advantage_type: "advantage", "disadvantage", or None
            
        Returns:
            RollResult with roll details
        """
        if advantage_type not in [None, "advantage", "disadvantage"]:
            raise ValueError(f"Invalid advantage_type: {advantage_type}")
        
        if advantage_type is None:
            result = random.randint(1, dice_type.value)
            roll_details = [result]
        else:
            roll1 = random.randint(1, dice_type.value)
            roll2 = random.randint(1, dice_type.value)
            roll_details = [roll1, roll2]
            
            if advantage_type == "advantage":
                result = max(roll1, roll2)
            else:  # disadvantage
                result = min(roll1, roll2)
        
        total = result + modifier
        
        roll_result = RollResult(
            dice_type=dice_type,
            result=result,
            modifier=modifier,
            total=total,
            advantage_type=advantage_type,
            roll_details=roll_details,
            seed=self.seed
        )
        
        # Log the roll
        self._log_roll(roll_result)
        
        return roll_result
    
    def roll_d4(self, modifier: int = 0) -> RollResult:
        """Roll a d4"""
        return self.roll(DiceType.D4, modifier)
    
    def roll_d6(self, modifier: int = 0) -> RollResult:
        """Roll a d6"""
        return self.roll(DiceType.D6, modifier)
    
    def roll_d8(self, modifier: int = 0) -> RollResult:
        """Roll a d8"""
        return self.roll(DiceType.D8, modifier)
    
    def roll_d10(self, modifier: int = 0) -> RollResult:
        """Roll a d10"""
        return self.roll(DiceType.D10, modifier)
    
    def roll_d12(self, modifier: int = 0) -> RollResult:
        """Roll a d12"""
        return self.roll(DiceType.D12, modifier)
    
    def roll_d20(self, modifier: int = 0) -> RollResult:
        """Roll a d20"""
        return self.roll(DiceType.D20, modifier)
    
    def roll_d100(self, modifier: int = 0) -> RollResult:
        """Roll a d100"""
        return self.roll(DiceType.D100, modifier)
    
    def roll_with_advantage(self, dice_type: DiceType, modifier: int = 0) -> RollResult:
        """Roll with advantage (take the higher of two rolls)"""
        return self.roll(dice_type, modifier, "advantage")
    
    def roll_with_disadvantage(self, dice_type: DiceType, modifier: int = 0) -> RollResult:
        """Roll with disadvantage (take the lower of two rolls)"""
        return self.roll(dice_type, modifier, "disadvantage")
    
    def roll_multiple(self, dice_type: DiceType, count: int, modifier: int = 0) -> List[RollResult]:
        """
        Roll multiple dice of the same type
        
        Args:
            dice_type: Type of dice to roll
            count: Number of dice to roll
            modifier: Modifier to add to each roll
            
        Returns:
            List of RollResult objects
        """
        results = []
        for i in range(count):
            result = self.roll(dice_type, modifier)
            results.append(result)
        
        return results
    
    def roll_dice(self, dice_formula: str) -> RollResult:
        """
        Roll dice using standard notation (e.g., "2d6", "1d8+3")
        
        Args:
            dice_formula: Dice notation like "2d6", "1d8+3", "d20"
            
        Returns:
            RollResult with total of all dice + modifier
        """
        # Parse the dice formula
        dice_formula = dice_formula.lower().strip()
        
        # Handle modifiers (e.g., "2d6+3")
        modifier = 0
        if '+' in dice_formula:
            dice_part, modifier_part = dice_formula.split('+', 1)
            modifier = int(modifier_part.strip())
            dice_formula = dice_part.strip()
        elif '-' in dice_formula:
            dice_part, modifier_part = dice_formula.split('-', 1)
            modifier = -int(modifier_part.strip())
            dice_formula = dice_part.strip()
        
        # Parse dice notation (e.g., "2d6", "d20")
        if 'd' in dice_formula:
            if dice_formula.startswith('d'):
                # Single die (e.g., "d20")
                count = 1
                dice_size = int(dice_formula[1:])
            else:
                # Multiple dice (e.g., "2d6")
                count_part, dice_size_part = dice_formula.split('d')
                count = int(count_part)
                dice_size = int(dice_size_part)
        else:
            # Just a number (e.g., "5")
            count = 1
            dice_size = int(dice_formula)
        
        # Map dice size to DiceType
        dice_type_map = {
            4: DiceType.D4,
            6: DiceType.D6,
            8: DiceType.D8,
            10: DiceType.D10,
            12: DiceType.D12,
            20: DiceType.D20,
            100: DiceType.D100
        }
        
        if dice_size not in dice_type_map:
            raise ValueError(f"Unsupported dice size: {dice_size}")
        
        dice_type = dice_type_map[dice_size]
        
        # Roll the dice
        if count == 1:
            return self.roll(dice_type, modifier)
        else:
            # Roll multiple dice and sum them
            results = self.roll_multiple(dice_type, count)
            total_result = sum(r.result for r in results) + modifier
            
            # Create a combined result
            return RollResult(
                dice_type=dice_type,
                result=sum(r.result for r in results),
                modifier=modifier,
                total=total_result,
                advantage_type=None,
                roll_details=[r.result for r in results],
                seed=self.seed
            )
    
    def _log_roll(self, roll_result: RollResult) -> None:
        """Log roll details for transparency"""
        if roll_result.advantage_type:
            details = f"({', '.join(map(str, roll_result.roll_details))})"
            log_msg = f"Rolled {roll_result.dice_type.name} with {roll_result.advantage_type}: {details} = {roll_result.result}"
        else:
            log_msg = f"Rolled {roll_result.dice_type.name}: {roll_result.result}"
        
        if roll_result.modifier != 0:
            log_msg += f" + {roll_result.modifier} = {roll_result.total}"
        
        logger.debug(log_msg)


# Global dice roller instance
_global_roller = DiceRoller()


def roll_d20(modifier: int = 0, seed: Optional[int] = None) -> int:
    """
    Roll a d20 with optional modifier
    
    Args:
        modifier: Modifier to add to the roll
        seed: Optional seed for deterministic rolls
        
    Returns:
        Total result of the roll
    """
    if seed is not None:
        roller = DiceRoller(seed)
        return roller.roll_d20(modifier).total
    else:
        return _global_roller.roll_d20(modifier).total


def roll_with_advantage(dice_type: DiceType, modifier: int = 0, seed: Optional[int] = None) -> int:
    """
    Roll with advantage (take the higher of two rolls)
    
    Args:
        dice_type: Type of dice to roll
        modifier: Modifier to add to the roll
        seed: Optional seed for deterministic rolls
        
    Returns:
        Total result of the roll
    """
    if seed is not None:
        roller = DiceRoller(seed)
        return roller.roll_with_advantage(dice_type, modifier).total
    else:
        return _global_roller.roll_with_advantage(dice_type, modifier).total


def roll_with_disadvantage(dice_type: DiceType, modifier: int = 0, seed: Optional[int] = None) -> int:
    """
    Roll with disadvantage (take the lower of two rolls)
    
    Args:
        dice_type: Type of dice to roll
        modifier: Modifier to add to the roll
        seed: Optional seed for deterministic rolls
        
    Returns:
        Total result of the roll
    """
    if seed is not None:
        roller = DiceRoller(seed)
        return roller.roll_with_disadvantage(dice_type, modifier).total
    else:
        return _global_roller.roll_with_disadvantage(dice_type, modifier).total


def set_global_seed(seed: int) -> None:
    """
    Set the global dice roller seed for deterministic rolls
    
    Args:
        seed: Seed value for random number generation
    """
    global _global_roller
    _global_roller = DiceRoller(seed)
    logger.info(f"Global dice roller seed set to: {seed}")


def get_global_roller() -> DiceRoller:
    """Get the global dice roller instance"""
    return _global_roller
