"""
Combat UI Application

A tkinter-based GUI for character selection and combat gameplay using Aurora character files.
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from pathlib import Path
from typing import List, Optional, Dict
import logging

# Import our modules
import sys
sys.path.append(str(Path(__file__).parent.parent))

from aurora.parser import AuroraParser, AuroraCharacter
from aurora.spells_parser import AuroraSpellsParser
from rules.dice import DiceRoller, set_global_seed
from combat.attacks import AttackRoll, AttackResult, resolve_attack, AttackType
from rules.damage import DamageType

logger = logging.getLogger(__name__)


class CharacterSelectionWindow:
    """Window for selecting characters from Aurora files"""
    
    def __init__(self, parent=None):
        self.parent = parent
        self.window = tk.Toplevel(parent) if parent else tk.Tk()
        self.window.title("Select Characters")
        self.window.geometry("800x600")
        
        self.parser = AuroraParser()
        self.characters: List[AuroraCharacter] = []
        self.selected_characters: List[AuroraCharacter] = []
        
        self.setup_ui()
        self.load_characters()
    
    def setup_ui(self):
        """Set up the character selection UI"""
        # Title
        title_label = tk.Label(self.window, text="Aurora Character Selection", 
                              font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Character list frame
        list_frame = tk.Frame(self.window)
        list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Treeview for character list
        columns = ("Name", "Race", "Class", "Level", "STR", "DEX", "CON", "INT", "WIS", "CHA")
        self.character_tree = ttk.Treeview(list_frame, columns=columns, show="headings", height=15)
        
        # Configure columns
        for col in columns:
            self.character_tree.heading(col, text=col)
            if col in ["Level", "STR", "DEX", "CON", "INT", "WIS", "CHA"]:
                self.character_tree.column(col, width=50, anchor="center")
            elif col == "Name":
                self.character_tree.column(col, width=150)
            else:
                self.character_tree.column(col, width=120)
        
        # Scrollbar for treeview
        scrollbar = ttk.Scrollbar(list_frame, orient=tk.VERTICAL, command=self.character_tree.yview)
        self.character_tree.configure(yscrollcommand=scrollbar.set)
        
        self.character_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Buttons frame
        button_frame = tk.Frame(self.window)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Refresh List", command=self.load_characters).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Browse Folder", command=self.browse_folder).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Add to Combat", command=self.add_to_combat).pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Start Combat", command=self.start_combat).pack(side=tk.LEFT, padx=5)
        
        # Selected characters frame
        selected_frame = tk.LabelFrame(self.window, text="Selected for Combat", font=("Arial", 12, "bold"))
        selected_frame.pack(fill=tk.X, padx=10, pady=5)
        
        self.selected_listbox = tk.Listbox(selected_frame, height=4)
        self.selected_listbox.pack(fill=tk.X, padx=5, pady=5)
        
        # Status bar
        self.status_var = tk.StringVar()
        self.status_var.set("Ready - Load characters from Aurora/Characters/")
        status_bar = tk.Label(self.window, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def load_characters(self):
        """Load characters from Aurora/Characters directory"""
        try:
            aurora_dir = Path("Aurora/Characters")
            if not aurora_dir.exists():
                self.status_var.set("Aurora/Characters directory not found")
                return
            
            # Clear existing items
            for item in self.character_tree.get_children():
                self.character_tree.delete(item)
            
            # Load character files
            character_files = self.parser.discover_character_files(aurora_dir)
            self.characters = []
            
            for file_path in character_files:
                character = self.parser.parse_character_file(file_path)
                if character:
                    self.characters.append(character)
                    
                    # Add to tree
                    self.character_tree.insert("", tk.END, values=(
                        character.name,
                        character.race,
                        character.character_class,
                        character.level,
                        f"{character.strength} ({character.get_ability_modifier('strength'):+d})",
                        f"{character.dexterity} ({character.get_ability_modifier('dexterity'):+d})",
                        f"{character.constitution} ({character.get_ability_modifier('constitution'):+d})",
                        f"{character.intelligence} ({character.get_ability_modifier('intelligence'):+d})",
                        f"{character.wisdom} ({character.get_ability_modifier('wisdom'):+d})",
                        f"{character.charisma} ({character.get_ability_modifier('charisma'):+d})"
                    ))
            
            self.status_var.set(f"Loaded {len(self.characters)} characters")
            
        except Exception as e:
            logger.error(f"Error loading characters: {e}")
            self.status_var.set(f"Error loading characters: {e}")
    
    def browse_folder(self):
        """Browse for a different character folder"""
        folder = filedialog.askdirectory(title="Select Character Folder")
        if folder:
            try:
                folder_path = Path(folder)
                character_files = self.parser.discover_character_files(folder_path)
                
                # Clear existing items
                for item in self.character_tree.get_children():
                    self.character_tree.delete(item)
                
                self.characters = []
                
                for file_path in character_files:
                    character = self.parser.parse_character_file(file_path)
                    if character:
                        self.characters.append(character)
                        
                        # Add to tree
                        self.character_tree.insert("", tk.END, values=(
                            character.name,
                            character.race,
                            character.character_class,
                            character.level,
                            f"{character.strength} ({character.get_ability_modifier('strength'):+d})",
                            f"{character.dexterity} ({character.get_ability_modifier('dexterity'):+d})",
                            f"{character.constitution} ({character.get_ability_modifier('constitution'):+d})",
                            f"{character.intelligence} ({character.get_ability_modifier('intelligence'):+d})",
                            f"{character.wisdom} ({character.get_ability_modifier('wisdom'):+d})",
                            f"{character.charisma} ({character.get_ability_modifier('charisma'):+d})"
                        ))
                
                self.status_var.set(f"Loaded {len(self.characters)} characters from {folder}")
                
            except Exception as e:
                logger.error(f"Error browsing folder: {e}")
                messagebox.showerror("Error", f"Failed to load characters from folder: {e}")
    
    def add_to_combat(self):
        """Add selected character to combat list"""
        selection = self.character_tree.selection()
        if not selection:
            messagebox.showwarning("No Selection", "Please select a character to add to combat")
            return
        
        # Get selected character
        item = selection[0]
        index = self.character_tree.index(item)
        character = self.characters[index]
        
        # Check if already selected
        if character not in self.selected_characters:
            self.selected_characters.append(character)
            self.selected_listbox.insert(tk.END, f"{character.name} - {character.character_class}")
            self.status_var.set(f"Added {character.name} to combat")
        else:
            messagebox.showinfo("Already Selected", f"{character.name} is already selected for combat")
    
    def start_combat(self):
        """Start combat with selected characters"""
        if len(self.selected_characters) < 1:
            messagebox.showwarning("No Characters", "Please select at least one character for combat")
            return
        
        # Close this window and start combat
        self.window.destroy()
        
        # Start combat window
        combat_window = CombatWindow(self.selected_characters)
        combat_window.run()


class SpellCastingDialog:
    """Dialog for casting spells in combat"""
    
    def __init__(self, parent, character: AuroraCharacter, target_name: str, spells_data: dict, dice_roller=None):
        self.parent = parent
        self.character = character
        self.target_name = target_name
        self.spells_data = spells_data
        self.selected_spell = None
        self.result = None
        self.dice_roller = dice_roller
        
        # Create dialog window
        self.window = tk.Toplevel(parent)
        self.window.title(f"Cast Spell - {character.name}")
        self.window.geometry("800x600")
        self.window.transient(parent)
        self.window.grab_set()
        
        self.setup_ui()
    
    def setup_ui(self):
        """Set up the spell casting UI"""
        # Title
        title_label = tk.Label(self.window, text=f"🔮 {self.character.name} casts a spell", 
                              font=("Arial", 16, "bold"))
        title_label.pack(pady=10)
        
        # Character info
        char_info = tk.Label(self.window, 
                            text=f"Level {self.character.level} {self.character.character_class} | "
                                 f"Spell Save DC: {self.character.get_spell_save_dc()} | "
                                 f"Spell Attack: +{self.character.get_spell_attack_bonus()}",
                            font=("Arial", 10))
        char_info.pack(pady=5)
        
        # Target info
        target_info = tk.Label(self.window, text=f"Target: {self.target_name}", 
                              font=("Arial", 12, "bold"))
        target_info.pack(pady=5)
        
        # Spell selection frame
        spell_frame = tk.LabelFrame(self.window, text="Select Spell", font=("Arial", 12, "bold"))
        spell_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Spell list
        self.spell_listbox = tk.Listbox(spell_frame, font=("Courier", 10))
        spell_scrollbar = ttk.Scrollbar(spell_frame, orient=tk.VERTICAL, command=self.spell_listbox.yview)
        self.spell_listbox.configure(yscrollcommand=spell_scrollbar.set)
        
        self.spell_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        spell_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Bind selection event
        self.spell_listbox.bind('<<ListboxSelect>>', self.on_spell_select)
        
        # Spell details frame
        self.details_frame = tk.LabelFrame(self.window, text="Spell Details", font=("Arial", 12, "bold"))
        self.details_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        self.details_text = tk.Text(self.details_frame, height=8, font=("Courier", 9), wrap=tk.WORD)
        details_scrollbar = ttk.Scrollbar(self.details_frame, orient=tk.VERTICAL, command=self.details_text.yview)
        self.details_text.configure(yscrollcommand=details_scrollbar.set)
        
        self.details_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        details_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Buttons frame
        button_frame = tk.Frame(self.window)
        button_frame.pack(pady=10)
        
        tk.Button(button_frame, text="Cast Spell", command=self.cast_spell, 
                 font=("Arial", 12, "bold"), bg="#4ecdc4", fg="white").pack(side=tk.LEFT, padx=5)
        tk.Button(button_frame, text="Cancel", command=self.cancel, 
                 font=("Arial", 12)).pack(side=tk.LEFT, padx=5)
        
        # Load spells
        self.load_spells()
    
    def load_spells(self):
        """Load character's spells into the listbox"""
        if not self.character.spells:
            self.spell_listbox.insert(tk.END, "No spells known")
            return
        
        # Get available spells from spells_data
        available_spells = []
        for spell_id in self.character.spells:
            if spell_id in self.spells_data["spells"]:
                spell_info = self.spells_data["spells"][spell_id]["spell"]
                available_spells.append((spell_id, spell_info))
        
        # Sort by level, then by name
        available_spells.sort(key=lambda x: (x[1]["level"], x[1]["name"]))
        
        for spell_id, spell_info in available_spells:
            level_text = f"Level {spell_info['level']}" if spell_info['level'] > 0 else "Cantrip"
            display_text = f"{spell_info['name']} ({level_text} {spell_info['school']})"
            self.spell_listbox.insert(tk.END, display_text)
    
    def on_spell_select(self, event):
        """Handle spell selection"""
        selection = self.spell_listbox.curselection()
        if not selection:
            return
        
        index = selection[0]
        
        # Get available spells from spells_data
        available_spells = []
        for spell_id in self.character.spells:
            if spell_id in self.spells_data["spells"]:
                spell_info = self.spells_data["spells"][spell_id]["spell"]
                available_spells.append((spell_id, spell_info))
        
        # Sort by level, then by name
        available_spells.sort(key=lambda x: (x[1]["level"], x[1]["name"]))
        
        if index < len(available_spells):
            spell_id, spell_info = available_spells[index]
            self.selected_spell = spell_info
            self.display_spell_details(spell_info)
    
    def display_spell_details(self, spell_info: dict):
        """Display detailed spell information"""
        self.details_text.delete(1.0, tk.END)
        
        details = f"Name: {spell_info['name']}\n"
        details += f"Level: {spell_info['level']} ({spell_info['school']})\n"
        details += f"Casting Time: {spell_info['casting_time']}\n"
        details += f"Range: {spell_info['range']}\n"
        details += f"Duration: {spell_info['duration']}\n"
        details += f"Components: {', '.join([k for k, v in spell_info['components'].items() if v])}\n"
        if spell_info['material_component']:
            details += f"Material: {spell_info['material_component']}\n"
        details += f"Concentration: {'Yes' if spell_info['concentration'] else 'No'}\n"
        details += f"Ritual: {'Yes' if spell_info['ritual'] else 'No'}\n"
        details += f"Source: {spell_info['source']}\n\n"
        
        # Display mechanics information if available
        mechanics = spell_info.get('mechanics', {})
        if mechanics:
            details += f"=== COMBAT MECHANICS ===\n"
            details += f"Attack Type: {mechanics.get('attack_type', 'none').replace('_', ' ').title()}\n"
            details += f"Saving Throw: {mechanics.get('saving_throw', 'none').title()}\n"
            
            if mechanics.get('damage'):
                details += f"Damage:\n"
                for damage_info in mechanics['damage']:
                    details += f"  {damage_info['dice']} {damage_info['type']} damage ({damage_info['targets']})\n"
            
            if mechanics.get('conditions'):
                details += f"Conditions: {', '.join(mechanics['conditions']).title()}\n"
            
            if mechanics.get('special') and mechanics['special'] != 'none':
                details += f"Special: {mechanics['special']}\n"
            
            details += f"\n"
        
        details += f"Description:\n{spell_info['description']}\n"
        
        self.details_text.insert(tk.END, details)
    
    def cast_spell(self):
        """Cast the selected spell using enhanced mechanics"""
        if not self.selected_spell:
            messagebox.showwarning("No Spell Selected", "Please select a spell to cast")
            return
        
        spell_name = self.selected_spell['name']
        mechanics = self.selected_spell.get('mechanics', {})
        
        # Initialize result
        self.result = {
            'type': 'effect',
            'spell_name': spell_name,
            'target': self.target_name,
            'mechanics_used': True
        }
        
        # Handle different spell types based on mechanics
        attack_type = mechanics.get('attack_type', 'none')
        saving_throw = mechanics.get('saving_throw', 'none')
        damage_info = mechanics.get('damage', [])
        conditions = mechanics.get('conditions', [])
        special = mechanics.get('special', 'none')
        
        # Spell Attack Resolution
        if attack_type != 'none':
            self.result['type'] = 'spell_attack'
            attack_bonus = self.character.get_spell_attack_bonus()
            attack_roll = self.dice_roller.roll_d20()
            total_attack = attack_roll.total + attack_bonus
            
            # Assume target AC of 15 for now (could be made configurable)
            target_ac = 15
            hit = total_attack >= target_ac
            critical_hit = attack_roll.total == 20
            
            self.result.update({
                'attack_roll': attack_roll.total,
                'attack_bonus': attack_bonus,
                'total_attack': total_attack,
                'target_ac': target_ac,
                'hit': hit,
                'critical_hit': critical_hit
            })
            
            if hit and damage_info:
                # Calculate damage
                total_damage = 0
                damage_breakdown = []
                
                for damage_entry in damage_info:
                    dice_formula = damage_entry['dice']
                    damage_type = damage_entry['type']
                    
                    # Parse and roll damage dice
                    if '+' in dice_formula:
                        dice_part, modifier_part = dice_formula.split('+')
                        dice_result = self.dice_roller.roll_dice(dice_part.strip())
                        modifier = int(modifier_part.strip())
                        damage = dice_result.total + modifier
                    else:
                        dice_result = self.dice_roller.roll_dice(dice_formula)
                        damage = dice_result.total
                    
                    # Apply critical hit multiplier
                    if critical_hit:
                        damage *= 2
                    
                    total_damage += damage
                    damage_breakdown.append(f"{damage} {damage_type}")
                
                self.result.update({
                    'damage': total_damage,
                    'damage_breakdown': damage_breakdown,
                    'damage_type': damage_info[0]['type'] if damage_info else 'force'
                })
        
        # Saving Throw Resolution
        elif saving_throw != 'none':
            self.result['type'] = 'saving_throw'
            save_dc = self.character.get_spell_save_dc()
            save_roll = self.dice_roller.roll_d20()
            
            # Assume target has +0 modifier for now (could be made configurable)
            target_modifier = 0
            total_save = save_roll.total + target_modifier
            save_success = total_save >= save_dc
            
            self.result.update({
                'save_dc': save_dc,
                'save_roll': save_roll.total,
                'target_modifier': target_modifier,
                'total_save': total_save,
                'save_success': save_success,
                'save_type': saving_throw
            })
            
            # Handle damage with save
            if damage_info:
                total_damage = 0
                damage_breakdown = []
                
                for damage_entry in damage_info:
                    dice_formula = damage_entry['dice']
                    damage_type = damage_entry['type']
                    
                    # Parse and roll damage dice
                    if '+' in dice_formula:
                        dice_part, modifier_part = dice_formula.split('+')
                        dice_result = self.dice_roller.roll_dice(dice_part.strip())
                        modifier = int(modifier_part.strip())
                        damage = dice_result.total + modifier
                    else:
                        dice_result = self.dice_roller.roll_dice(dice_formula)
                        damage = dice_result.total
                    
                    # Apply damage based on save result
                    if save_success:
                        if 'half damage' in special.lower():
                            damage = damage // 2
                        elif 'no damage' in special.lower():
                            damage = 0
                        # If neither half damage nor no damage specified, target takes no damage
                        else:
                            damage = 0
                    
                    total_damage += damage
                    damage_breakdown.append(f"{damage} {damage_type}")
                
                self.result.update({
                    'damage': total_damage,
                    'damage_breakdown': damage_breakdown,
                    'damage_type': damage_info[0]['type'] if damage_info else 'force',
                    'special_effect': special
                })
            
            # Handle conditions
            if conditions and not save_success:
                self.result['conditions_applied'] = conditions
        
        # Automatic Hit Spells (like Magic Missile)
        elif damage_info and 'automatically hits' in special.lower():
            self.result['type'] = 'auto_hit'
            total_damage = 0
            damage_breakdown = []
            
            for damage_entry in damage_info:
                dice_formula = damage_entry['dice']
                damage_type = damage_entry['type']
                
                # Parse and roll damage dice
                if '+' in dice_formula:
                    dice_part, modifier_part = dice_formula.split('+')
                    dice_result = self.dice_roller.roll_dice(dice_part.strip())
                    modifier = int(modifier_part.strip())
                    damage = dice_result.total + modifier
                else:
                    dice_result = self.dice_roller.roll_dice(dice_formula)
                    damage = dice_result.total
                
                total_damage += damage
                damage_breakdown.append(f"{damage} {damage_type}")
            
            self.result.update({
                'damage': total_damage,
                'damage_breakdown': damage_breakdown,
                'damage_type': damage_info[0]['type'] if damage_info else 'force',
                'special_effect': special
            })
        
        # Defensive/Utility Spells
        else:
            self.result['type'] = 'utility'
            if conditions:
                self.result['conditions_applied'] = conditions
            if special != 'none':
                self.result['special_effect'] = special
        
        self.window.destroy()
    

    
    def cancel(self):
        """Cancel spell casting"""
        self.result = None
        self.window.destroy()


class CombatWindow:
    """Main combat interface"""
    
    def __init__(self, characters: List[AuroraCharacter]):
        self.window = tk.Tk()
        self.window.title("RPGIA Combat")
        self.window.geometry("1200x800")
        
        self.characters = characters
        self.current_character_index = 0
        self.combat_log = []
        self.round_number = 1
        
        # Initialize dice roller
        self.dice_roller = DiceRoller()
        
        # Load spells data
        self.spells_data = self.load_spells_data()
        
        self.setup_ui()
        self.update_display()
    
    def load_spells_data(self) -> dict:
        """Load spells data from JSON file"""
        try:
            spells_file = Path("data/spells.json")
            if spells_file.exists():
                import json
                with open(spells_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            else:
                logger.warning("Spells data file not found, spell casting will be limited")
                return {"spells": {}, "summary": {"total_spells": 0}}
        except Exception as e:
            logger.error(f"Error loading spells data: {e}")
            return {"spells": {}, "summary": {"total_spells": 0}}
    
    def setup_ui(self):
        """Set up the combat UI"""
        # Main title
        title_label = tk.Label(self.window, text="⚔️ RPGIA Combat ⚔️", 
                              font=("Arial", 20, "bold"))
        title_label.pack(pady=10)
        
        # Create main frame with three columns
        main_frame = tk.Frame(self.window)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)
        
        # Left column - Character list
        self.setup_character_panel(main_frame)
        
        # Middle column - Combat actions
        self.setup_action_panel(main_frame)
        
        # Right column - Combat log
        self.setup_log_panel(main_frame)
        
        # Bottom status bar
        self.status_var = tk.StringVar()
        self.status_var.set(f"Round {self.round_number} - {self.characters[0].name}'s turn")
        status_bar = tk.Label(self.window, textvariable=self.status_var, relief=tk.SUNKEN, anchor=tk.W)
        status_bar.pack(side=tk.BOTTOM, fill=tk.X)
    
    def setup_character_panel(self, parent):
        """Set up the character information panel"""
        char_frame = tk.LabelFrame(parent, text="Characters", font=("Arial", 12, "bold"))
        char_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 5))
        
        # Character details
        self.char_text = tk.Text(char_frame, width=30, height=20, font=("Courier", 10))
        char_scrollbar = ttk.Scrollbar(char_frame, orient=tk.VERTICAL, command=self.char_text.yview)
        self.char_text.configure(yscrollcommand=char_scrollbar.set)
        
        self.char_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        char_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Navigation buttons
        nav_frame = tk.Frame(char_frame)
        nav_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=5)
        
        tk.Button(nav_frame, text="◀ Previous", command=self.prev_character).pack(side=tk.LEFT)
        tk.Button(nav_frame, text="Next ▶", command=self.next_character).pack(side=tk.RIGHT)
    
    def setup_action_panel(self, parent):
        """Set up the combat actions panel"""
        action_frame = tk.LabelFrame(parent, text="Combat Actions", font=("Arial", 12, "bold"))
        action_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=5)
        
        # Current character display
        self.current_char_label = tk.Label(action_frame, text="", font=("Arial", 14, "bold"))
        self.current_char_label.pack(pady=10)
        
        # Attack section
        attack_frame = tk.LabelFrame(action_frame, text="Attack")
        attack_frame.pack(fill=tk.X, padx=5, pady=5)
        
        # Target selection
        tk.Label(attack_frame, text="Target:").pack(anchor=tk.W)
        self.target_var = tk.StringVar()
        self.target_combo = ttk.Combobox(attack_frame, textvariable=self.target_var, state="readonly")
        self.target_combo.pack(fill=tk.X, padx=5, pady=2)
        
        # Attack type
        tk.Label(attack_frame, text="Attack Type:").pack(anchor=tk.W)
        self.attack_type_var = tk.StringVar(value="melee")
        ttk.Radiobutton(attack_frame, text="Melee", variable=self.attack_type_var, value="melee").pack(anchor=tk.W)
        ttk.Radiobutton(attack_frame, text="Ranged", variable=self.attack_type_var, value="ranged").pack(anchor=tk.W)
        
        # Attack button
        tk.Button(attack_frame, text="🗡️ Attack", command=self.perform_attack, 
                 font=("Arial", 12, "bold"), bg="#ff6b6b", fg="white").pack(pady=10)
        
        # Other actions
        other_frame = tk.LabelFrame(action_frame, text="Other Actions")
        other_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Button(other_frame, text="🛡️ Defend", command=self.defend).pack(fill=tk.X, pady=2)
        tk.Button(other_frame, text="🔮 Cast Spell", command=self.cast_spell).pack(fill=tk.X, pady=2)
        tk.Button(other_frame, text="⚡ Ready Action", command=self.ready_action).pack(fill=tk.X, pady=2)
        
        # Turn control
        turn_frame = tk.LabelFrame(action_frame, text="Turn Control")
        turn_frame.pack(fill=tk.X, padx=5, pady=5)
        
        tk.Button(turn_frame, text="End Turn", command=self.end_turn, 
                 font=("Arial", 12, "bold")).pack(fill=tk.X, pady=2)
        tk.Button(turn_frame, text="Next Round", command=self.next_round,
                 font=("Arial", 12, "bold"), bg="#4ecdc4", fg="white").pack(fill=tk.X, pady=2)
        
        # Dice roller
        dice_frame = tk.LabelFrame(action_frame, text="Dice Roller")
        dice_frame.pack(fill=tk.X, padx=5, pady=5)
        
        dice_buttons_frame = tk.Frame(dice_frame)
        dice_buttons_frame.pack(fill=tk.X)
        
        for dice in ["d4", "d6", "d8", "d10", "d12", "d20", "d100"]:
            tk.Button(dice_buttons_frame, text=dice, command=lambda d=dice: self.roll_dice(d),
                     width=6).pack(side=tk.LEFT, padx=1)
        
        self.dice_result_var = tk.StringVar()
        tk.Label(dice_frame, textvariable=self.dice_result_var, font=("Arial", 12, "bold")).pack(pady=5)
    
    def setup_log_panel(self, parent):
        """Set up the combat log panel"""
        log_frame = tk.LabelFrame(parent, text="Combat Log", font=("Arial", 12, "bold"))
        log_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(5, 0))
        
        self.log_text = tk.Text(log_frame, width=40, font=("Courier", 9))
        log_scrollbar = ttk.Scrollbar(log_frame, orient=tk.VERTICAL, command=self.log_text.yview)
        self.log_text.configure(yscrollcommand=log_scrollbar.set)
        
        self.log_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        log_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)
        
        # Log controls
        log_controls = tk.Frame(log_frame)
        log_controls.pack(side=tk.BOTTOM, fill=tk.X, pady=5)
        
        tk.Button(log_controls, text="Clear Log", command=self.clear_log).pack(side=tk.LEFT)
        tk.Button(log_controls, text="Save Log", command=self.save_log).pack(side=tk.RIGHT)
    
    def update_display(self):
        """Update the character display and combat state"""
        # Update character list
        self.char_text.delete(1.0, tk.END)
        for i, char in enumerate(self.characters):
            marker = ">>> " if i == self.current_character_index else "    "
            self.char_text.insert(tk.END, f"{marker}{char.name}\n")
            self.char_text.insert(tk.END, f"    {char.race} {char.character_class}\n")
            self.char_text.insert(tk.END, f"    Level {char.level}\n")
            self.char_text.insert(tk.END, f"    STR: {char.strength} ({char.get_ability_modifier('strength'):+d})\n")
            self.char_text.insert(tk.END, f"    DEX: {char.dexterity} ({char.get_ability_modifier('dexterity'):+d})\n")
            self.char_text.insert(tk.END, f"    CON: {char.constitution} ({char.get_ability_modifier('constitution'):+d})\n")
            self.char_text.insert(tk.END, f"    CHA: {char.charisma} ({char.get_ability_modifier('charisma'):+d})\n")
            self.char_text.insert(tk.END, f"    Prof: +{char.proficiency_bonus}\n")
            
            # Show spellcasting info if character has spells
            if char.spells:
                spell_count = len(char.spells)
                self.char_text.insert(tk.END, f"    Spells: {spell_count} known\n")
                self.char_text.insert(tk.END, f"    Spell DC: {char.get_spell_save_dc()}\n")
                self.char_text.insert(tk.END, f"    Spell Attack: +{char.get_spell_attack_bonus()}\n")
            
            self.char_text.insert(tk.END, "\n")
        
        # Update current character
        current_char = self.characters[self.current_character_index]
        self.current_char_label.config(text=f"{current_char.name}'s Turn")
        
        # Update target list (all other characters)
        target_options = [char.name for char in self.characters if char != current_char]
        target_options.append("Training Dummy (AC 15)")  # Add training dummy
        self.target_combo['values'] = target_options
        if target_options:
            self.target_combo.set(target_options[0])
        
        # Update status
        self.status_var.set(f"Round {self.round_number} - {current_char.name}'s turn")
    
    def log_message(self, message: str):
        """Add a message to the combat log"""
        self.combat_log.append(message)
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
    
    def perform_attack(self):
        """Perform an attack action"""
        current_char = self.characters[self.current_character_index]
        target_name = self.target_var.get()
        
        if not target_name:
            messagebox.showwarning("No Target", "Please select a target for the attack")
            return
        
        # Determine attack type
        attack_type = AttackType.MELEE if self.attack_type_var.get() == "melee" else AttackType.RANGED
        
        # Calculate attack bonus (simplified)
        if attack_type == AttackType.MELEE:
            attack_bonus = current_char.get_ability_modifier('strength') + current_char.proficiency_bonus
        else:
            attack_bonus = current_char.get_ability_modifier('dexterity') + current_char.proficiency_bonus
        
        # Determine target AC
        target_ac = 15  # Default for training dummy
        if target_name != "Training Dummy (AC 15)":
            # Find target character
            for char in self.characters:
                if char.name == target_name:
                    # Estimate AC (10 + DEX mod for unarmored)
                    target_ac = 10 + char.get_ability_modifier('dexterity')
                    break
        
        # Create attack roll
        attack_roll = AttackRoll(
            attacker_name=current_char.name,
            target_name=target_name,
            attack_type=attack_type,
            attack_bonus=attack_bonus,
            damage_dice="1d8",  # Standard weapon damage
            damage_type=DamageType.SLASHING,
            damage_modifier=current_char.get_ability_modifier('strength') if attack_type == AttackType.MELEE else current_char.get_ability_modifier('dexterity'),
            target_ac=target_ac
        )
        
        # Resolve attack
        result = resolve_attack(attack_roll)
        
        # Log the result
        if result.critical_hit:
            self.log_message(f"🎯 CRITICAL HIT! {current_char.name} attacks {target_name}")
            self.log_message(f"   Attack: {result.attack_roll} + {result.attack_bonus} = {result.total_attack} vs AC {result.target_ac}")
            self.log_message(f"   Damage: {result.total_damage} {result.damage_type.value}")
        elif result.hit:
            self.log_message(f"✅ HIT! {current_char.name} attacks {target_name}")
            self.log_message(f"   Attack: {result.attack_roll} + {result.attack_bonus} = {result.total_attack} vs AC {result.target_ac}")
            self.log_message(f"   Damage: {result.total_damage} {result.damage_type.value}")
        else:
            self.log_message(f"❌ MISS! {current_char.name} attacks {target_name}")
            self.log_message(f"   Attack: {result.attack_roll} + {result.attack_bonus} = {result.total_attack} vs AC {result.target_ac}")
    
    def defend(self):
        """Perform a defend action"""
        current_char = self.characters[self.current_character_index]
        self.log_message(f"🛡️ {current_char.name} takes the Dodge action (+2 AC until next turn)")
    
    def cast_spell(self):
        """Perform a spell casting action"""
        current_char = self.characters[self.current_character_index]
        target_name = self.target_var.get()
        
        if not target_name:
            messagebox.showwarning("No Target", "Please select a target for the spell")
            return
        
        # Check if character has spells
        if not current_char.spells:
            self.log_message(f"🔮 {current_char.name} has no spells to cast")
            return
        
        # Open spell casting dialog
        dialog = SpellCastingDialog(self.window, current_char, target_name, self.spells_data, self.dice_roller)
        self.window.wait_window(dialog.window)
        
        # Handle spell casting result
        if dialog.result:
            result = dialog.result
            spell_name = result['spell_name']
            target = result['target']
            
            # Enhanced spell resolution with mechanics
            if result['type'] == 'spell_attack':
                if result['hit']:
                    if result['critical_hit']:
                        self.log_message(f"🎯 CRITICAL HIT! {current_char.name} casts {spell_name} at {target}")
                        self.log_message(f"   Attack: {result['attack_roll']} + {result['attack_bonus']} = {result['total_attack']} vs AC {result['target_ac']}")
                    else:
                        self.log_message(f"✅ HIT! {current_char.name} casts {spell_name} at {target}")
                        self.log_message(f"   Attack: {result['attack_roll']} + {result['attack_bonus']} = {result['total_attack']} vs AC {result['target_ac']}")
                    
                    if 'damage' in result:
                        damage_text = f"   Damage: {result['damage']} {result['damage_type']}"
                        if len(result['damage_breakdown']) > 1:
                            damage_text += f" ({', '.join(result['damage_breakdown'])})"
                        self.log_message(damage_text)
                else:
                    self.log_message(f"❌ MISS! {current_char.name} casts {spell_name} at {target}")
                    self.log_message(f"   Attack: {result['attack_roll']} + {result['attack_bonus']} = {result['total_attack']} vs AC {result['target_ac']}")
            
            elif result['type'] == 'saving_throw':
                self.log_message(f"🔮 {current_char.name} casts {spell_name} at {target}")
                self.log_message(f"   Save DC: {result['save_dc']} ({result['save_type'].title()})")
                self.log_message(f"   Target rolls: {result['save_roll']} + {result['target_modifier']} = {result['total_save']}")
                
                if result['save_success']:
                    self.log_message(f"   ✅ Target succeeds the save!")
                    if 'damage' in result and result['damage'] > 0:
                        if 'half damage' in result.get('special_effect', '').lower():
                            self.log_message(f"   Damage: {result['damage']} {result['damage_type']} (half damage on success)")
                        else:
                            self.log_message(f"   Damage: {result['damage']} {result['damage_type']}")
                    elif 'damage' in result and result['damage'] == 0:
                        self.log_message(f"   No damage taken (save successful)")
                else:
                    self.log_message(f"   ❌ Target fails the save!")
                    if 'damage' in result:
                        self.log_message(f"   Damage: {result['damage']} {result['damage_type']}")
                    if 'conditions_applied' in result:
                        self.log_message(f"   Conditions: {', '.join(result['conditions_applied']).title()}")
            
            elif result['type'] == 'auto_hit':
                self.log_message(f"🎯 {current_char.name} casts {spell_name} at {target} (automatically hits)")
                if 'damage' in result:
                    damage_text = f"   Damage: {result['damage']} {result['damage_type']}"
                    if len(result['damage_breakdown']) > 1:
                        damage_text += f" ({', '.join(result['damage_breakdown'])})"
                    self.log_message(damage_text)
            
            elif result['type'] == 'utility':
                self.log_message(f"🔮 {current_char.name} casts {spell_name} at {target}")
                if 'conditions_applied' in result:
                    self.log_message(f"   Conditions: {', '.join(result['conditions_applied']).title()}")
                if 'special_effect' in result:
                    self.log_message(f"   Effect: {result['special_effect']}")
            
            # Fallback for old format
            elif result['type'] == 'damage':
                self.log_message(f"🔮 {current_char.name} casts {spell_name} at {target}")
                self.log_message(f"   Damage: {result['damage']} ({result['damage_dice']})")
            elif result['type'] == 'defense':
                self.log_message(f"🔮 {current_char.name} casts {spell_name}")
                self.log_message(f"   Effect: {result['effect']}")
            elif result['type'] == 'effect':
                self.log_message(f"🔮 {result['effect']}")
        else:
            self.log_message(f"🔮 {current_char.name} decides not to cast a spell")
    
    def ready_action(self):
        """Ready an action"""
        current_char = self.characters[self.current_character_index]
        self.log_message(f"⚡ {current_char.name} readies an action")
    
    def roll_dice(self, dice_type: str):
        """Roll dice and display result"""
        from rules.dice import DiceType
        
        dice_map = {
            "d4": DiceType.D4,
            "d6": DiceType.D6,
            "d8": DiceType.D8,
            "d10": DiceType.D10,
            "d12": DiceType.D12,
            "d20": DiceType.D20,
            "d100": DiceType.D100
        }
        
        if dice_type in dice_map:
            result = self.dice_roller.roll(dice_map[dice_type])
            self.dice_result_var.set(f"{dice_type}: {result.result}")
            self.log_message(f"🎲 Rolled {dice_type}: {result.result}")
    
    def prev_character(self):
        """Switch to previous character in list"""
        if self.current_character_index > 0:
            self.current_character_index -= 1
            self.update_display()
    
    def next_character(self):
        """Switch to next character in list"""
        if self.current_character_index < len(self.characters) - 1:
            self.current_character_index += 1
            self.update_display()
    
    def end_turn(self):
        """End current character's turn"""
        current_char = self.characters[self.current_character_index]
        self.log_message(f"--- {current_char.name} ends their turn ---")
        
        # Move to next character
        self.current_character_index = (self.current_character_index + 1) % len(self.characters)
        
        # If we've gone through all characters, increment round
        if self.current_character_index == 0:
            self.round_number += 1
            self.log_message(f"=== Round {self.round_number} begins ===")
        
        self.update_display()
    
    def next_round(self):
        """Advance to next round"""
        self.round_number += 1
        self.current_character_index = 0
        self.log_message(f"=== Round {self.round_number} begins ===")
        self.update_display()
    
    def clear_log(self):
        """Clear the combat log"""
        self.combat_log.clear()
        self.log_text.delete(1.0, tk.END)
    
    def save_log(self):
        """Save the combat log to a file"""
        filename = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")]
        )
        if filename:
            try:
                with open(filename, 'w', encoding='utf-8') as f:
                    for message in self.combat_log:
                        f.write(f"{message}\n")
                self.log_message(f"💾 Combat log saved to {filename}")
            except Exception as e:
                messagebox.showerror("Save Error", f"Failed to save log: {e}")
    
    def run(self):
        """Run the combat window"""
        self.log_message("=== Combat begins! ===")
        self.window.mainloop()


def main():
    """Main entry point for the combat application"""
    logging.basicConfig(level=logging.INFO)
    
    # Create and run character selection window
    app = CharacterSelectionWindow()
    app.window.mainloop()


if __name__ == "__main__":
    main()
