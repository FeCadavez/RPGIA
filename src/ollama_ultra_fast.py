#!/usr/bin/env python3
"""
Ultra-Fast Ollama Integration

This module provides the fastest possible Ollama integration by matching
exactly what the native Ollama app does.
"""

import requests
import logging
from typing import Optional
import time

logger = logging.getLogger(__name__)

class UltraFastOllamaGenerator:
    """Ultra-fast Ollama content generator that matches native app performance."""
    
    def __init__(self, model_name: str = "llama2:13b"):
        self.model_name = model_name
        self.api_url = "http://localhost:11434"
        self._session = None
        
    def initialize(self) -> bool:
        """Initialize the generator."""
        try:
            # Test connection
            response = requests.get(f"{self.api_url}/api/tags", timeout=5)
            if response.status_code == 200:
                logger.info("✅ Ultra-fast Ollama connection established")
                return True
            else:
                logger.error("❌ Failed to connect to Ollama")
                return False
        except Exception as e:
            logger.error(f"❌ Ollama not available: {e}")
            return False
    
    def _get_session(self):
        """Get or create requests session for connection pooling."""
        if self._session is None:
            self._session = requests.Session()
            # Optimize session for speed
            self._session.headers.update({
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            })
        return self._session
    
    def generate(self, prompt: str, max_tokens: int = 200) -> Optional[str]:
        """
        Generate content using the exact same approach as Ollama app.
        
        This method uses:
        - Direct prompts (no extra context)
        - Default Llama2 parameters
        - Connection pooling
        - Minimal overhead
        """
        try:
            # Use exact same payload as Ollama app
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": 0.8,
                    "top_k": 40,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                }
            }
            
            session = self._get_session()
            
            # Use reasonable timeout for Llama2
            response = session.post(
                f"{self.api_url}/api/generate",
                json=payload,
                timeout=25  # Reasonable timeout for Llama2
            )
            
            if response.status_code == 200:
                return response.json().get("response", "")
            else:
                return None
                
        except Exception as e:
            logger.error(f"❌ Generation error: {e}")
            return None
    
    def generate_npc(self, role: str, personality: str) -> Optional[str]:
        """Generate NPC using simple prompt."""
        prompt = f"Create a {personality} {role} NPC"
        return self.generate(prompt, max_tokens=150)
    
    def generate_quest(self, theme: str, setting: str) -> Optional[str]:
        """Generate quest using simple prompt."""
        prompt = f"Create a {theme} quest in {setting}"
        return self.generate(prompt, max_tokens=150)
    
    def generate_location(self, location_type: str) -> Optional[str]:
        """Generate location using simple prompt."""
        prompt = f"Describe a {location_type}"
        return self.generate(prompt, max_tokens=150)
    
    def generate_item(self, item_type: str) -> Optional[str]:
        """Generate item using simple prompt."""
        prompt = f"Describe a magical {item_type}"
        return self.generate(prompt, max_tokens=150)


class UltraFastRPGIAContentManager:
    """Ultra-fast content manager for RPGIA."""
    
    def __init__(self):
        self.generator = UltraFastOllamaGenerator()
    
    def initialize(self) -> bool:
        """Initialize the content manager."""
        return self.generator.initialize()
    
    def create_npc(self, role: str = "merchant", personality: str = "friendly") -> Optional[str]:
        """Create NPC ultra-fast."""
        return self.generator.generate_npc(role, personality)
    
    def create_adventure_hook(self, theme: str = "mystery", setting: str = "fantasy") -> Optional[str]:
        """Create quest ultra-fast."""
        return self.generator.generate_quest(theme, setting)
    
    def create_location_description(self, location_type: str = "tavern") -> Optional[str]:
        """Create location ultra-fast."""
        return self.generator.generate_location(location_type)
    
    def create_magic_item(self, item_type: str = "sword") -> Optional[str]:
        """Create item ultra-fast."""
        return self.generator.generate_item(item_type)
    
    def quick_generate(self, prompt: str) -> Optional[str]:
        """Ultra-fast custom generation."""
        return self.generator.generate(prompt, max_tokens=150)


# Convenience function
def quick_generate(prompt: str) -> Optional[str]:
    """Ultra-fast generation function."""
    generator = UltraFastOllamaGenerator()
    if generator.initialize():
        return generator.generate(prompt)
    return None
