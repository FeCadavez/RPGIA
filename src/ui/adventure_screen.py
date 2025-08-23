"""
Adventure Selection Screen for RPGIA
Allows users to start new adventures or continue existing ones
"""

from textual.app import ComposeResult
from textual.containers import Container, Vertical, Horizontal
from textual.widgets import Button, Static, Input, Label, DataTable, Header, Footer
from textual.screen import Screen
from textual.reactive import reactive
from textual import work
import logging
from typing import List, Dict, Any, Optional

from memory.story_manager import StoryManager
from pathlib import Path

logger = logging.getLogger(__name__)

class AdventureSelectionScreen(Screen):
    """
    Screen for selecting or creating adventures
    """
    
    CSS_PATH = str(Path(__file__).parent.parent.parent / "rpgia.css")
    
    def __init__(self, story_manager: StoryManager, character_id: str):
        super().__init__()
        self.story_manager = story_manager
        self.character_id = character_id
        self.adventures: List[Dict[str, Any]] = []
        self.selected_adventure: Optional[str] = None
        
    def compose(self) -> ComposeResult:
        """Compose the adventure selection interface"""
        yield Header()
        
        with Container(id="adventure-container"):
            yield Label("🎲 Adventure Selection", classes="title")
            
            with Vertical(id="adventure-content"):
                # Instructions
                yield Label("🎮 How to start: Type an adventure name and press Enter or click 'Create Adventure'", classes="instruction")
                yield Label("⌨️  Shortcuts: Ctrl+N (focus name), Ctrl+Enter (create), ↑↓ (navigate), Enter (continue)", classes="instruction")
                
                # New Adventure Section
                yield Label("Create New Adventure", classes="section-title")
                with Horizontal(id="new-adventure-form"):
                    yield Input(placeholder="Adventure Name (e.g., 'The Lost Artifact')", id="adventure-name", value="New Adventure")
                    yield Input(placeholder="Starting Location (optional)", id="starting-location", value="taverna")
                    yield Button("Create Adventure", id="create-adventure", variant="primary")
                
                # Existing Adventures Section
                yield Label("Continue Existing Adventure", classes="section-title")
                yield Label("💡 Click on a row to select, double-click to continue", classes="instruction")
                yield DataTable(id="adventures-table")
                
                with Horizontal(id="adventure-actions"):
                    yield Button("Continue Selected", id="continue-adventure", variant="success", disabled=True)
                    yield Button("Delete Selected", id="delete-adventure", variant="error", disabled=True)
                    yield Button("Back to Main", id="back-to-main", variant="default")
        
        yield Footer()
    
    def on_mount(self) -> None:
        """Initialize the screen when mounted"""
        logger.info("AdventureSelectionScreen on_mount called")
        try:
            self.load_adventures()
            self.setup_table()
            logger.info("AdventureSelectionScreen on_mount completed successfully")
        except Exception as e:
            logger.error(f"Error in AdventureSelectionScreen on_mount: {e}", exc_info=True)
    
    @work(thread=True)
    def load_adventures(self) -> None:
        """Load available adventures from database"""
        logger.info(f"Loading adventures for character_id: {self.character_id}")
        try:
            self.adventures = self.story_manager.get_available_adventures(self.character_id)
            logger.info(f"Loaded {len(self.adventures)} adventures")
            self.update_table()
        except Exception as e:
            logger.error(f"Error loading adventures: {e}", exc_info=True)
            self.notify("Error loading adventures", severity="error")
    
    def setup_table(self) -> None:
        """Setup the adventures table"""
        table = self.query_one("#adventures-table", DataTable)
        table.add_columns("Adventure Name", "Location", "Last Updated", "Status")
    
    def update_table(self) -> None:
        """Update the adventures table with current data"""
        table = self.query_one("#adventures-table", DataTable)
        table.clear()
        
        for adventure in self.adventures:
            status = "🟢 Active" if adventure.get('is_active', True) else "🔴 Inactive"
            table.add_row(
                adventure.get('adventure_name', 'Unknown'),
                adventure.get('current_location', 'Unknown'),
                adventure.get('last_updated', 'Unknown').strftime('%Y-%m-%d %H:%M') if hasattr(adventure.get('last_updated'), 'strftime') else str(adventure.get('last_updated', 'Unknown')),
                status
            )
        
        # Auto-select first adventure if there's only one
        if len(self.adventures) == 1:
            self.selected_adventure = self.adventures[0]['session_id']
            table.move_cursor(row=0)
            
            # Enable action buttons
            continue_btn = self.query_one("#continue-adventure", Button)
            delete_btn = self.query_one("#delete-adventure", Button)
            continue_btn.disabled = False
            delete_btn.disabled = False
            
            # Show selection feedback
            adventure_name = self.adventures[0].get('adventure_name', 'Unknown')
            self.notify(f"Auto-selected adventure: {adventure_name}", severity="information")
    
    def on_button_pressed(self, event: Button.Pressed) -> None:
        """Handle button presses"""
        button_id = event.button.id
        
        if button_id == "create-adventure":
            self.create_new_adventure()
        elif button_id == "continue-adventure":
            self.continue_selected_adventure()
        elif button_id == "delete-adventure":
            self.delete_selected_adventure()
        elif button_id == "back-to-main":
            self.app.pop_screen()
    
    def create_new_adventure(self) -> None:
        """Create a new adventure"""
        try:
            name_input = self.query_one("#adventure-name", Input)
            location_input = self.query_one("#starting-location", Input)
            
            adventure_name = name_input.value.strip()
            starting_location = location_input.value.strip() or "taverna"
            
            if not adventure_name:
                self.notify("Please enter an adventure name", severity="warning")
                return
            
            # Create new adventure
            session_id = self.story_manager.create_new_adventure(
                character_id=self.character_id,
                adventure_name=adventure_name,
                starting_location=starting_location
            )
            
            self.notify(f"Adventure '{adventure_name}' created successfully!", severity="information")
            
            # Clear inputs
            name_input.value = ""
            
            # Reload adventures
            self.load_adventures()
            
        except Exception as e:
            logger.error(f"Error creating adventure: {e}")
            self.notify("Error creating adventure", severity="error")
    
    def continue_selected_adventure(self) -> None:
        """Continue the selected adventure"""
        if not self.selected_adventure:
            self.notify("Please select an adventure to continue", severity="warning")
            return
        
        try:
            # Load the adventure
            adventure = self.story_manager.load_existing_adventure(self.selected_adventure)
            if adventure:
                logger.info(f"Loading adventure: {adventure.adventure_name}")
                
                # Store session ID in app state
                self.app.current_session_id = self.selected_adventure
                self.app.current_adventure = adventure
                logger.info(f"Stored adventure in app state - session_id: {self.app.current_session_id}")
                
                # Navigate to main screen
                self.app.pop_screen()
                logger.info("Popped adventure screen, returning to main screen")
                
                # Update the main screen with adventure info
                main_screen = self.app.screen_stack[-1] if self.app.screen_stack else None
                if main_screen and hasattr(main_screen, 'update_adventure_info'):
                    logger.info("Calling update_adventure_info on main screen")
                    main_screen.update_adventure_info()
                else:
                    logger.warning(f"Main screen not found or missing update_adventure_info method. Screen stack: {len(self.app.screen_stack)}")
                    # If no main screen, create one using the app's method
                    logger.info("Creating new MainScreen via app")
                    try:
                        from ui.screens import MainScreen
                        main_screen = MainScreen()
                        self.app.push_screen(main_screen)
                        # Update it after pushing
                        if hasattr(main_screen, 'update_adventure_info'):
                            main_screen.update_adventure_info()
                    except Exception as e:
                        logger.error(f"Error creating MainScreen: {e}", exc_info=True)
                
                self.notify(f"Continuing adventure: {adventure.adventure_name}", severity="information")
            else:
                self.notify("Error loading adventure", severity="error")
                
        except Exception as e:
            logger.error(f"Error continuing adventure: {e}")
            self.notify("Error continuing adventure", severity="error")
    
    def delete_selected_adventure(self) -> None:
        """Delete the selected adventure"""
        if not self.selected_adventure:
            self.notify("Please select an adventure to delete", severity="warning")
            return
        
        try:
            # Get adventure name for confirmation
            adventure_name = "Unknown"
            for adventure in self.adventures:
                if adventure['session_id'] == self.selected_adventure:
                    adventure_name = adventure.get('adventure_name', 'Unknown')
                    break
            
            # Delete the adventure from database
            success = self.story_manager.delete_adventure(self.selected_adventure)
            
            if success:
                self.notify(f"Adventure '{adventure_name}' deleted successfully!", severity="information")
                
                # Clear selection
                self.selected_adventure = None
                
                # Disable action buttons
                continue_btn = self.query_one("#continue-adventure", Button)
                delete_btn = self.query_one("#delete-adventure", Button)
                continue_btn.disabled = True
                delete_btn.disabled = True
                
                # Reload adventures
                self.load_adventures()
            else:
                self.notify("Error deleting adventure", severity="error")
                
        except Exception as e:
            logger.error(f"Error deleting adventure: {e}", exc_info=True)
            self.notify("Error deleting adventure", severity="error")
    
    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        """Handle adventure selection"""
        logger.info(f"Row selected: {event.cursor_row}, total adventures: {len(self.adventures)}")
        if event.cursor_row < len(self.adventures):
            self.selected_adventure = self.adventures[event.cursor_row]['session_id']
            adventure_name = self.adventures[event.cursor_row].get('adventure_name', 'Unknown')
            
            # Enable action buttons
            continue_btn = self.query_one("#continue-adventure", Button)
            delete_btn = self.query_one("#delete-adventure", Button)
            continue_btn.disabled = False
            delete_btn.disabled = False
            
            # Show selection feedback
            self.notify(f"Selected adventure: {adventure_name}", severity="information")
        else:
            logger.warning(f"Invalid row selection: {event.cursor_row} >= {len(self.adventures)}")
    
    def on_data_table_row_double_clicked(self, event: DataTable.RowSelected) -> None:
        """Handle double-click to continue adventure"""
        if event.cursor_row < len(self.adventures):
            self.selected_adventure = self.adventures[event.cursor_row]['session_id']
            self.continue_selected_adventure()
    
    def on_input_submitted(self, event: Input.Submitted) -> None:
        """Handle input submission (Enter key)"""
        if event.input.id == "adventure-name":
            self.create_new_adventure()
    
    def on_key(self, event) -> None:
        """Handle keyboard shortcuts"""
        if event.key == "ctrl+n":
            # Focus on adventure name input
            name_input = self.query_one("#adventure-name", Input)
            name_input.focus()
        elif event.key == "ctrl+enter":
            # Create adventure with current input
            self.create_new_adventure()
        elif event.key == "up" or event.key == "down":
            # Navigate table with arrow keys
            table = self.query_one("#adventures-table", DataTable)
            if table:
                if event.key == "up" and table.cursor_row > 0:
                    table.move_cursor(row=table.cursor_row - 1)
                elif event.key == "down" and table.cursor_row < len(self.adventures) - 1:
                    table.move_cursor(row=table.cursor_row + 1)
                # Trigger selection
                if table.cursor_row < len(self.adventures):
                    self.selected_adventure = self.adventures[table.cursor_row]['session_id']
                    adventure_name = self.adventures[table.cursor_row].get('adventure_name', 'Unknown')
                    
                    # Enable action buttons
                    continue_btn = self.query_one("#continue-adventure", Button)
                    delete_btn = self.query_one("#delete-adventure", Button)
                    continue_btn.disabled = False
                    delete_btn.disabled = False
                    
                    # Show selection feedback
                    self.notify(f"Selected adventure: {adventure_name}", severity="information")
        elif event.key == "enter" and self.selected_adventure:
            # Enter key to continue selected adventure
            self.continue_selected_adventure()


class AdventureInfoWidget(Static):
    """
    Widget to display current adventure information
    """
    
    adventure_name = reactive("")
    current_location = reactive("")
    story_summary = reactive("")
    
    def __init__(self, session_id: str = None, **kwargs):
        super().__init__(**kwargs)
        self.session_id = session_id
    
    def compose(self) -> ComposeResult:
        """Compose the adventure info widget"""
        with Container(id="adventure-info"):
            yield Label("Current Adventure", classes="info-title")
            yield Label("", id="adventure-name-display")
            yield Label("", id="location-display")
            yield Label("", id="summary-display")
    
    def update_info(self, adventure_name: str, location: str, summary: str) -> None:
        """Update the displayed adventure information"""
        self.adventure_name = adventure_name
        self.current_location = location
        self.story_summary = summary
        
        # Update display
        name_display = self.query_one("#adventure-name-display", Label)
        location_display = self.query_one("#location-display", Label)
        summary_display = self.query_one("#summary-display", Label)
        
        name_display.update(f"🎲 {adventure_name}")
        location_display.update(f"📍 {location}")
        summary_display.update(f"📖 {summary}")
    
    def clear_info(self) -> None:
        """Clear the adventure information"""
        self.update_info("No Adventure", "Unknown", "No active adventure")
