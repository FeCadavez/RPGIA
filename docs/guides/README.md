# RPGIA - D&D 5.1 Rules Engine

A comprehensive, modular D&D-style rules engine compatible with SRD 5.1, designed for solo-RPG projects with Aurora Builder integration.

## 🎯 Features

- **SRD 5.1 Compliant**: Implements only mechanics allowed by the Creative Commons license
- **Modular Design**: Clean separation of rules, combat, characters, and data
- **Aurora Integration**: Parse and import Aurora Builder XML data
- **Combat System**: Full initiative, attack resolution, damage calculation
- **Character Management**: Ability scores, proficiency, leveling, equipment
- **Data-Driven**: Rules configurable via YAML/JSON files
- **Windows-Friendly**: No native compilation required
- **Extensible**: Easy to add new rules and systems

## ⚖️ Legal Compliance

This project implements only mechanics from the **D&D 5.1 System Reference Document (SRD)** under the Creative Commons Attribution 4.0 International License. 

**What's Included:**
- ✅ Core mechanics (ability scores, proficiency, AC, attacks, damage)
- ✅ SRD weapon and armor types
- ✅ Basic conditions and effects
- ✅ Generic spell mechanics (no specific spells)

**What's NOT Included:**
- ❌ WotC protected IP (Beholder, Mind Flayer, Forgotten Realms, etc.)
- ❌ Non-SRD class features or spells
- ❌ Proprietary content or trademarks

See [LEGAL.md](LEGAL.md) for detailed compliance information.

## 🚀 Quick Start

### Prerequisites

- Python 3.11+ (3.12/3.13 compatible)
- Windows 10/11 (primary target)
- PostgreSQL (optional, JSON fallback available)

### Installation

1. **Clone the repository**:
   ```bash
   git clone <repository-url>
   cd RPGIA
   ```

2. **Install dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Run tests**:
   ```bash
   python -m pytest tests/unit/
   ```

### Basic Usage

#### 🔮 Spell System (New!)
Import and parse all spells from Aurora Builder XML files:
```bash
python tools/rpgia_cli.py import-spells
```

This command:
- Discovers all spell XML files in `Aurora/Characters/custom/` recursively
- Extracts spell definitions (id, name, level, school, casting time, range, components, duration, description, source)
- Links spell references from `.dnd5e` character files to full spell definitions
- Saves unified spell data to `data/spells.json`
- Provides summary statistics and examples

The spell parser supports:
- Multiple Aurora sources (PHB, XGTE, TCE, etc.)
- SRD compliance filtering
- Robust error handling for malformed XML
- Character spell reference resolution

#### 🎮 Combat UI
Launch the graphical combat interface to select Aurora characters and run interactive combat:
```bash
python tools/launch_combat_ui.py
```
Or via CLI:
```bash
python tools/rpgia_cli.py launch-ui
```

The UI allows you to:
- Browse and select characters from `Aurora/Characters/*.dnd5e` files
- View character stats (abilities, race, class, level, spells)
- Run turn-based combat with attack rolls, damage calculation
- **Cast spells** with full spell selection dialog, DCs, and damage calculation
- Use dice roller and combat actions
- View detailed combat logs

#### Create a Character (CLI)
```bash
python tools/rpgia_cli.py new-character --name "Arin" --preset fighter --level 1
```

#### Simulate Combat (CLI)
```bash
python tools/rpgia_cli.py simulate-attack --attacker "Arin" --target "Goblin" --times 3 --seed 42
```

#### Import Aurora Data
```bash
python tools/rpgia_cli.py import-aurora --path "Aurora/" --enforce-srd yes
```

## 📁 Project Structure

```
RPGIA/
├── src/
│   ├── rules/          # Core mechanics (abilities, dice, armor, damage)
│   ├── combat/         # Initiative, attacks, actions
│   ├── characters/     # Character creation, leveling
│   ├── items/          # Weapons, armor, equipment
│   ├── spells/         # Spell system (SRD-safe)
│   ├── aurora/         # Aurora XML parser and integrator
│   │   ├── parser.py   # Character file parsing (.dnd5e files)
│   │   └── spells_parser.py  # Spell XML parsing and reference resolution
│   ├── db/             # PostgreSQL + JSON data stores
│   ├── ui/             # Tkinter-based combat UI
│   └── util/           # Utilities and helpers
├── data/
│   └── rules/          # YAML configuration files
├── tests/              # Comprehensive test suite
├── tools/              # CLI and utilities
└── docs/               # Documentation
```

## 🔮 Spell System

### Aurora Spell Integration
The spell system integrates with Aurora Builder XML files to provide comprehensive spell data:

```python
from src.aurora.spells_parser import AuroraSpellsParser

# Parse all spells from Aurora directory
parser = AuroraSpellsParser()
spells_data = parser.resolve_spell_references(Path("Aurora/"))

# Access spell definitions
fireball = spells_data["spells"]["ID_PHB_SPELL_FIREBALL"]["spell"]
print(f"Fireball: Level {fireball['level']} {fireball['school']} spell")
print(f"Range: {fireball['range']}, Duration: {fireball['duration']}")
print(f"Components: {fireball['components']}")
```

### Spell Data Structure
Each spell includes:
- **Basic Info**: id, name, level, school, source
- **Casting**: time, range, components (verbal/somatic/material)
- **Effects**: duration, concentration, ritual
- **Description**: Full spell text with formatting
- **Classes**: Supported spellcasting classes
- **References**: Character files that use this spell

### Combat UI Spell Casting (Enhanced!)
The combat interface now includes comprehensive spell casting functionality with full mechanics support:
- **Spell Selection Dialog**: Browse and select from character's known spells with mechanics preview
- **Enhanced Spell Details**: View complete spell information including parsed combat mechanics
- **Spell Attack Resolution**: Automatic attack rolls with hit/miss/critical hit detection
- **Saving Throw Resolution**: Target saving throws with success/failure and half damage on success
- **Automatic Hit Spells**: Support for spells like Magic Missile that automatically hit
- **Damage Calculation**: Proper dice rolling with critical hit multipliers and damage types
- **Condition Application**: Automatic application of conditions (paralyzed, charmed, etc.)
- **Special Effects**: Support for half damage on successful saves, concentration, etc.
- **Real-time Combat Log**: Detailed logging of all spell effects and results

### Spell Mechanics Parsing (New!)
The system now includes semantic parsing of spell descriptions to extract structured combat mechanics:

```bash
python tools/rpgia_cli.py parse-spell-mechanics
```

This command analyzes all spell descriptions and extracts:
- **Attack Types**: melee_spell_attack, ranged_spell_attack, none
- **Saving Throws**: constitution, dexterity, wisdom, intelligence, charisma, strength
- **Damage Information**: dice formula, damage type, target count
- **Conditions Applied**: blinded, charmed, paralyzed, restrained, etc.
- **Special Effects**: half damage on success, automatically hits, concentration

#### Parsed Mechanics Example
```json
{
  "name": "Fireball",
  "level": 3,
  "school": "Evocation",
  "mechanics": {
    "attack_type": "none",
    "saving_throw": "dexterity",
    "damage": [
      {
        "dice": "8d6",
        "type": "fire",
        "targets": "1 target"
      }
    ],
    "conditions": [],
    "special": "half damage on success"
  }
}
```

#### Parser Features
- **Case-Insensitive Matching**: Handles various text formats and capitalization
- **Multiple Damage Patterns**: Detects different damage description formats
- **Condition Recognition**: Identifies all SRD conditions from spell text
- **Special Effect Detection**: Finds half-damage, auto-hit, and concentration effects
- **Target Analysis**: Determines number of targets from context
- **Robust Error Handling**: Gracefully handles malformed or incomplete descriptions

The parsed mechanics are automatically integrated into the spell database and available for:
- Combat UI spell casting with accurate DCs and damage
- Automated spell resolution in combat
- Spell effect simulation and validation

### SRD Compliance
The system can filter spells by source to maintain SRD compliance:
- Player's Handbook spells (SRD-compliant)
- Xanathar's Guide, Tasha's Cauldron (non-SRD)
- Custom/homebrew spells

## 🎲 Core Mechanics

### Ability Scores & Modifiers
```python
from src.rules.abilities import AbilityScores, calculate_modifier

# Create ability scores
abilities = AbilityScores(strength=16, dexterity=14, constitution=14,
                         intelligence=10, wisdom=12, charisma=8)

# Calculate modifier
str_mod = calculate_modifier(16)  # Returns 3
```

### Armor Class Calculation
```python
from src.rules.armor import create_chain_shirt_ac

# Chain shirt with +2 DEX
ac = create_chain_shirt_ac(dex_modifier=2)
print(ac.total_ac)  # 15 (13 base + 2 DEX, capped at +2 for medium armor)
```

### Attack Resolution
```python
from src.combat.attacks import AttackRoll, resolve_attack
from src.rules.damage import DamageType

# Create attack
attack = AttackRoll(
    attacker_name="Fighter",
    target_name="Goblin",
    attack_type=AttackType.MELEE,
    attack_bonus=5,  # +3 STR + 2 proficiency
    damage_dice="1d8",
    damage_type=DamageType.SLASHING,
    damage_modifier=3,
    target_ac=15
)

# Resolve attack
result = resolve_attack(attack)
print(f"Hit: {result.hit}, Damage: {result.total_damage}")
```

## 🔧 Configuration

### Rules Data
Rules are stored in YAML files under `data/rules/`:

```yaml
# data/rules/weapons.yaml
weapon_items:
  longsword:
    name: "Longsword"
    weapon_type: "martial"
    category: "melee"
    damage_dice: "1d8"
    damage_type: "slashing"
    properties: ["versatile"]
    versatile_damage: "1d10"
```

### Extending Rules
Add new content by editing the YAML files - no code changes required:

1. Add new weapons to `data/rules/weapons.yaml`
2. Add new armor to `data/rules/armor.yaml`
3. Add new damage types to `data/rules/damage_types.yaml`

## 🧪 Testing

### Run All Tests
```bash
pytest tests/ -v
```

### Run Specific Test Categories
```bash
pytest tests/test_rules/ -v      # Core rules tests
pytest tests/test_combat/ -v     # Combat system tests
pytest tests/test_aurora/ -v     # Aurora parser tests
```

### Golden Tests
```bash
pytest tests/test_integration/ -v --seed 42
```

## 📊 CLI Commands

### Character Management
```bash
# Create character
python tools/rpgia_cli.py new-character --name "Arin" --preset fighter --level 1

# Equip items
python tools/rpgia_cli.py equip --char "Arin" --weapon longsword --armor chain_shirt --shield
```

### Combat Simulation
```bash
# Single attack
python tools/rpgia_cli.py simulate-attack --attacker "Arin" --target "Goblin"

# Multiple attacks with seed
python tools/rpgia_cli.py simulate-attack --attacker "Arin" --target "Goblin" --times 10 --seed 42

# Spell casting
python tools/rpgia_cli.py cast --caster "Wizard" --spell "fire_bolt" --target "Goblin"
```

### Data Import
```bash
# Import Aurora data with SRD enforcement
python tools/rpgia_cli.py import-aurora --path "Aurora/" --enforce-srd yes

# Import without SRD filtering (includes all content)
python tools/rpgia_cli.py import-aurora --path "Aurora/" --enforce-srd no

# Import spells from Aurora XML files
python tools/rpgia_cli.py import-spells

# Parse spell descriptions for combat mechanics
python tools/rpgia_cli.py parse-spell-mechanics
```

### Logging
```bash
# Save combat log
python tools/rpgia_cli.py save-log --format json --out "combat_log.json"
```

## 🔌 API (Optional)

Start the FastAPI server:
```bash
uvicorn src.api.main:app --reload
```

Access the API documentation at `http://localhost:8000/docs`

## 🛠️ Development

### Code Quality
```bash
# Format code
black src/ tests/

# Lint code
flake8 src/ tests/

# Type checking
mypy src/
```

### Adding New Features

1. **Rules**: Add to appropriate module in `src/rules/`
2. **Combat**: Extend `src/combat/` modules
3. **Data**: Update YAML files in `data/rules/`
4. **Tests**: Add tests in `tests/` with good coverage
5. **CLI**: Add commands to `tools/rpgia_cli.py`

### Database Setup

1. **PostgreSQL** (recommended):
   ```bash
   # Create database
   createdb rpgia
   
   # Run migrations
   python scripts/setup_database.py
   ```

2. **JSON Fallback** (for development):
   ```bash
   # Uses local JSON files automatically
   python tools/rpgia_cli.py new-character --name "Test"
   ```

## 📚 Documentation

- [API Documentation](docs/api.md)
- [Aurora Import Guide](docs/aurora_import.md)
- [Rules Extensions](docs/rules_extensions.md)
- [Legal Compliance](LEGAL.md)

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make changes with tests
4. Ensure SRD compliance
5. Submit a pull request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

This software is not affiliated with or endorsed by Wizards of the Coast. D&D is a trademark of Wizards of the Coast LLC. This project implements only SRD 5.1 mechanics under the Creative Commons Attribution 4.0 International License.

## 🆘 Support

- **Issues**: Use GitHub Issues for bugs and feature requests
- **Discussions**: Use GitHub Discussions for questions and ideas
- **Legal**: Contact maintainers for compliance questions

---

**Happy adventuring! 🐉⚔️**
