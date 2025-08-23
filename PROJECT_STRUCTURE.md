# RPGIA Project Structure

## 📁 Root Directory

```
RPGIA/
├── src/                    # Main source code
├── tests/                  # All test files
├── docs/                   # Documentation
├── tools/                  # CLI tools and utilities
├── scripts/                # Utility scripts
├── data/                   # Game data (spells, etc.)
├── database/               # Database files
├── Aurora/                 # Aurora Builder character files
├── models/                 # Trained models
├── adventures/             # Adventure content
├── ollama_results/         # Training results
├── logs/                   # Application logs
├── requirements.txt        # Main dependencies
├── requirements_minimal.txt # Minimal dependencies
├── config.env              # Environment configuration
├── config.env.example      # Example configuration
├── pytest.ini             # Pytest configuration
├── .gitignore             # Git ignore rules
└── README.md              # Main documentation
```

## 📁 Source Code (`src/`)

```
src/
├── rules/                  # Core D&D 5e rules engine
│   ├── __init__.py
│   ├── dice.py            # Dice rolling system
│   ├── damage.py          # Damage types and calculations
│   ├── abilities.py       # Ability scores and modifiers
│   └── conditions.py      # Status conditions
├── combat/                 # Combat system
│   ├── __init__.py
│   ├── attacks.py         # Attack resolution
│   ├── initiative.py      # Turn order management
│   └── effects.py         # Combat effects
├── characters/             # Character management
│   ├── __init__.py
│   ├── stats.py           # Character statistics
│   ├── classes.py         # Character classes
│   └── equipment.py       # Equipment and items
├── items/                  # Item system
│   ├── __init__.py
│   ├── weapons.py         # Weapon definitions
│   ├── armor.py           # Armor definitions
│   └── magic_items.py     # Magical items
├── spells/                 # Spell system
│   ├── __init__.py
│   ├── spellcasting.py    # Spell casting mechanics
│   ├── schools.py         # Magic schools
│   └── effects.py         # Spell effects
├── aurora/                 # Aurora Builder integration
│   ├── __init__.py
│   ├── parser.py          # Character file parser
│   ├── spells_parser.py   # Spell data parser
│   ├── spell_mechanics_parser.py # Spell mechanics parser
│   ├── integrator.py      # Data integration
│   ├── models.py          # Data models
│   └── srd_filter.py      # SRD compliance filter
├── db/                     # Database layer
│   ├── __init__.py
│   ├── models.py          # Database models
│   ├── connection.py      # Database connection
│   └── migrations.py      # Database migrations
├── api/                    # API layer
│   ├── __init__.py
│   ├── routes.py          # API routes
│   ├── middleware.py      # API middleware
│   └── validation.py      # Request validation
├── ui/                     # User interface
│   ├── __init__.py
│   ├── combat_app.py      # Combat UI
│   ├── character_app.py   # Character management UI
│   └── main_app.py        # Main application UI
└── util/                   # Utilities
    ├── __init__.py
    ├── logging.py         # Logging configuration
    ├── config.py          # Configuration management
    └── helpers.py         # Helper functions
```

## 📁 Tests (`tests/`)

```
tests/
├── unit/                   # Unit tests
│   ├── test_dice.py       # Dice rolling tests
│   ├── test_combat.py     # Combat system tests
│   ├── test_characters.py # Character tests
│   ├── test_spells.py     # Spell system tests
│   └── test_aurora.py     # Aurora parser tests
├── integration/            # Integration tests
│   ├── test_enhanced_combat_ui.py
│   ├── test_enhanced_spells.py
│   ├── test_narrative_system.py
│   ├── test_database_integration.py
│   └── test_memory_system.py
├── performance/            # Performance tests
│   ├── test_optimized_performance.py
│   ├── test_speed_optimization.py
│   ├── test_ultra_fast_performance.py
│   └── test_quick_generation.py
└── debug/                  # Debug tests
    ├── debug_segmenter.py
    ├── debug_lines.py
    ├── debug_nodes.py
    └── debug_text.py
```

## 📁 Documentation (`docs/`)

```
docs/
├── summaries/              # Implementation summaries
│   ├── SAVING_THROW_FIX_SUMMARY.md
│   ├── DICE_ROLLER_FIX_SUMMARY.md
│   ├── ENHANCED_COMBAT_UI_SUMMARY.md
│   └── SPELL_MECHANICS_SUMMARY.md
├── guides/                 # User and developer guides
│   ├── README.md          # Main documentation
│   ├── LEGAL.md           # Legal compliance
│   ├── PROJECT_STRUCTURE.md
│   ├── TRAINING_GUIDE.md
│   ├── STORY_CONTINUITY_GUIDE.md
│   ├── INTEGRACAO_OLLAMA.md
│   ├── AURORA_INTEGRATION.md
│   ├── PROGRESSO_MODULO_AURORA.md
│   ├── PROGRESSO_MODULO_CHARACTER.md
│   ├── PROGRESSO_MODULO_UI.md
│   ├── GUIA_USO.md
│   ├── SOLUCAO_INSTALACAO.md
│   ├── SOLUCAO_COMPLETA.md
│   ├── DATABASE_INTEGRATION_COMPLETE.md
│   └── README_STORY_CONTINUITY.md
└── api/                    # API documentation
    └── (future API docs)
```

## 📁 Tools (`tools/`)

```
tools/
├── rpgia_cli.py           # Main CLI tool
├── launch_combat_ui.py    # Combat UI launcher
├── run_ui.py              # UI runner
└── (other CLI tools)
```

## 📁 Scripts (`scripts/`)

```
scripts/
├── training/               # Training scripts
│   ├── train_*.py         # Various training scripts
│   ├── create_rpg_model.py
│   ├── demo_ollama_rpgia.py
│   ├── test_llama2_rpg.py
│   ├── test_trained_model.py
│   ├── test_true_streaming.py
│   ├── test_streaming_ui.py
│   ├── test_enhanced_rpgia.py
│   ├── test_simple_patterns.py
│   ├── test_nodes.py
│   ├── test_pipeline_simple.py
│   ├── test_structured_narrative.py
│   ├── Modelfile
│   ├── requirements_training.txt
│   └── requirements_memory.txt
├── debug/                  # Debug scripts
│   └── (debug utilities)
├── setup_story_tables.py  # Database setup
└── (other utility scripts)
```

## 📁 Data (`data/`)

```
data/
├── spells.json            # Spell database
├── items.json             # Item database
├── monsters.json          # Monster database
└── (other game data)
```

## 📁 Database (`database/`)

```
database/
├── database_setup.sql     # Database schema
└── (database files)
```

## 📁 Configuration Files

### Root Level Configuration
- `requirements.txt` - Main Python dependencies
- `requirements_minimal.txt` - Minimal dependencies for basic functionality
- `config.env` - Environment configuration
- `config.env.example` - Example configuration
- `pytest.ini` - Pytest configuration
- `.gitignore` - Git ignore rules

### Batch Files (Windows)
- `start_rpgia.bat` - Main application starter
- `run_rpgia.bat` - Alternative runner
- `test_system.bat` - System test runner
- `test_and_fix.bat` - Test and fix utility
- `install.bat` - Installation script
- `install_simple.bat` - Simple installation

## 📁 External Data

### Aurora Builder Integration
- `Aurora/` - Aurora Builder character files (.dnd5e, .xml)

### Model Training
- `models/` - Trained AI models
- `ollama_results/` - Training results and outputs
- `adventures/` - Adventure content and stories

### Logs and Cache
- `logs/` - Application logs
- `__pycache__/` - Python cache files
- `.pytest_cache/` - Pytest cache

## 🔧 Development Workflow

### Running Tests
```bash
# Unit tests
python -m pytest tests/unit/

# Integration tests
python -m pytest tests/integration/

# Performance tests
python -m pytest tests/performance/

# All tests
python -m pytest tests/
```

### Running the Application
```bash
# Main CLI
python tools/rpgia_cli.py

# Combat UI
python tools/launch_combat_ui.py

# Main UI
python tools/run_ui.py
```

### Training Models
```bash
# Navigate to training scripts
cd scripts/training/

# Run training scripts
python train_basic.py
python create_rpg_model.py
```

## 📋 Key Features by Directory

### Core Engine (`src/rules/`, `src/combat/`)
- D&D 5e rules implementation
- Dice rolling system
- Combat mechanics
- Damage calculations

### Character System (`src/characters/`, `src/aurora/`)
- Character management
- Aurora Builder integration
- Character parsing and validation

### Spell System (`src/spells/`, `src/aurora/`)
- Spell casting mechanics
- Spell data parsing
- Spell mechanics extraction

### User Interface (`src/ui/`)
- Combat UI (Tkinter)
- Character management UI
- Main application interface

### Data Management (`src/db/`, `data/`)
- Database integration
- JSON data storage
- Data persistence

### Testing (`tests/`)
- Comprehensive test coverage
- Unit, integration, and performance tests
- Debug utilities

This structure provides a clean, organized, and maintainable codebase that follows Python best practices and makes it easy to find and work with specific functionality.
