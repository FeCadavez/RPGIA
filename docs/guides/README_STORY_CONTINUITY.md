# 🎲 RPGIA - Solo RPG System with Story Continuity

## 🚀 Quick Start

### Option 1: Simple Start (Recommended)
```bash
# Just double-click or run:
start_rpgia.bat
```

### Option 2: Manual Setup
```bash
# 1. Setup database tables
python setup_story_tables.py

# 2. Test the system
.\test_system.bat

# 3. Start the application
python src/ui/main_app.py
```

## 🆕 What's New - Story Continuity System

### ✅ **Problem 1: Story Continuity** - SOLVED
- **Before**: Each message was a new conversation
- **After**: Continuous story progression with context memory

### ✅ **Problem 2: Response Truncation** - SOLVED  
- **Before**: Responses cut off at 200 tokens
- **After**: Full responses up to 1000 tokens

## 🎮 How to Use

### 1. **Start the Application**
```bash
start_rpgia.bat
```

### 2. **Create Your First Adventure**
1. The app will show the Adventure Selection screen
2. Enter an adventure name (e.g., "The Lost Artifact")
3. Choose a starting location (default: "taverna")
4. Click "Create Adventure"

### 3. **Start Playing**
- Type your actions in the chat
- The AI will remember previous interactions
- Story context is maintained throughout the session

### 4. **Continue Later**
- Close the app and restart
- Click "Aventuras (F4)" to see your saved adventures
- Select and continue any previous adventure

## 🎯 Example Story Flow

```
Player: I enter the tavern
AI: You find yourself in a cozy tavern filled with the warm glow of candlelight...

Player: I ask about rumors
AI: Gareth, the local storyteller, leans in close and whispers about ancient ruins...

Player: Tell me more about the ruins
AI: Gareth's eyes light up as he describes the crumbling stone walls and mysterious symbols...
```

Notice how the AI remembers Gareth and the ruins from previous interactions!

## 🔧 System Requirements

### Software
- Python 3.8+
- PostgreSQL database
- Ollama with Llama2 model

### Dependencies
- textual (UI framework)
- psycopg2 (PostgreSQL)
- requests (Ollama API)
- rich (Terminal formatting)

## 📁 File Structure

```
RPGIA/
├── start_rpgia.bat          # Main startup script
├── test_system.bat          # System test script
├── setup_story_tables.py    # Database setup
├── src/
│   ├── ui/
│   │   ├── main_app.py      # Main application
│   │   ├── screens.py       # UI screens
│   │   ├── widgets.py       # UI components
│   │   └── adventure_screen.py # Adventure management
│   ├── memory/
│   │   ├── story_manager.py # Story continuity
│   │   └── db_handler.py    # Database operations
│   └── ollama_enhanced.py   # Enhanced AI generation
└── database/
    └── story_tables.sql     # Database schema
```

## 🎮 Controls

- **F1**: Main Screen
- **F2**: Combat Screen
- **F3**: Inventory Screen  
- **F4**: Adventure Management
- **Ctrl+Q**: Exit

## 🔧 Troubleshooting

### Common Issues

#### 1. **Database Connection Error**
```bash
# Check PostgreSQL is running
# Verify config.env has correct database settings
```

#### 2. **Ollama Not Responding**
```bash
# Check Ollama is running
curl http://localhost:11434/api/tags
```

#### 3. **Import Errors**
```bash
# Install dependencies
pip install -r requirements.txt
```

### Test Your System
```bash
.\test_system.bat
```

## 📊 Database Schema

The system uses PostgreSQL with these new tables:

### `adventure_sessions`
- Stores adventure metadata
- Session IDs, character info, locations
- JSONB fields for flexible data

### `story_contexts`  
- Stores conversation history
- Recent events, NPCs, quests
- Context for AI continuity

## 🎯 Key Features

### ✅ **Story Continuity**
- Persistent adventure sessions
- Context-aware AI responses
- Conversation history tracking

### ✅ **Enhanced Responses**
- No more truncated responses
- Longer context windows (4096 tokens)
- Streaming text generation

### ✅ **Adventure Management**
- Create new adventures
- Continue existing ones
- Multiple characters support

### ✅ **Database Persistence**
- All story data saved
- Cross-session continuity
- Backup and restore capability

## 🔮 Future Enhancements

- Quest system with objectives
- NPC relationship tracking
- World state persistence
- Export/import adventures
- Multiple character support

## 📚 Documentation

- `STORY_CONTINUITY_GUIDE.md` - Detailed technical guide
- `GUIA_USO.md` - Usage guide in Portuguese
- `SOLUCAO_COMPLETA.md` - Complete solution overview

## 🎉 Success Metrics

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

---

**🎲 Ready to start your continuous adventure? Run `start_rpgia.bat` and begin your journey!**
