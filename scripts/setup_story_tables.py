#!/usr/bin/env python3
"""
Setup script for Story Management System Tables
Creates the necessary database tables for story continuity and adventure persistence
"""

import os
import sys
import logging
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent / "src"))

from memory.db_handler import MemoryHandler
from dotenv import load_dotenv

# Load environment variables
load_dotenv('config.env')

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def setup_story_tables():
    """Create the story management system tables"""
    
    # SQL for creating story management tables
    story_tables_sql = """
    -- Story Management System Tables for RPGIA
    -- These tables handle story continuity and session persistence

    -- Table for adventure sessions
    CREATE TABLE IF NOT EXISTS adventure_sessions (
        session_id VARCHAR(50) PRIMARY KEY,
        character_id VARCHAR(50) NOT NULL,
        adventure_name VARCHAR(100) NOT NULL,
        current_location VARCHAR(100) NOT NULL,
        story_summary TEXT,
        active_quests JSONB DEFAULT '[]',
        npc_relationships JSONB DEFAULT '{}',
        inventory_state JSONB DEFAULT '{}',
        character_state JSONB DEFAULT '{}',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        is_active BOOLEAN DEFAULT TRUE
    );

    -- Table for story contexts
    CREATE TABLE IF NOT EXISTS story_contexts (
        session_id VARCHAR(50) PRIMARY KEY,
        character_id VARCHAR(50) NOT NULL,
        current_location VARCHAR(100) NOT NULL,
        recent_events JSONB DEFAULT '[]',
        active_npcs JSONB DEFAULT '[]',
        current_quest VARCHAR(100),
        story_mood VARCHAR(50) DEFAULT 'neutral',
        time_of_day VARCHAR(20) DEFAULT 'day',
        weather VARCHAR(50) DEFAULT 'clear',
        last_narrative TEXT,
        conversation_context TEXT,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Indexes for better performance
    CREATE INDEX IF NOT EXISTS idx_adventure_sessions_character_id ON adventure_sessions(character_id);
    CREATE INDEX IF NOT EXISTS idx_adventure_sessions_active ON adventure_sessions(is_active);
    CREATE INDEX IF NOT EXISTS idx_adventure_sessions_updated ON adventure_sessions(last_updated);
    CREATE INDEX IF NOT EXISTS idx_story_contexts_character_id ON story_contexts(character_id);
    """
    
    try:
        # Initialize memory handler
        memory_handler = MemoryHandler()
        
        # Get database connection
        conn = memory_handler._get_connection()
        
        with conn.cursor() as cursor:
            # Execute the SQL to create tables
            cursor.execute(story_tables_sql)
            conn.commit()
            
            logger.info("✅ Story management tables created successfully")
            
            # Verify tables were created
            cursor.execute("""
                SELECT table_name 
                FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name IN ('adventure_sessions', 'story_contexts')
                ORDER BY table_name
            """)
            
            tables = cursor.fetchall()
            if tables:
                logger.info("✅ Verified tables exist:")
                for table in tables:
                    logger.info(f"   - {table[0]}")
            else:
                logger.warning("⚠️ No story tables found after creation")
                
    except Exception as e:
        logger.error(f"❌ Error creating story tables: {e}")
        return False
    finally:
        if 'conn' in locals():
            memory_handler._return_connection(conn)
    
    return True

def test_story_manager():
    """Test the story manager functionality"""
    try:
        from memory.story_manager import StoryManager
        
        # Initialize story manager
        story_manager = StoryManager()
        logger.info("✅ Story Manager initialized successfully")
        
        # Test creating a new adventure
        test_character_id = "test_character_001"
        test_adventure_name = "Test Adventure"
        
        session_id = story_manager.create_new_adventure(
            character_id=test_character_id,
            adventure_name=test_adventure_name,
            starting_location="taverna"
        )
        
        logger.info(f"✅ Created test adventure: {session_id}")
        
        # Test loading the adventure
        adventure = story_manager.load_existing_adventure(session_id)
        if adventure:
            logger.info(f"✅ Loaded adventure: {adventure.adventure_name}")
        else:
            logger.error("❌ Failed to load adventure")
            return False
        
        # Test getting available adventures
        adventures = story_manager.get_available_adventures(test_character_id)
        logger.info(f"✅ Found {len(adventures)} adventures for character")
        
        # Test updating story context
        story_manager.update_story_context(
            session_id=session_id,
            player_action="I enter the tavern",
            ai_response="You find yourself in a cozy tavern filled with the warm glow of candlelight."
        )
        
        logger.info("✅ Updated story context successfully")
        
        # Test getting story summary
        summary = story_manager.get_story_summary(session_id)
        logger.info(f"✅ Story summary: {summary}")
        
        return True
        
    except Exception as e:
        logger.error(f"❌ Error testing story manager: {e}")
        return False

def main():
    """Main setup function"""
    print("🚀 Setting up Story Management System")
    print("=" * 50)
    
    # Step 1: Create tables
    print("\n📋 Step 1: Creating database tables...")
    if setup_story_tables():
        print("✅ Database tables created successfully")
    else:
        print("❌ Failed to create database tables")
        return False
    
    # Step 2: Test story manager
    print("\n🧪 Step 2: Testing story manager...")
    if test_story_manager():
        print("✅ Story manager tested successfully")
    else:
        print("❌ Story manager test failed")
        return False
    
    print("\n🎉 Story Management System setup completed successfully!")
    print("\n📝 Next steps:")
    print("   1. Start the RPGIA application")
    print("   2. Create a new adventure or continue an existing one")
    print("   3. Enjoy continuous story progression!")
    
    return True

if __name__ == "__main__":
    success = main()
    sys.exit(0 if success else 1)
