# RPGIA D&D Rules Engine - Project Structure

## 📁 Folder Structure

```
RPGIA/
├── src/
│   ├── rules/                 # Core mechanics & calculations
│   │   ├── __init__.py
│   │   ├── abilities.py       # Ability scores, modifiers, proficiency
│   │   ├── armor.py          # AC calculations, armor types
│   │   ├── combat.py         # Initiative, turn order, action economy
│   │   ├── damage.py         # Damage types, resistances, vulnerabilities
│   │   ├── dice.py           # Dice rolling, RNG, advantage/disadvantage
│   │   └── conditions.py     # Status effects, durations
│   ├── aurora/               # XML parsing + normalization
│   │   ├── __init__.py
│   │   ├── parser.py         # Reads *.xml / *.dnd5e files
│   │   ├── integrator.py     # Maps Aurora → internal models
│   │   ├── models.py         # Pydantic models for Aurora data
│   │   └── srd_filter.py     # SRD compliance filtering
│   ├── combat/               # Initiative, turns, actions, attacks
│   │   ├── __init__.py
│   │   ├── initiative.py     # Initiative calculation & order
│   │   ├── actions.py        # Action, bonus action, reaction, movement
│   │   ├── attacks.py        # Attack rolls, damage, critical hits
│   │   ├── cover.py          # Cover mechanics (+2/+5 AC)
│   │   └── opportunity.py    # Opportunity attacks
│   ├── characters/           # PC/NPC classes, leveling, proficiency
│   │   ├── __init__.py
│   │   ├── character.py      # Character model & stats
│   │   ├── classes.py        # Class features, spellcasting
│   │   ├── races.py          # Race/species traits
│   │   ├── backgrounds.py    # Background features
│   │   └── leveling.py       # XP, level progression
│   ├── items/                # Weapons, armor, gear, properties
│   │   ├── __init__.py
│   │   ├── weapons.py        # Weapon types, properties
│   │   ├── armor.py          # Armor types, AC calculation
│   │   ├── gear.py           # Equipment, containers
│   │   └── properties.py     # Item properties (finesse, versatile, etc.)
│   ├── spells/               # Spell slots, attacks, save DCs
│   │   ├── __init__.py
│   │   ├── spells.py         # Spell definitions & casting
│   │   ├── slots.py          # Spell slot management
│   │   ├── concentration.py  # Concentration checks & tracking
│   │   └── effects.py        # Spell effects & durations
│   ├── db/                   # PostgreSQL + JSON fallback
│   │   ├── __init__.py
│   │   ├── interface.py      # DataStore abstract base
│   │   ├── postgres.py       # PostgreSQL implementation
│   │   ├── json_store.py     # JSON fallback implementation
│   │   └── migrations/       # Database migration scripts
│   ├── api/                  # FastAPI endpoints (optional)
│   │   ├── __init__.py
│   │   ├── main.py           # FastAPI app
│   │   ├── characters.py     # Character endpoints
│   │   ├── combat.py         # Combat endpoints
│   │   └── spells.py         # Spell endpoints
│   └── util/                 # Utilities
│       ├── __init__.py
│       ├── dice_roller.py    # Dice rolling utilities
│       ├── rng.py           # Random number generation
│       ├── validators.py     # Data validation
│       └── logging.py        # Combat logs, debug logs
├── tests/                    # High coverage tests
│   ├── __init__.py
│   ├── test_rules/           # Rules engine tests
│   ├── test_combat/          # Combat system tests
│   ├── test_aurora/          # Aurora parser tests
│   ├── test_integration/     # End-to-end tests
│   └── fixtures/             # Test data & golden logs
├── tools/                    # CLI tools
│   ├── rpgia_cli.py         # Main CLI application
│   └── aurora_import.py     # Aurora data import tool
├── data/                     # Data files
│   ├── rules/               # SRD-safe rule data
│   │   ├── armor.yaml       # Armor table
│   │   ├── weapons.yaml     # Weapon properties
│   │   ├── damage_types.yaml # Damage types
│   │   └── conditions.yaml  # Condition effects
│   └── srd/                 # SRD reference data
├── scripts/                  # Windows setup scripts
│   └── win/
│       ├── init_env.bat     # Environment initialization
│       └── run_tests.bat    # Test runner
├── docs/                     # Documentation
│   ├── api.md               # API documentation
│   ├── aurora_import.md     # Aurora import guide
│   └── rules_extensions.md  # How to extend rules
├── requirements.txt          # Python dependencies
├── pyproject.toml           # Project configuration
├── README.md                # Main documentation
├── LEGAL.md                 # SRD compliance & legal notice
└── setup_story_tables.py    # Database setup script
```

## 🎯 Implementation Phases

### Phase 1: Core Rules Engine
- [x] Basic project structure
- [ ] Ability scores & modifiers
- [ ] Proficiency bonus calculation
- [ ] Armor Class (AC) system
- [ ] Dice rolling with advantage/disadvantage
- [ ] Basic combat mechanics

### Phase 2: Combat System
- [ ] Initiative & turn order
- [ ] Attack rolls & damage
- [ ] Conditions & effects
- [ ] Cover mechanics
- [ ] Opportunity attacks

### Phase 3: Character System
- [ ] Character creation & leveling
- [ ] Class features
- [ ] Race/species traits
- [ ] Background features
- [ ] Equipment & inventory

### Phase 4: Spell System
- [ ] Spell slots & casting
- [ ] Spell attacks & save DCs
- [ ] Concentration mechanics
- [ ] SRD spell database

### Phase 5: Aurora Integration
- [ ] XML parser for Aurora files
- [ ] Data mapping & normalization
- [ ] SRD compliance filtering
- [ ] Import pipeline

### Phase 6: Data Persistence
- [ ] PostgreSQL implementation
- [ ] JSON fallback store
- [ ] Migration scripts
- [ ] Data validation

### Phase 7: API & CLI
- [ ] FastAPI endpoints
- [ ] CLI commands
- [ ] Test coverage
- [ ] Documentation

## 🔧 Technical Stack

- **Python**: 3.11+ (3.12/3.13 compatible)
- **Framework**: Pydantic v2 for data models
- **Database**: PostgreSQL (primary), JSON (fallback)
- **API**: FastAPI (optional)
- **Testing**: pytest with high coverage
- **Logging**: Rich for human-readable logs
- **CLI**: Click for command-line interface
- **Data**: YAML/JSON for rule configurations

## 📋 SRD Compliance

- ✅ Only implements SRD 5.1 mechanics (CC-BY)
- ✅ No WotC protected IP included
- ✅ Generic names and user-supplied content
- ✅ Content policy switch for non-SRD filtering
- ✅ Legal disclaimer and compliance notes

## 🚀 Quick Start

1. **Setup Environment**:
   ```bash
   scripts/win/init_env.bat
   ```

2. **Run Tests**:
   ```bash
   scripts/win/run_tests.bat
   ```

3. **Import Aurora Data**:
   ```bash
   python tools/rpgia_cli.py import-aurora --path "Aurora/" --enforce-srd yes
   ```

4. **Create Character**:
   ```bash
   python tools/rpgia_cli.py new-character --preset fighter --level 1 --name "Arin"
   ```

5. **Simulate Combat**:
   ```bash
   python tools/rpgia_cli.py simulate-attack --attacker Arin --target "Dummy AC15" --times 3
   ```
