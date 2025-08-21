#!/usr/bin/env python3
"""
Ultra-Optimized Ollama Integration for RPGIA

This module provides the fastest possible Ollama integration while maintaining
app context and functionality. Optimized for sub-10 second response times.
"""

import requests
import logging
import json
import time
from typing import Optional, Generator, Dict, Any
from threading import Lock

logger = logging.getLogger(__name__)

class OptimizedOllamaGenerator:
    """
    Ultra-optimized Ollama generator with streaming, connection pooling,
    and minimal overhead while maintaining RPG context.
    """
    
    def __init__(self, model_name: str = "llama2:13b"):
        self.model_name = model_name
        self.api_url = "http://localhost:11434"
        self._session = None
        self._lock = Lock()
        self._model_loaded = False
        self._last_request_time = 0
        
    def initialize(self) -> bool:
        """Initialize with connection pooling and model check."""
        try:
            # Create persistent session
            self._session = requests.Session()
            self._session.headers.update({
                'Content-Type': 'application/json',
                'Accept': 'application/json',
                'Connection': 'keep-alive'
            })
            
            # Test connection and check if model is loaded
            response = self._session.get(f"{self.api_url}/api/tags", timeout=3)
            if response.status_code == 200:
                # Check if our model is available
                models = response.json().get('models', [])
                self._model_loaded = any(self.model_name in model.get('name', '') for model in models)
                logger.info(f"✅ Ollama connected. Model loaded: {self._model_loaded}")
                return True
            else:
                logger.error("❌ Failed to connect to Ollama")
                return False
                
        except Exception as e:
            logger.error(f"❌ Ollama not available: {e}")
            return False
    
    def _ensure_model_loaded(self) -> bool:
        """Ensure model is loaded without blocking."""
        if self._model_loaded:
            return True
            
        try:
            # Quick check if model is ready
            response = self._session.post(
                f"{self.api_url}/api/generate",
                json={
                    "model": self.model_name,
                    "prompt": "test",
                    "stream": False,
                    "options": {"num_predict": 1}
                },
                timeout=5
            )
            self._model_loaded = response.status_code == 200
            return self._model_loaded
        except:
            return False
    
    def generate_streaming(self, prompt: str, max_tokens: int = 200, 
                          context: str = "") -> Generator[str, None, None]:
        """
        Generate content with streaming for immediate feedback.
        Maintains RPG context while optimizing for speed.
        """
        try:
            # Prepare optimized prompt with minimal context
            if context:
                optimized_prompt = f"RPG Context: {context}\n\nUser: {prompt}\n\nAssistant:"
            else:
                optimized_prompt = f"User: {prompt}\n\nAssistant:"
            
            # Use optimized payload for speed
            payload = {
                "model": self.model_name,
                "prompt": optimized_prompt,
                "stream": True,  # Enable streaming for immediate response
                "options": {
                    "num_predict": max_tokens,
                    "temperature": 0.8,
                    "top_k": 40,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                    "num_ctx": 2048,  # Limit context for speed
                }
            }
            
            # Use short timeout for streaming
            response = self._session.post(
                f"{self.api_url}/api/generate",
                json=payload,
                timeout=15,  # Short timeout for streaming
                stream=True
            )
            
            if response.status_code == 200:
                full_response = ""
                for line in response.iter_lines():
                    if line:
                        try:
                            data = json.loads(line.decode('utf-8'))
                            if 'response' in data:
                                chunk = data['response']
                                full_response += chunk
                                yield chunk  # Stream immediately
                                
                            if data.get('done', False):
                                break
                                
                        except json.JSONDecodeError:
                            continue
                            
                return full_response
            else:
                yield "❌ Generation failed"
                
        except Exception as e:
            logger.error(f"❌ Streaming generation error: {e}")
            yield f"❌ Error: {e}"
    
    def generate_fast(self, prompt: str, max_tokens: int = 200, 
                     context: str = "") -> Optional[str]:
        """
        Generate content with minimal overhead for maximum speed.
        Returns full response when streaming isn't needed.
        """
        try:
            # Prepare optimized prompt
            if context:
                optimized_prompt = f"RPG Context: {context}\n\nUser: {prompt}\n\nAssistant:"
            else:
                optimized_prompt = f"User: {prompt}\n\nAssistant:"
            
            # Ultra-optimized payload
            payload = {
                "model": self.model_name,
                "prompt": optimized_prompt,
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": 0.8,
                    "top_k": 40,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                    "num_ctx": 2048,  # Limit context
                    "num_thread": 4,  # Optimize threading
                }
            }
            
            # Use conservative timeout for Llama2
            response = self._session.post(
                f"{self.api_url}/api/generate",
                json=payload,
                timeout=30  # Conservative timeout for Llama2
            )
            
            if response.status_code == 200:
                return response.json().get("response", "")
            else:
                return None
                
        except Exception as e:
            logger.error(f"❌ Fast generation error: {e}")
            return None
    
    def generate_npc(self, role: str, personality: str, context: str = "") -> Optional[str]:
        """Generate NPC with RPG context."""
        prompt = f"Create a {personality} {role} NPC with stats and background"
        return self.generate_fast(prompt, max_tokens=150, context=context)
    
    def generate_quest(self, theme: str, setting: str, context: str = "") -> Optional[str]:
        """Generate quest with RPG context."""
        prompt = f"Create a {theme} quest in {setting}"
        return self.generate_fast(prompt, max_tokens=150, context=context)
    
    def generate_location(self, location_type: str, context: str = "") -> Optional[str]:
        """Generate location with RPG context."""
        prompt = f"Describe a fantasy {location_type}"
        return self.generate_fast(prompt, max_tokens=150, context=context)
    
    def generate_item(self, item_type: str, context: str = "") -> Optional[str]:
        """Generate item with RPG context."""
        prompt = f"Describe a magical {item_type}"
        return self.generate_fast(prompt, max_tokens=150, context=context)
    
    def generate_narrative(self, action: str, location: str, mood: str = "") -> Optional[str]:
        """Generate narrative with RPG context."""
        context = f"Location: {location}"
        if mood:
            context += f", Mood: {mood}"
        
        prompt = f"Describe what happens when a D&D player {action}"
        return self.generate_fast(prompt, max_tokens=200, context=context)


class OptimizedRPGIAContentManager:
    """
    Ultra-optimized content manager that maintains RPG context
    while achieving near-native Ollama performance.
    """
    
    def __init__(self):
        self.generator = OptimizedOllamaGenerator()
        self._session_context = {
            'current_location': 'tavern',
            'mood': 'neutral',
            'current_npcs': [],
            'recent_actions': []
        }
    
    def initialize(self) -> bool:
        """Initialize the optimized content manager."""
        return self.generator.initialize()
    
    def update_context(self, **kwargs):
        """Update session context for better RPG continuity."""
        self._session_context.update(kwargs)
    
    def get_context_string(self) -> str:
        """Get optimized context string for prompts."""
        context_parts = []
        
        if self._session_context.get('current_location'):
            context_parts.append(f"Location: {self._session_context['current_location']}")
        
        if self._session_context.get('mood'):
            context_parts.append(f"Mood: {self._session_context['mood']}")
        
        if self._session_context.get('current_npcs'):
            npcs = ', '.join(self._session_context['current_npcs'])
            context_parts.append(f"NPCs present: {npcs}")
        
        return "; ".join(context_parts) if context_parts else ""
    
    def create_npc(self, role: str = "merchant", personality: str = "friendly") -> Optional[str]:
        """Create NPC with session context."""
        context = self.get_context_string()
        return self.generator.generate_npc(role, personality, context)
    
    def create_adventure_hook(self, theme: str = "mystery", setting: str = "fantasy") -> Optional[str]:
        """Create quest with session context."""
        context = self.get_context_string()
        return self.generator.generate_quest(theme, setting, context)
    
    def create_location_description(self, location_type: str = "tavern") -> Optional[str]:
        """Create location with session context."""
        context = self.get_context_string()
        return self.generator.generate_location(location_type, context)
    
    def create_magic_item(self, item_type: str = "sword") -> Optional[str]:
        """Create item with session context."""
        context = self.get_context_string()
        return self.generator.generate_item(item_type, context)
    
    def create_narrative(self, action: str) -> Optional[str]:
        """Create narrative with full session context."""
        location = self._session_context.get('current_location', 'unknown location')
        mood = self._session_context.get('mood', 'neutral')
        return self.generator.generate_narrative(action, location, mood)
    
    def quick_generate(self, prompt: str) -> Optional[str]:
        """Ultra-fast custom generation with context."""
        context = self.get_context_string()
        return self.generator.generate_fast(prompt, max_tokens=150, context=context)
    
    def stream_generate(self, prompt: str) -> Generator[str, None, None]:
        """Streaming generation with context for immediate feedback."""
        context = self.get_context_string()
        return self.generator.generate_streaming(prompt, max_tokens=200, context=context)


# Convenience functions for easy integration
def quick_generate(prompt: str, context: str = "") -> Optional[str]:
    """Ultra-fast generation with optional context."""
    generator = OptimizedOllamaGenerator()
    if generator.initialize():
        return generator.generate_fast(prompt, context=context)
    return None

def stream_generate(prompt: str, context: str = "") -> Generator[str, None, None]:
    """Streaming generation with optional context."""
    generator = OptimizedOllamaGenerator()
    if generator.initialize():
        yield from generator.generate_streaming(prompt, context=context)
    else:
        yield "❌ Ollama not available"
