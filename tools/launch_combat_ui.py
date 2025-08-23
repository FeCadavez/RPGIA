#!/usr/bin/env python3
"""
RPGIA Combat UI Launcher

Launch the combat UI for selecting characters and running combat simulations.
"""

import sys
from pathlib import Path

# Add src to path so we can import our modules
sys.path.insert(0, str(Path(__file__).parent / "src"))

# Import and run the combat application
from ui.combat_app import main

if __name__ == "__main__":
    print("🎮 Launching RPGIA Combat UI...")
    print("📁 Looking for characters in Aurora/Characters/")
    print("⚔️ Ready for combat!")
    print()
    
    main()
