# 🎲 Story Continuity System - RPGIA

## 📖 Overview

The Story Continuity System solves the two main issues you identified:

1. **Story Continuity**: Each message now maintains context from previous interactions
2. **Response Truncation**: Fixed token limits and improved response generation

## 🔧 What's New

### ✅ Story Continuity Features
- **Adventure Sessions**: Create and manage persistent adventure sessions
- **Story Context**: Maintain conversation history and story state
- **Database Persistence**: All story data saved in PostgreSQL
- **Session Management**: Continue adventures across app restarts

### ✅ Enhanced Response Generation
- **Longer Context Windows**: Increased from 2048 to 4096 tokens
- **Better Prompts**: Context-aware prompts for consistent storytelling
- **Streaming Responses**: Real-time text generation for better UX
- **No More Truncation**: Fixed token limits and response handling

## 🚀 Quick Start

### 1. Setup Database Tables
```bash
python setup_story_tables.py
```

### 2. Start the Application
```bash
python src/ui/main_app.py
```

### 3. Create Your First Adventure
1. The app will show the Adventure Selection screen
2. Enter an adventure name (e.g., "The Lost Artifact")
3. Choose a starting location (default: "taverna")
4. Click "Create Adventure"

### 4. Start Playing
- Type your actions in the chat
- The AI will remember previous interactions
- Story context is maintained throughout the session

## 🏗️ Architecture

### Core Components

#### 1. Story Manager (`src/memory/story_manager.py`)
```python
from memory.story_manager import StoryManager

# Create story manager
story_manager = StoryManager()

# Create new adventure
session_id = story_manager.create_new_adventure(
    character_id="player_001",
    adventure_name="The Lost Artifact",
    starting_location="taverna"
)

# Update story context
story_manager.update_story_context(
    session_id=session_id,
    player_action="I enter the tavern",
    ai_response="You find yourself in a cozy tavern..."
)
```

#### 2. Enhanced Ollama Integration (`src/ollama_enhanced.py`)
```python
from ollama_enhanced import EnhancedRPGIAContentManager

# Initialize enhanced content manager
content_manager = EnhancedRPGIAContentManager()
content_manager.initialize()

# Set story manager for continuity
content_manager.set_story_manager(story_manager)

# Generate narrative with context
response = content_manager.create_narrative(
    player_action="I ask about rumors",
    session_id=session_id
)
```

#### 3. Adventure Selection UI (`src/ui/adventure_screen.py`)
- Create new adventures
- Continue existing adventures
- View adventure history
- Manage multiple characters

## 📊 Database Schema

### Adventure Sessions Table
```sql
CREATE TABLE adventure_sessions (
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
```

### Story Contexts Table
```sql
CREATE TABLE story_contexts (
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
```

## 🎯 How It Works

### Story Continuity Flow

1. **Player Action**: User types an action
2. **Context Retrieval**: System loads story context from database
3. **Enhanced Prompt**: Creates context-aware prompt with history
4. **AI Generation**: Ollama generates response with full context
5. **Context Update**: New interaction saved to database
6. **UI Update**: Response displayed with streaming

### Example Context-Aware Prompt
```
You are continuing an ongoing D&D adventure called 'The Lost Artifact'.
Current location: taverna
Story mood: neutral
Time: day, Weather: clear
Active NPCs: Gareth, Innkeeper
Current quest: Find the lost artifact

Recent story context:
Player: I enter the tavern
GM: You find yourself in a cozy tavern filled with the warm glow of candlelight.
Player: I ask about rumors
GM: Gareth leans in close and whispers about ancient ruins...

Current player action: I want to know more about the artifact

Continue the story naturally, maintaining consistency with previous events:
```

## 🔧 Configuration

### Environment Variables
```bash
# Database Configuration
DB_HOST=localhost
DB_NAME=rpgia_db
DB_USER=rpgia_user
DB_PASSWORD=rpgia_password
DB_PORT=5432

# Ollama Configuration
OLLAMA_URL=http://localhost:11434
OLLAMA_MODEL=llama2:13b
```

### Model Settings
```python
# Enhanced generation settings
payload = {
    "model": "llama2:13b",
    "prompt": enhanced_prompt,
    "stream": False,
    "options": {
        "num_predict": 1000,      # Increased token limit
        "temperature": 0.8,
        "top_k": 40,
        "top_p": 0.9,
        "repeat_penalty": 1.1,
        "num_ctx": 4096,          # Increased context window
        "num_thread": 8,          # Better performance
    }
}
```

## 🎮 Usage Examples

### Creating a New Adventure
```python
# In the UI
1. Click "Aventuras (F4)" button
2. Enter adventure name: "The Dragon's Lair"
3. Enter starting location: "village"
4. Click "Create Adventure"
```

### Continuing an Adventure
```python
# In the UI
1. Click "Aventuras (F4)" button
2. Select existing adventure from table
3. Click "Continue Selected"
4. Resume playing with full context
```

### Chat with Continuity
```
Player: I enter the tavern
AI: You find yourself in a cozy tavern filled with the warm glow of candlelight...

Player: I ask about rumors
AI: Gareth, the local storyteller, leans in close and whispers about ancient ruins...

Player: Tell me more about the ruins
AI: Gareth's eyes light up as he describes the crumbling stone walls and mysterious symbols...
```

## 🐛 Troubleshooting

### Common Issues

#### 1. Database Connection Errors
```bash
# Check PostgreSQL is running
sudo systemctl status postgresql

# Verify database exists
psql -U rpgia_user -d rpgia_db -c "\dt"
```

#### 2. Ollama Not Responding
```bash
# Check Ollama is running
curl http://localhost:11434/api/tags

# Verify model is available
ollama list
```

#### 3. Story Context Not Loading
```python
# Check story manager initialization
from memory.story_manager import StoryManager
story_manager = StoryManager()

# Test database connection
adventures = story_manager.get_available_adventures("test_character")
print(f"Found {len(adventures)} adventures")
```

### Debug Mode
```python
import logging
logging.basicConfig(level=logging.DEBUG)

# Run with debug output
python src/ui/main_app.py
```

## 📈 Performance Improvements

### Before (Issues)
- ❌ Each message was a new conversation
- ❌ Responses truncated at 200 tokens
- ❌ No story memory
- ❌ Context lost on restart

### After (Solutions)
- ✅ Continuous story progression
- ✅ Full responses up to 1000 tokens
- ✅ Persistent story memory
- ✅ Context preserved across sessions

## 🔮 Future Enhancements

### Planned Features
- **Quest System**: Track and manage quests
- **NPC Relationships**: Dynamic NPC interactions
- **World State**: Persistent world changes
- **Multiple Characters**: Switch between characters
- **Export/Import**: Save adventures to files

### Technical Improvements
- **Caching**: Redis for faster context retrieval
- **Compression**: Optimize database storage
- **Analytics**: Track story progression metrics
- **Backup**: Automated adventure backups

## 📚 API Reference

### StoryManager Methods
```python
# Core methods
create_new_adventure(character_id, adventure_name, starting_location)
load_existing_adventure(session_id)
get_available_adventures(character_id)
update_story_context(session_id, player_action, ai_response)
get_story_summary(session_id)
generate_continuity_prompt(session_id, player_input)
```

### EnhancedRPGIAContentManager Methods
```python
# Content generation
create_narrative(player_action, session_id)
create_narrative_streaming(player_action, session_id)
generate_suggestions(session_id)
```

## 🎉 Success Metrics

### Story Continuity
- ✅ Conversations maintain context
- ✅ Characters remember previous interactions
- ✅ Story progresses naturally
- ✅ No more "new chat" feeling

### Response Quality
- ✅ Complete responses (no truncation)
- ✅ Context-aware content
- ✅ Consistent character voices
- ✅ Engaging narrative flow

---

**🎲 Ready to start your continuous adventure? Run `python setup_story_tables.py` and begin your journey!**
