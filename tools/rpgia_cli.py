#!/usr/bin/env python3
"""
RPGIA CLI - Command Line Interface for D&D Rules Engine

Provides commands for:
- Importing Aurora data
- Creating characters
- Equipping items
- Simulating attacks
- Casting spells
- Saving logs
"""

import click
import json
import logging
import sys
from pathlib import Path
from typing import Optional

# Add src to path for imports
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from rules.abilities import AbilityScores, calculate_modifier, calculate_proficiency_bonus
from rules.armor import ArmorClass, calculate_ac, ArmorType, create_chain_shirt_ac
from rules.dice import DiceRoller, set_global_seed
from rules.damage import DamageType, create_standard_profile
from combat.attacks import AttackRoll, AttackType, resolve_attack


# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


@click.group()
@click.option('--verbose', '-v', is_flag=True, help='Enable verbose logging')
@click.option('--seed', type=int, help='Set RNG seed for deterministic results')
def cli(verbose: bool, seed: Optional[int]):
    """RPGIA - D&D 5.1 Rules Engine CLI"""
    if verbose:
        logging.getLogger().setLevel(logging.DEBUG)
    
    if seed is not None:
        set_global_seed(seed)
        logger.info(f"RNG seed set to: {seed}")


@cli.command()
@click.option('--path', required=True, help='Path to Aurora data folder')
@click.option('--enforce-srd', type=click.Choice(['yes', 'no']), default='yes',
              help='Enforce SRD compliance (filter out non-SRD content)')
def import_aurora(path: str, enforce_srd: str):
    """Import Aurora XML data files"""
    click.echo(f"🔍 Importing Aurora data from: {path}")
    click.echo(f"📋 SRD enforcement: {enforce_srd}")
    
    # TODO: Implement Aurora parser
    click.echo("⚠️  Aurora import not yet implemented")
    click.echo("   This will parse *.dnd5e files and map to internal models")
    
    # Placeholder for actual implementation
    aurora_path = Path(path)
    if not aurora_path.exists():
        click.echo(f"❌ Error: Path {path} does not exist")
        return
    
    dnd5e_files = list(aurora_path.rglob("*.dnd5e"))
    click.echo(f"📁 Found {len(dnd5e_files)} .dnd5e files")
    
    for file in dnd5e_files[:5]:  # Show first 5 files
        click.echo(f"   - {file.name}")


@cli.command()
@click.option('--preset', type=click.Choice(['fighter', 'rogue', 'wizard', 'cleric']),
              default='fighter', help='Character class preset')
@click.option('--level', type=int, default=1, help='Character level (1-20)')
@click.option('--name', required=True, help='Character name')
def new_character(preset: str, level: int, name: str):
    """Create a new character with preset stats"""
    click.echo(f"👤 Creating {preset} character: {name} (Level {level})")
    
    # Calculate proficiency bonus
    prof_bonus = calculate_proficiency_bonus(level)
    
    # Create ability scores based on preset
    if preset == 'fighter':
        abilities = AbilityScores(
            strength=16, dexterity=14, constitution=14,
            intelligence=10, wisdom=12, charisma=8
        )
        weapon = "longsword"
        armor = "chain_shirt"
    elif preset == 'rogue':
        abilities = AbilityScores(
            strength=12, dexterity=16, constitution=12,
            intelligence=14, wisdom=10, charisma=14
        )
        weapon = "rapier"
        armor = "leather"
    elif preset == 'wizard':
        abilities = AbilityScores(
            strength=8, dexterity=14, constitution=12,
            intelligence=16, wisdom=12, charisma=10
        )
        weapon = "quarterstaff"
        armor = "none"
    else:  # cleric
        abilities = AbilityScores(
            strength=14, dexterity=10, constitution=14,
            intelligence=12, wisdom=16, charisma=12
        )
        weapon = "mace"
        armor = "scale_mail"
    
    # Calculate AC
    dex_mod = abilities.get_modifier('dexterity')
    if armor == "none":
        ac = calculate_ac(ArmorType.UNARMORED, 10, dex_mod)
    elif armor == "leather":
        ac = calculate_ac(ArmorType.LIGHT, 11, dex_mod)
    elif armor == "chain_shirt":
        ac = calculate_ac(ArmorType.MEDIUM, 13, dex_mod)
    elif armor == "scale_mail":
        ac = calculate_ac(ArmorType.MEDIUM, 14, dex_mod, stealth_disadvantage=True)
    
    # Display character
    click.echo(f"\n📊 Character Sheet:")
    click.echo(f"   Name: {name}")
    click.echo(f"   Class: {preset.title()}")
    click.echo(f"   Level: {level}")
    click.echo(f"   Proficiency Bonus: +{prof_bonus}")
    click.echo(f"   Armor Class: {ac.total_ac}")
    click.echo(f"   Weapon: {weapon}")
    
    click.echo(f"\n💪 Ability Scores:")
    for ability, score in abilities.model_dump().items():
        modifier = abilities.get_modifier(ability)
        click.echo(f"   {ability.title()}: {score} ({modifier:+d})")
    
    click.echo(f"\n✅ Character created successfully!")


@cli.command()
@click.option('--char', required=True, help='Character name')
@click.option('--weapon', help='Weapon to equip')
@click.option('--armor', help='Armor to equip')
@click.option('--shield', is_flag=True, help='Equip shield (+2 AC)')
def equip(char: str, weapon: Optional[str], armor: Optional[str], shield: bool):
    """Equip items on a character"""
    click.echo(f"⚔️  Equipping items for {char}")
    
    if weapon:
        click.echo(f"   Weapon: {weapon}")
    
    if armor:
        click.echo(f"   Armor: {armor}")
    
    if shield:
        click.echo(f"   Shield: +2 AC")
    
    # TODO: Implement actual equipment system
    click.echo("⚠️  Equipment system not yet fully implemented")
    click.echo("   This will modify character stats and AC")


@cli.command()
@click.option('--attacker', required=True, help='Attacker name')
@click.option('--target', required=True, help='Target name')
@click.option('--times', type=int, default=1, help='Number of attacks to simulate')
@click.option('--seed', type=int, help='RNG seed for deterministic results')
def simulate_attack(attacker: str, target: str, times: int, seed: Optional[int]):
    """Simulate attack rolls"""
    click.echo(f"⚔️  Simulating {times} attack(s): {attacker} → {target}")
    
    if seed:
        set_global_seed(seed)
        click.echo(f"🎲 Using seed: {seed}")
    
    # Create sample attack roll (level 1 fighter with longsword)
    attack_roll = AttackRoll(
        attacker_name=attacker,
        target_name=target,
        attack_type=AttackType.MELEE,
        attack_bonus=5,  # +3 STR + 2 proficiency
        damage_dice="1d8",
        damage_type=DamageType.SLASHING,
        damage_modifier=3,  # STR modifier
        target_ac=15,
        seed=seed
    )
    
    # Resolve attacks
    results = []
    for i in range(times):
        # Create a new attack roll for each iteration to avoid reusing the same seed
        current_attack_roll = AttackRoll(
            attacker_name=attacker,
            target_name=target,
            attack_type=AttackType.MELEE,
            attack_bonus=5,  # +3 STR + 2 proficiency
            damage_dice="1d8",
            damage_type=DamageType.SLASHING,
            damage_modifier=3,  # STR modifier
            target_ac=15,
            seed=None  # Don't pass seed to individual attacks, use global roller
        )
        result = resolve_attack(current_attack_roll)
        results.append(result)
        
        # Display result
        if result.critical_hit:
            click.echo(f"🎯 Attack {i+1}: CRITICAL HIT! ({result.attack_roll} + {result.attack_bonus} = {result.total_attack})")
        elif result.critical_miss:
            click.echo(f"💥 Attack {i+1}: CRITICAL MISS! ({result.attack_roll} + {result.attack_bonus} = {result.total_attack})")
        elif result.hit:
            click.echo(f"✅ Attack {i+1}: HIT! ({result.attack_roll} + {result.attack_bonus} = {result.total_attack}) → {result.total_damage} damage")
        else:
            click.echo(f"❌ Attack {i+1}: MISS! ({result.attack_roll} + {result.attack_bonus} = {result.total_attack})")
    
    # Summary
    hits = sum(1 for r in results if r.hit)
    crits = sum(1 for r in results if r.critical_hit)
    total_damage = sum(r.total_damage or 0 for r in results)
    
    click.echo(f"\n📊 Summary:")
    click.echo(f"   Hits: {hits}/{times} ({hits/times*100:.1f}%)")
    click.echo(f"   Critical Hits: {crits}")
    click.echo(f"   Total Damage: {total_damage}")


@cli.command()
@click.option('--caster', required=True, help='Caster name')
@click.option('--spell', required=True, help='Spell name')
@click.option('--target', required=True, help='Target name')
def cast(caster: str, spell: str, target: str):
    """Cast a spell"""
    click.echo(f"🔮 {caster} casts {spell} at {target}")
    
    # TODO: Implement spell system
    click.echo("⚠️  Spell system not yet implemented")
    click.echo("   This will handle spell slots, save DCs, and spell effects")


@cli.command()
@click.option('--format', type=click.Choice(['json', 'text']), default='json',
              help='Output format')
@click.option('--out', help='Output file path')
def save_log(format: str, out: Optional[str]):
    """Save combat log to file"""
    click.echo(f"💾 Saving log in {format} format")
    
    if out:
        click.echo(f"   Output file: {out}")
    else:
        click.echo(f"   Output: stdout")
    
    # TODO: Implement log saving
    click.echo("⚠️  Log saving not yet implemented")
    click.echo("   This will save combat logs with timestamps and details")


@cli.command()
def import_spells():
    """Import spells from Aurora XML files"""
    click.echo("🔮 Importing spells from Aurora XML files...")
    
    try:
        # Import here to avoid dependency issues
        sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
        from aurora.spells_parser import AuroraSpellsParser
        
        aurora_path = Path("Aurora")
        if not aurora_path.exists():
            click.echo(f"❌ Aurora directory not found: {aurora_path}")
            return
        
        parser = AuroraSpellsParser()
        
        # Parse all spells and resolve references
        spells_data = parser.resolve_spell_references(aurora_path)
        
        # Print summary
        summary = spells_data["summary"]
        click.echo(f"📊 Spell Import Summary:")
        click.echo(f"   Total spells found: {summary['total_spells']}")
        click.echo(f"   Total spell references: {summary['total_references']}")
        click.echo(f"   Resolved spells: {summary['resolved_spells']}")
        click.echo(f"   Unresolved references: {summary['unresolved_references']}")
        
        # Save to JSON
        output_path = Path("data/spells.json")
        output_path.parent.mkdir(exist_ok=True)
        parser.save_to_json(spells_data, output_path)
        
        click.echo(f"💾 Spells data saved to: {output_path}")
        
        # Show some examples
        click.echo(f"\n📖 Example spells:")
        for i, (spell_id, data) in enumerate(list(spells_data["spells"].items())[:3]):
            spell = data["spell"]
            click.echo(f"   {i+1}. {spell['name']} (Level {spell['level']} {spell['school']}) - {spell['source']}")
            click.echo(f"      ID: {spell_id}")
            click.echo(f"      Referenced by: {len(data['referenced_by'])} character(s)")
        
    except ImportError as e:
        click.echo(f"❌ Import error: {e}")
    except Exception as e:
        click.echo(f"❌ Error importing spells: {e}")


@cli.command()
def parse_spell_mechanics():
    """Parse spell descriptions to extract combat mechanics"""
    click.echo("🔮 Parsing spell descriptions for combat mechanics...")
    
    try:
        # Import here to avoid dependency issues
        sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
        from aurora.spell_mechanics_parser import SpellMechanicsParser
        
        spells_file = Path("data/spells.json")
        if not spells_file.exists():
            click.echo(f"❌ Spells file not found: {spells_file}")
            click.echo("   Run 'python tools\\rpgia_cli.py import-spells' first")
            return
        
        parser = SpellMechanicsParser()
        
        # Parse all spells and add mechanics
        click.echo("📖 Reading spells data...")
        updated_spells = parser.parse_spells_file(spells_file)
        
        # Count spells with mechanics
        total_spells = len(updated_spells["spells"])
        spells_with_mechanics = 0
        spells_with_damage = 0
        spells_with_saves = 0
        spells_with_attacks = 0
        
        for spell_id, spell_entry in updated_spells["spells"].items():
            spell = spell_entry["spell"]
            mechanics = spell.get("mechanics", {})
            
            if mechanics:
                spells_with_mechanics += 1
                
                if mechanics.get("damage"):
                    spells_with_damage += 1
                
                if mechanics.get("saving_throw") != "none":
                    spells_with_saves += 1
                
                if mechanics.get("attack_type") != "none":
                    spells_with_attacks += 1
        
        # Save updated spells
        output_file = Path("data/spells_with_mechanics.json")
        parser.save_updated_spells(updated_spells, output_file)
        
        # Also update the original spells.json file
        original_spells_file = Path("data/spells.json")
        if original_spells_file.exists():
            import shutil
            shutil.copy2(output_file, original_spells_file)
            click.echo(f"💾 Original spells.json updated with mechanics")
        
        # Print summary
        click.echo(f"📊 Spell Mechanics Summary:")
        click.echo(f"   Total spells processed: {total_spells}")
        click.echo(f"   Spells with mechanics: {spells_with_mechanics}")
        click.echo(f"   Spells with damage: {spells_with_damage}")
        click.echo(f"   Spells with saving throws: {spells_with_saves}")
        click.echo(f"   Spells with attacks: {spells_with_attacks}")
        
        # Show some examples
        click.echo(f"\n📖 Example parsed spells:")
        for i, (spell_id, data) in enumerate(list(updated_spells["spells"].items())[:3]):
            spell = data["spell"]
            mechanics = spell.get("mechanics", {})
            click.echo(f"   {i+1}. {spell['name']} (Level {spell['level']} {spell['school']})")
            click.echo(f"      Attack: {mechanics.get('attack_type', 'none')}")
            click.echo(f"      Save: {mechanics.get('saving_throw', 'none')}")
            if mechanics.get("damage"):
                damage_info = mechanics["damage"][0]
                click.echo(f"      Damage: {damage_info['dice']} {damage_info['type']}")
            if mechanics.get("conditions"):
                click.echo(f"      Conditions: {', '.join(mechanics['conditions'])}")
        
        click.echo(f"\n💾 Updated spells saved to: {output_file}")
        
    except ImportError as e:
        click.echo(f"❌ Import error: {e}")
    except Exception as e:
        click.echo(f"❌ Error parsing spell mechanics: {e}")


@cli.command()
def launch_ui():
    """Launch the combat UI application"""
    click.echo("🎮 Launching RPGIA Combat UI...")
    
    try:
        # Import here to avoid tkinter dependency if not using UI
        sys.path.insert(0, str(Path(__file__).parent.parent / "src"))
        from ui.combat_app import main as ui_main
        ui_main()
    except ImportError as e:
        click.echo(f"❌ UI dependencies not available: {e}")
        click.echo("   Install tkinter or run: python launch_combat_ui.py")
    except Exception as e:
        click.echo(f"❌ Error launching UI: {e}")


@cli.command()
def test_rules():
    """Run basic rules tests"""
    click.echo("🧪 Testing core rules...")
    
    # Test ability modifiers
    click.echo("   Testing ability modifiers...")
    assert calculate_modifier(10) == 0
    assert calculate_modifier(16) == 3
    assert calculate_modifier(8) == -1
    click.echo("   ✅ Ability modifiers: PASS")
    
    # Test proficiency bonus
    click.echo("   Testing proficiency bonus...")
    assert calculate_proficiency_bonus(1) == 2
    assert calculate_proficiency_bonus(5) == 3
    assert calculate_proficiency_bonus(20) == 6
    click.echo("   ✅ Proficiency bonus: PASS")
    
    # Test AC calculation
    click.echo("   Testing AC calculation...")
    ac = create_chain_shirt_ac(dex_modifier=2)
    assert ac.total_ac == 15  # 13 base + 2 DEX (capped)
    click.echo("   ✅ AC calculation: PASS")
    
    # Test dice rolling
    click.echo("   Testing dice rolling...")
    dice_roller = DiceRoller(seed=42)
    roll = dice_roller.roll_d20()
    assert 1 <= roll.total <= 20
    click.echo("   ✅ Dice rolling: PASS")
    
    click.echo("🎉 All tests passed!")


if __name__ == '__main__':
    cli()
