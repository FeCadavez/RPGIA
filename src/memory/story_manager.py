"""
Story Manager for RPGIA
Handles story continuity, session management, and adventure persistence
"""

import json
import logging
import uuid
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Any, Tuple
from dataclasses import dataclass, asdict
from pathlib import Path

from .db_handler import (
    save_chat, save_action, save_narrative, save_character_status,
    fetch_chat_history, fetch_player_actions, fetch_character_status,
    MemoryHandler
)

logger = logging.getLogger(__name__)

@dataclass
class AdventureSession:
    """Represents a complete adventure session"""
    session_id: str
    character_id: str
    adventure_name: str
    current_location: str
    story_summary: str
    active_quests: List[Dict[str, Any]]
    npc_relationships: Dict[str, Dict[str, Any]]
    inventory_state: Dict[str, Any]
    character_state: Dict[str, Any]
    created_at: datetime
    last_updated: datetime
    is_active: bool = True

@dataclass
class StoryContext:
    """Current story context for continuity"""
    session_id: str
    character_id: str
    current_location: str
    recent_events: List[str]
    active_npcs: List[str]
    current_quest: Optional[str]
    story_mood: str
    time_of_day: str
    weather: str
    last_narrative: str
    conversation_context: str

class StoryManager:
    """
    Manages story continuity and session persistence
    """
    
    def __init__(self, memory_handler: Optional[MemoryHandler] = None):
        self.memory_handler = memory_handler or MemoryHandler()
        self.active_sessions: Dict[str, AdventureSession] = {}
        self.story_contexts: Dict[str, StoryContext] = {}
        
    def create_new_adventure(self, character_id: str, adventure_name: str, 
                           starting_location: str = "taverna") -> str:
        """
        Creates a new adventure session
        
        Args:
            character_id: ID of the character
            adventure_name: Name of the adventure
            starting_location: Starting location
            
        Returns:
            session_id: Unique session identifier
        """
        session_id = f"adventure_{uuid.uuid4().hex[:8]}"
        
        # Create new adventure session
        adventure = AdventureSession(
            session_id=session_id,
            character_id=character_id,
            adventure_name=adventure_name,
            current_location=starting_location,
            story_summary=f"Adventure '{adventure_name}' started in {starting_location}",
            active_quests=[],
            npc_relationships={},
            inventory_state={},
            character_state={},
            created_at=datetime.now(),
            last_updated=datetime.now()
        )
        
        # Create story context
        context = StoryContext(
            session_id=session_id,
            character_id=character_id,
            current_location=starting_location,
            recent_events=[f"Adventure '{adventure_name}' began"],
            active_npcs=[],
            current_quest=None,
            story_mood="neutral",
            time_of_day="day",
            weather="clear",
            last_narrative=f"You find yourself in a {starting_location}, ready to begin your adventure.",
            conversation_context=""
        )
        
        # Store in memory
        self.active_sessions[session_id] = adventure
        self.story_contexts[session_id] = context
        
        # Save to database
        self._save_adventure_to_db(adventure)
        self._save_context_to_db(context)
        
        logger.info(f"Created new adventure: {adventure_name} (Session: {session_id})")
        return session_id
    
    def load_existing_adventure(self, session_id: str) -> Optional[AdventureSession]:
        """
        Loads an existing adventure session from database
        
        Args:
            session_id: Session identifier
            
        Returns:
            AdventureSession if found, None otherwise
        """
        try:
            # Try to load from database
            adventure = self._load_adventure_from_db(session_id)
            if adventure:
                self.active_sessions[session_id] = adventure
                self.story_contexts[session_id] = self._load_context_from_db(session_id)
                logger.info(f"Loaded existing adventure: {adventure.adventure_name}")
                return adventure
        except Exception as e:
            logger.error(f"Error loading adventure {session_id}: {e}")
        
        return None
    
    def get_available_adventures(self, character_id: str) -> List[Dict[str, Any]]:
        """
        Gets list of available adventures for a character
        
        Args:
            character_id: Character identifier
            
        Returns:
            List of adventure summaries
        """
        try:
            conn = self.memory_handler._get_connection()
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT session_id, adventure_name, current_location, 
                           story_summary, last_updated, is_active
                    FROM adventure_sessions 
                    WHERE character_id = %s 
                    ORDER BY last_updated DESC
                """, (character_id,))
                
                adventures = []
                for row in cursor.fetchall():
                    adventures.append({
                        'session_id': row[0],
                        'adventure_name': row[1],
                        'current_location': row[2],
                        'story_summary': row[3],
                        'last_updated': row[4],
                        'is_active': row[5]
                    })
                
                return adventures
        except Exception as e:
            logger.error(f"Error fetching adventures: {e}")
            return []
        finally:
            self.memory_handler._return_connection(conn)
    
    def update_story_context(self, session_id: str, player_action: str, 
                           ai_response: str, location: Optional[str] = None) -> None:
        """
        Updates the story context with new events
        
        Args:
            session_id: Session identifier
            player_action: Action performed by player
            ai_response: Response from AI
            location: New location (if changed)
        """
        if session_id not in self.story_contexts:
            logger.warning(f"Session {session_id} not found in contexts")
            return
        
        context = self.story_contexts[session_id]
        adventure = self.active_sessions.get(session_id)
        
        # Update location if provided
        if location and location != context.current_location:
            context.current_location = location
            if adventure:
                adventure.current_location = location
        
        # Add to recent events
        context.recent_events.append(f"Player: {player_action}")
        context.recent_events.append(f"AI: {ai_response}")
        
        # Keep only last 10 events for context
        if len(context.recent_events) > 10:
            context.recent_events = context.recent_events[-10:]
        
        # Update last narrative
        context.last_narrative = ai_response
        
        # Update conversation context
        context.conversation_context = self._build_conversation_context(context)
        
        # Save to database
        self._save_context_to_db(context)
        if adventure:
            adventure.last_updated = datetime.now()
            self._save_adventure_to_db(adventure)
        
        # Save chat to database
        save_chat(
            player_id=context.character_id,
            message=player_action,
            response=ai_response,
            session_id=session_id
        )
        
        # Save action to database
        save_action(
            player_id=context.character_id,
            action=player_action,
            outcome=ai_response,
            session_id=session_id
        )
    
    def get_story_summary(self, session_id: str) -> str:
        """
        Generates a story summary for the current session
        
        Args:
            session_id: Session identifier
            
        Returns:
            Story summary string
        """
        if session_id not in self.story_contexts:
            return "No active story session found."
        
        context = self.story_contexts[session_id]
        adventure = self.active_sessions.get(session_id)
        
        # If we have recent events, show the actual story content
        if context.recent_events:
            # Take the last few events to show recent story
            recent_events = context.recent_events[-4:]  # Last 2 exchanges (4 events)
            
            story_lines = []
            for i in range(0, len(recent_events), 2):
                if i + 1 < len(recent_events):
                    player_action = recent_events[i].replace("Player: ", "")
                    ai_response = recent_events[i + 1].replace("AI: ", "")
                    # Truncate long responses
                    if len(ai_response) > 100:
                        ai_response = ai_response[:100] + "..."
                    story_lines.append(f"Player: {player_action}")
                    story_lines.append(f"GM: {ai_response}")
                else:
                    player_action = recent_events[i].replace("Player: ", "")
                    story_lines.append(f"Player: {player_action}")
            
            story_content = " | ".join(story_lines)
            
            # Add location and context
            summary = f"📍 {context.current_location} | {story_content}"
            
            # If it's too long, truncate it
            if len(summary) > 200:
                summary = summary[:200] + "..."
            
            return summary
        else:
            # Fallback to metadata if no events
            summary_parts = [
                f"Adventure: {adventure.adventure_name if adventure else 'Unknown'}",
                f"Current Location: {context.current_location}",
                f"Status: Ready to begin"
            ]
            return " | ".join(summary_parts)
    
    def generate_continuity_prompt(self, session_id: str, player_input: str) -> str:
        """
        Generates a prompt that includes story continuity context
        
        Args:
            session_id: Session identifier
            player_input: Current player input
            
        Returns:
            Enhanced prompt with continuity context
        """
        if session_id not in self.story_contexts:
            return player_input
        
        context = self.story_contexts[session_id]
        adventure = self.active_sessions.get(session_id)
        
        # Build continuity context
        continuity_parts = [
            f"You are continuing an ongoing D&D adventure called '{adventure.adventure_name if adventure else 'Unknown'}'.",
            f"Current location: {context.current_location}",
            f"Story mood: {context.story_mood}",
            f"Time: {context.time_of_day}, Weather: {context.weather}",
            f"Active NPCs: {', '.join(context.active_npcs) if context.active_npcs else 'None'}",
            f"Current quest: {context.current_quest if context.current_quest else 'None'}",
            "",
            "Recent story context:",
            context.conversation_context,
            "",
            f"Player action: {player_input}",
            "",
            "Continue the story naturally, maintaining consistency with previous events:"
        ]
        
        return "\n".join(continuity_parts)
    
    def _build_conversation_context(self, context: StoryContext) -> str:
        """Builds conversation context from recent events"""
        if not context.recent_events:
            return "This is the beginning of the adventure."
        
        # Take last 6 events (3 exchanges)
        recent = context.recent_events[-6:] if len(context.recent_events) >= 6 else context.recent_events
        
        context_lines = []
        for i in range(0, len(recent), 2):
            if i + 1 < len(recent):
                context_lines.append(f"Player: {recent[i]}")
                context_lines.append(f"GM: {recent[i+1]}")
            else:
                context_lines.append(f"Player: {recent[i]}")
        
        return "\n".join(context_lines)
    
    def _save_adventure_to_db(self, adventure: AdventureSession) -> None:
        """Saves adventure session to database"""
        try:
            conn = self.memory_handler._get_connection()
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO adventure_sessions 
                    (session_id, character_id, adventure_name, current_location, 
                     story_summary, active_quests, npc_relationships, inventory_state, 
                     character_state, created_at, last_updated, is_active)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (session_id) DO UPDATE SET
                        current_location = EXCLUDED.current_location,
                        story_summary = EXCLUDED.story_summary,
                        active_quests = EXCLUDED.active_quests,
                        npc_relationships = EXCLUDED.npc_relationships,
                        inventory_state = EXCLUDED.inventory_state,
                        character_state = EXCLUDED.character_state,
                        last_updated = EXCLUDED.last_updated,
                        is_active = EXCLUDED.is_active
                """, (
                    adventure.session_id, adventure.character_id, adventure.adventure_name,
                    adventure.current_location, adventure.story_summary,
                    json.dumps(adventure.active_quests), json.dumps(adventure.npc_relationships),
                    json.dumps(adventure.inventory_state), json.dumps(adventure.character_state),
                    adventure.created_at, adventure.last_updated, adventure.is_active
                ))
                conn.commit()
        except Exception as e:
            logger.error(f"Error saving adventure to DB: {e}")
            conn.rollback()
        finally:
            self.memory_handler._return_connection(conn)
    
    def _load_adventure_from_db(self, session_id: str) -> Optional[AdventureSession]:
        """Loads adventure session from database"""
        try:
            conn = self.memory_handler._get_connection()
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT session_id, character_id, adventure_name, current_location,
                           story_summary, active_quests, npc_relationships, inventory_state,
                           character_state, created_at, last_updated, is_active
                    FROM adventure_sessions 
                    WHERE session_id = %s
                """, (session_id,))
                
                row = cursor.fetchone()
                if row:
                    return AdventureSession(
                        session_id=row[0],
                        character_id=row[1],
                        adventure_name=row[2],
                        current_location=row[3],
                        story_summary=row[4],
                        active_quests=json.loads(row[5]) if row[5] else [],
                        npc_relationships=json.loads(row[6]) if row[6] else {},
                        inventory_state=json.loads(row[7]) if row[7] else {},
                        character_state=json.loads(row[8]) if row[8] else {},
                        created_at=row[9],
                        last_updated=row[10],
                        is_active=row[11]
                    )
        except Exception as e:
            logger.error(f"Error loading adventure from DB: {e}")
        finally:
            self.memory_handler._return_connection(conn)
        
        return None
    
    def _save_context_to_db(self, context: StoryContext) -> None:
        """Saves story context to database"""
        try:
            conn = self.memory_handler._get_connection()
            with conn.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO story_contexts 
                    (session_id, character_id, current_location, recent_events,
                     active_npcs, current_quest, story_mood, time_of_day, weather,
                     last_narrative, conversation_context, updated_at)
                    VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
                    ON CONFLICT (session_id) DO UPDATE SET
                        current_location = EXCLUDED.current_location,
                        recent_events = EXCLUDED.recent_events,
                        active_npcs = EXCLUDED.active_npcs,
                        current_quest = EXCLUDED.current_quest,
                        story_mood = EXCLUDED.story_mood,
                        time_of_day = EXCLUDED.time_of_day,
                        weather = EXCLUDED.weather,
                        last_narrative = EXCLUDED.last_narrative,
                        conversation_context = EXCLUDED.conversation_context,
                        updated_at = EXCLUDED.updated_at
                """, (
                    context.session_id, context.character_id, context.current_location,
                    json.dumps(context.recent_events), json.dumps(context.active_npcs),
                    context.current_quest, context.story_mood, context.time_of_day,
                    context.weather, context.last_narrative, context.conversation_context,
                    datetime.now()
                ))
                conn.commit()
        except Exception as e:
            logger.error(f"Error saving context to DB: {e}")
            conn.rollback()
        finally:
            self.memory_handler._return_connection(conn)
    
    def _load_context_from_db(self, session_id: str) -> StoryContext:
        """Loads story context from database"""
        try:
            conn = self.memory_handler._get_connection()
            with conn.cursor() as cursor:
                cursor.execute("""
                    SELECT session_id, character_id, current_location, recent_events,
                           active_npcs, current_quest, story_mood, time_of_day, weather,
                           last_narrative, conversation_context
                    FROM story_contexts 
                    WHERE session_id = %s
                """, (session_id,))
                
                row = cursor.fetchone()
                if row:
                    # Handle JSON parsing more safely
                    recent_events = []
                    active_npcs = []
                    
                    try:
                        if row[3]:
                            recent_events = json.loads(row[3]) if isinstance(row[3], str) else row[3]
                    except (json.JSONDecodeError, TypeError):
                        recent_events = []
                    
                    try:
                        if row[4]:
                            active_npcs = json.loads(row[4]) if isinstance(row[4], str) else row[4]
                    except (json.JSONDecodeError, TypeError):
                        active_npcs = []
                    
                    return StoryContext(
                        session_id=row[0],
                        character_id=row[1],
                        current_location=row[2],
                        recent_events=recent_events,
                        active_npcs=active_npcs,
                        current_quest=row[5],
                        story_mood=row[6],
                        time_of_day=row[7],
                        weather=row[8],
                        last_narrative=row[9],
                        conversation_context=row[10]
                    )
        except Exception as e:
            logger.error(f"Error loading context from DB: {e}")
        finally:
            self.memory_handler._return_connection(conn)
        
        # Return default context if not found
        return StoryContext(
            session_id=session_id,
            character_id="unknown",
            current_location="unknown",
            recent_events=[],
            active_npcs=[],
            current_quest=None,
            story_mood="neutral",
            time_of_day="day",
            weather="clear",
            last_narrative="",
            conversation_context=""
        )
    
    def save_current_context(self, session_id: str) -> bool:
        """
        Saves the current story context to database
        
        Args:
            session_id: ID of the session to save
            
        Returns:
            bool: True if save was successful, False otherwise
        """
        try:
            logger.info(f"Saving current context for session: {session_id}")
            
            if session_id in self.story_contexts:
                context = self.story_contexts[session_id]
                self._save_context_to_db(context)
                logger.info(f"Successfully saved context for session: {session_id}")
                return True
            else:
                logger.warning(f"Session {session_id} not found in contexts")
                return False
                
        except Exception as e:
            logger.error(f"Error saving context for session {session_id}: {e}", exc_info=True)
            return False

    def delete_adventure(self, session_id: str) -> bool:
        """
        Deletes an adventure session and all associated data
        
        Args:
            session_id: ID of the session to delete
            
        Returns:
            bool: True if deletion was successful, False otherwise
        """
        try:
            logger.info(f"Deleting adventure session: {session_id}")
            
            # Remove from active sessions
            if session_id in self.active_sessions:
                del self.active_sessions[session_id]
            
            # Remove from story contexts
            if session_id in self.story_contexts:
                del self.story_contexts[session_id]
            
            # Delete from database
            conn = self.memory_handler._get_connection()
            with conn.cursor() as cursor:
                # Delete story context
                cursor.execute("DELETE FROM story_contexts WHERE session_id = %s", (session_id,))
                
                # Delete adventure session
                cursor.execute("DELETE FROM adventure_sessions WHERE session_id = %s", (session_id,))
                
                # Delete chat history
                cursor.execute("DELETE FROM chat_history WHERE session_id = %s", (session_id,))
                
                # Delete player actions
                cursor.execute("DELETE FROM player_actions WHERE session_id = %s", (session_id,))
                
                # Delete narratives
                cursor.execute("DELETE FROM narratives WHERE session_id = %s", (session_id,))
                
                # Delete character status
                cursor.execute("DELETE FROM character_status WHERE session_id = %s", (session_id,))
                
                conn.commit()
                logger.info(f"Successfully deleted adventure session: {session_id}")
                return True
                
        except Exception as e:
            logger.error(f"Error deleting adventure session {session_id}: {e}", exc_info=True)
            if 'conn' in locals():
                conn.rollback()
            return False
        finally:
            if 'conn' in locals():
                self.memory_handler._return_connection(conn)
