"""
Ollama Integration for RPGIA

This module provides integration with Ollama for RPG content generation.
"""

import requests
import json
import time
from typing import Dict, List, Optional, Any
import logging

logger = logging.getLogger(__name__)


class OllamaRPGGenerator:
    """RPG content generator using Ollama with Llama2."""
    
    def __init__(self, model_name: str = "llama2:13b", base_url: str = "http://localhost:11434"):
        self.model_name = model_name
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        
    def test_connection(self) -> bool:
        """Test if Ollama is running and model is available."""
        try:
            response = requests.get(f"{self.api_url}/tags")
            if response.status_code == 200:
                models = response.json().get("models", [])
                for model in models:
                    if self.model_name in model.get("name", ""):
                        logger.info(f"✅ Model {self.model_name} is available")
                        return True
                logger.error(f"❌ Model {self.model_name} not found")
                return False
            else:
                logger.error(f"❌ Ollama API not responding: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ Error connecting to Ollama: {e}")
            return False
    
    def generate_rpg_content(self, prompt: str, max_tokens: int = 1000, temperature: float = 0.8) -> Optional[str]:
        """Generate RPG content using Ollama."""
        try:
            # Use direct prompt like Ollama app
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                    "top_k": 40,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                }
            }
            
            # Use session for connection pooling
            if not hasattr(self, '_session'):
                import requests
                self._session = requests.Session()
            
            response = self._session.post(
                f"{self.api_url}/generate", 
                json=payload,
                timeout=60,  # 1 minute timeout
            )
            
            if response.status_code == 200:
                return response.json().get("response", "")
            else:
                return None
                
        except Exception as e:
            logger.error(f"❌ Error generating content: {e}")
            return None
    
    def generate_combat_rule(self, description: str = "") -> Optional[str]:
        """Generate a combat rule for D&D 5e."""
        prompt = f"Create a detailed combat rule for D&D 5e{': ' + description if description else ''}"
        return self.generate_rpg_content(prompt, max_tokens=400)
    
    def generate_npc_stats(self, npc_type: str = "warrior", level: int = 1) -> Optional[str]:
        """Generate NPC stat block."""
        prompt = f"Create a detailed NPC stat block for a {npc_type} (level {level}) in D&D 5e format"
        return self.generate_rpg_content(prompt, max_tokens=500)
    
    def generate_spell_description(self, spell_name: str = "fireball", level: int = 3) -> Optional[str]:
        """Generate spell description."""
        prompt = f"Create a detailed spell description for {spell_name} (level {level}) in D&D 5e format"
        return self.generate_rpg_content(prompt, max_tokens=400)
    
    def generate_monster_stats(self, monster_type: str = "dragon") -> Optional[str]:
        """Generate monster stat block."""
        prompt = f"Create a detailed monster stat block for a {monster_type} in D&D 5e format"
        return self.generate_rpg_content(prompt, max_tokens=600)
    
    def generate_quest_hook(self, setting: str = "fantasy village") -> Optional[str]:
        """Generate quest hook."""
        prompt = f"Create an engaging quest hook for an adventure in a {setting}"
        return self.generate_rpg_content(prompt, max_tokens=300)
    
    def generate_location_description(self, location_type: str = "tavern") -> Optional[str]:
        """Generate location description."""
        prompt = f"Create a vivid description of a fantasy {location_type}"
        return self.generate_rpg_content(prompt, max_tokens=400)
    
    def generate_magic_item(self, item_type: str = "sword") -> Optional[str]:
        """Generate magic item description."""
        prompt = f"Create a detailed magic {item_type} description with stats and lore"
        return self.generate_rpg_content(prompt, max_tokens=500)
    
    def generate_comprehensive_rpg_context(self, theme: str = "fantasy", setting: str = "medieval kingdom") -> Optional[str]:
        """Generate comprehensive RPG context with full world details."""
        prompt = f"""
        Create a comprehensive RPG context for a {theme} adventure set in {setting}. 
        
        Include:
        1. A detailed world description with history and lore
        2. Current situation and main conflict/threat
        3. Starting location with vivid descriptions
        4. Key NPCs and organizations
        5. Multiple quest options and directions
        6. Atmosphere and mood details
        7. Hooks for player engagement
        
        Make it engaging, detailed, and provide multiple paths for players to explore.
        Format it like a professional RPG module introduction.
        """
        return self.generate_rpg_content(prompt, max_tokens=8000, temperature=0.8)  # Reduced from 16k to 8k for speed
    
    def generate_quick_rpg_content(self, prompt: str, max_tokens: int = 300, temperature: float = 0.7) -> Optional[str]:
        """Generate quick RPG content for faster responses."""
        try:
            # Use direct prompt like Ollama app - no extra context
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens,
                    "top_k": 40,  # Default Llama2 values
                    "top_p": 0.9,  # Default Llama2 values
                    "repeat_penalty": 1.1,  # Default Llama2 values
                }
            }
            
            # Use session for connection pooling
            if not hasattr(self, '_session'):
                import requests
                self._session = requests.Session()
            
            response = self._session.post(
                f"{self.api_url}/generate", 
                json=payload,
                timeout=30,  # Shorter timeout like Ollama app
            )
            
            if response.status_code == 200:
                return response.json().get("response", "")
            else:
                return None
                
        except Exception as e:
            logger.error(f"❌ Error in quick generation: {e}")
            return None


class RPGIAContentManager:
    """Content manager for RPGIA using Ollama."""
    
    def __init__(self):
        self.generator = OllamaRPGGenerator()
        
    def initialize(self) -> bool:
        """Initialize the content manager."""
        if not self.generator.test_connection():
            logger.error("Failed to connect to Ollama")
            return False
        logger.info("✅ RPGIA Content Manager initialized with Ollama")
        return True
    
    def create_adventure_hook(self, theme: str = "mystery", setting: str = "fantasy") -> Optional[str]:
        """Create an adventure hook."""
        prompt = f"Create an engaging adventure hook with a {theme} theme in a {setting} setting"
        return self.generator.generate_quick_rpg_content(prompt, max_tokens=300)
    
    def create_npc(self, role: str = "merchant", personality: str = "friendly") -> Optional[str]:
        """Create an NPC with stats and description."""
        prompt = f"Create a {personality} {role} NPC with stats and background"
        return self.generator.generate_quick_rpg_content(prompt, max_tokens=400)
    
    def create_encounter(self, difficulty: str = "medium", environment: str = "forest") -> Optional[str]:
        """Create a combat encounter."""
        prompt = f"Create a {difficulty} difficulty combat encounter in a {environment} environment"
        return self.generator.generate_quick_rpg_content(prompt, max_tokens=400)
    
    def create_puzzle(self, theme: str = "ancient ruins") -> Optional[str]:
        """Create a puzzle or riddle."""
        prompt = f"Create an interesting puzzle or riddle themed around {theme}"
        return self.generator.generate_quick_rpg_content(prompt, max_tokens=300)
    
    def create_treasure(self, rarity: str = "uncommon") -> Optional[str]:
        """Create treasure or loot."""
        prompt = f"Create {rarity} treasure or loot with descriptions and values"
        return self.generator.generate_quick_rpg_content(prompt, max_tokens=400)
    
    def create_location_description(self, location_type: str = "tavern") -> Optional[str]:
        """Create location description."""
        return self.generator.generate_quick_rpg_content(
            f"Create a vivid description of a fantasy {location_type}", 
            max_tokens=300
        )
    
    def create_magic_item(self, item_type: str = "sword") -> Optional[str]:
        """Create magic item description."""
        return self.generator.generate_quick_rpg_content(
            f"Create a detailed magic {item_type} description with stats and lore", 
            max_tokens=400
        )
    
    def create_comprehensive_context(self, theme: str = "fantasy", setting: str = "medieval kingdom") -> Optional[str]:
        """Create comprehensive RPG context with full world details."""
        return self.generator.generate_comprehensive_rpg_context(theme, setting)


# Convenience functions for easy integration
def get_rpg_generator() -> OllamaRPGGenerator:
    """Get a configured RPG generator."""
    return OllamaRPGGenerator()


def get_content_manager() -> RPGIAContentManager:
    """Get a configured content manager."""
    return RPGIAContentManager()


def quick_generate(prompt: str) -> Optional[str]:
    """Quick generation function for simple prompts."""
    generator = get_rpg_generator()
    if generator.test_connection():
        return generator.generate_rpg_content(prompt)
    return None
