#!/usr/bin/env python3
"""
Enhanced Ollama Integration for RPGIA
Fixes response truncation and supports story continuity with longer contexts
"""

import requests
import logging
import json
import time
from typing import Optional, Generator, Dict, Any, List
from threading import Lock
import asyncio

logger = logging.getLogger(__name__)

class EnhancedOllamaGenerator:
    """
    Enhanced Ollama generator with:
    - Fixed response truncation
    - Story continuity support
    - Streaming for better UX
    - Longer context windows
    """
    
    def __init__(self, model_name: str = "llama2:13b"):
        self.model_name = model_name
        self.api_url = "http://localhost:11434"
        self._session = None
        self._lock = Lock()
        self._model_loaded = False
        self._last_request_time = 0
        
    def initialize(self) -> bool:
        """Initialize the generator and test connection"""
        try:
            # Test connection
            response = requests.get(f"{self.api_url}/api/tags", timeout=5)
            if response.status_code == 200:
                models = response.json().get("models", [])
                for model in models:
                    if self.model_name in model.get("name", ""):
                        self._model_loaded = True
                        logger.info(f"✅ Model {self.model_name} is available")
                        return True
                
                logger.warning(f"❌ Model {self.model_name} not found")
                return False
            else:
                logger.error(f"❌ Ollama API not responding: {response.status_code}")
                return False
        except Exception as e:
            logger.error(f"❌ Error connecting to Ollama: {e}")
            return False
    
    def _get_session(self):
        """Get or create HTTP session with connection pooling"""
        if self._session is None:
            self._session = requests.Session()
            self._session.headers.update({
                'Content-Type': 'application/json',
                'Accept': 'application/json'
            })
        return self._session
    
    def generate_with_continuity(self, prompt: str, story_context: str = "", 
                               max_tokens: int = 1000, temperature: float = 0.8) -> Optional[str]:
        """
        Generate content with story continuity context
        
        Args:
            prompt: Current player input
            story_context: Previous story context
            max_tokens: Maximum tokens to generate
            temperature: Creativity level
            
        Returns:
            Generated response or None if failed
        """
        try:
            # Build enhanced prompt with context
            if story_context:
                enhanced_prompt = f"""You are a D&D Game Master continuing an ongoing adventure.

Previous story context:
{story_context}

Current player action: {prompt}

Continue the story naturally, maintaining consistency with previous events. Provide a detailed, engaging response that advances the narrative:"""
            else:
                enhanced_prompt = f"""You are a D&D Game Master. The player says: "{prompt}"

Provide an engaging, detailed response that advances the story:"""
            
            # Use enhanced payload for better responses
            payload = {
                "model": self.model_name,
                "prompt": enhanced_prompt,
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": temperature,
                    "top_k": 40,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                    "num_ctx": 4096,  # Increased context window
                    "num_thread": 8,  # Use more threads for better performance
                }
            }
            
            session = self._get_session()
            
            # Use longer timeout for complex responses
            response = session.post(
                f"{self.api_url}/api/generate",
                json=payload,
                timeout=120  # 2 minutes timeout for longer responses
            )
            
            if response.status_code == 200:
                result = response.json()
                generated_text = result.get("response", "")
                
                # Check if response was truncated
                if result.get("done", False) and len(generated_text) > 0:
                    logger.info(f"Generated {len(generated_text)} characters")
                    return generated_text
                else:
                    logger.warning("Response may have been truncated")
                    return generated_text
            else:
                logger.error(f"Generation failed: {response.status_code}")
                return None
                
        except Exception as e:
            logger.error(f"❌ Error in enhanced generation: {e}")
            return None
    
    def generate_streaming_with_continuity(self, prompt: str, story_context: str = "", 
                                         max_tokens: int = 1000, temperature: float = 0.8) -> Generator[str, None, None]:
        """
        Generate content with streaming and story continuity
        
        Args:
            prompt: Current player input
            story_context: Previous story context
            max_tokens: Maximum tokens to generate
            temperature: Creativity level
            
        Yields:
            Generated text chunks
        """
        try:
            # Build enhanced prompt with context
            if story_context:
                enhanced_prompt = f"""You are a D&D Game Master continuing an ongoing adventure.

Previous story context:
{story_context}

Current player action: {prompt}

Continue the story naturally, maintaining consistency with previous events. Provide a detailed, engaging response that advances the narrative:"""
            else:
                enhanced_prompt = f"""You are a D&D Game Master. The player says: "{prompt}"

Provide an engaging, detailed response that advances the story:"""
            
            # Use enhanced payload for streaming
            payload = {
                "model": self.model_name,
                "prompt": enhanced_prompt,
                "stream": True,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": temperature,
                    "top_k": 40,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                    "num_ctx": 4096,  # Increased context window
                    "num_thread": 8,  # Use more threads for better performance
                }
            }
            
            session = self._get_session()
            
            # Use longer timeout for streaming
            response = session.post(
                f"{self.api_url}/api/generate",
                json=payload,
                timeout=120,  # 2 minutes timeout
                stream=True
            )
            
            if response.status_code == 200:
                full_response = ""
                for line in response.iter_lines():
                    if line:
                        try:
                            data = json.loads(line.decode('utf-8'))
                            chunk = data.get("response", "")
                            if chunk:
                                full_response += chunk
                                yield chunk
                            
                            # Check if generation is complete
                            if data.get("done", False):
                                logger.info(f"Streaming complete: {len(full_response)} characters")
                                break
                                
                        except json.JSONDecodeError:
                            continue
            else:
                logger.error(f"Streaming generation failed: {response.status_code}")
                yield "Error: Could not generate response."
                
        except Exception as e:
            logger.error(f"❌ Error in streaming generation: {e}")
            yield f"Error: {str(e)}"
    
    def generate_quick_response(self, prompt: str, max_tokens: int = 300) -> Optional[str]:
        """
        Generate a quick response for simple interactions
        
        Args:
            prompt: Simple prompt
            max_tokens: Maximum tokens
            
        Returns:
            Quick response
        """
        try:
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "num_predict": max_tokens,
                    "temperature": 0.7,
                    "top_k": 40,
                    "top_p": 0.9,
                    "repeat_penalty": 1.1,
                }
            }
            
            session = self._get_session()
            response = session.post(
                f"{self.api_url}/api/generate",
                json=payload,
                timeout=30
            )
            
            if response.status_code == 200:
                return response.json().get("response", "")
            else:
                return None
                
        except Exception as e:
            logger.error(f"❌ Error in quick generation: {e}")
            return None
    
    def generate_suggestions(self, context: str, max_suggestions: int = 3) -> List[str]:
        """
        Generate action suggestions based on context
        
        Args:
            context: Current story context
            max_suggestions: Number of suggestions to generate
            
        Returns:
            List of suggested actions
        """
        try:
            prompt = f"""Based on this D&D story context:
{context}

Suggest {max_suggestions} possible actions the player could take next. Return only the action names, one per line, without numbering or extra text."""
            
            response = self.generate_quick_response(prompt, max_tokens=150)
            if response:
                # Parse suggestions
                suggestions = [line.strip() for line in response.split('\n') if line.strip()]
                # Remove common prefixes and clean up
                cleaned_suggestions = []
                for suggestion in suggestions:
                    # Remove numbering and common prefixes
                    cleaned = suggestion
                    for prefix in ['1.', '2.', '3.', '4.', '5.', '-', '*', '•']:
                        if cleaned.startswith(prefix):
                            cleaned = cleaned[len(prefix):].strip()
                    if cleaned and len(cleaned) > 3:
                        cleaned_suggestions.append(cleaned)
                
                return cleaned_suggestions[:max_suggestions]
            
            return []
            
        except Exception as e:
            logger.error(f"❌ Error generating suggestions: {e}")
            return []
    
    def test_model_capabilities(self) -> Dict[str, Any]:
        """
        Test the model's capabilities and return information
        
        Returns:
            Dictionary with model capabilities
        """
        try:
            # Test basic generation
            basic_response = self.generate_quick_response("Hello", max_tokens=50)
            
            # Test longer generation
            long_response = self.generate_with_continuity(
                "I enter the tavern", 
                "You are in a medieval fantasy world.",
                max_tokens=500
            )
            
            # Test streaming
            streaming_chunks = list(self.generate_streaming_with_continuity(
                "I look around", 
                max_tokens=200
            ))
            
            return {
                "model_name": self.model_name,
                "basic_generation": bool(basic_response),
                "long_generation": bool(long_response),
                "streaming": len(streaming_chunks) > 0,
                "max_context": 4096,
                "supports_continuity": True,
                "response_quality": "enhanced"
            }
            
        except Exception as e:
            logger.error(f"❌ Error testing model capabilities: {e}")
            return {
                "model_name": self.model_name,
                "error": str(e),
                "status": "failed"
            }


class EnhancedRPGIAContentManager:
    """
    Enhanced content manager that integrates with story continuity
    """
    
    def __init__(self, model_name: str = "llama2:13b"):
        self.generator = EnhancedOllamaGenerator(model_name)
        self.story_manager = None  # Will be set by the main app
        
    def initialize(self) -> bool:
        """Initialize the content manager"""
        return self.generator.initialize()
    
    def set_story_manager(self, story_manager):
        """Set the story manager for continuity"""
        self.story_manager = story_manager
    
    def create_narrative(self, player_action: str, session_id: str = None) -> str:
        """
        Create narrative with story continuity
        
        Args:
            player_action: Action performed by player
            session_id: Current session ID for continuity
            
        Returns:
            Generated narrative
        """
        try:
            # Get enhanced story context with continuity prompt
            enhanced_prompt = player_action
            if self.story_manager and session_id:
                enhanced_prompt = self.story_manager.generate_continuity_prompt(session_id, player_action)
                logger.info(f"Using enhanced continuity prompt for session {session_id}")
            
            # Generate enhanced response
            response = self.generator.generate_with_continuity(
                prompt=enhanced_prompt,
                story_context="",  # Context is already in the enhanced prompt
                max_tokens=800,  # Increased for better responses
                temperature=0.8
            )
            
            if response:
                # Update story context if manager is available
                if self.story_manager and session_id:
                    self.story_manager.update_story_context(
                        session_id=session_id,
                        player_action=player_action,
                        ai_response=response
                    )
                
                return response
            else:
                return f"You {player_action} and observe the result."
                
        except Exception as e:
            logger.error(f"❌ Error creating narrative: {e}")
            return f"You {player_action} and observe the result."
    
    def create_narrative_streaming(self, player_action: str, session_id: str = None) -> Generator[str, None, None]:
        """
        Create narrative with streaming and story continuity
        
        Args:
            player_action: Action performed by player
            session_id: Current session ID for continuity
            
        Yields:
            Generated narrative chunks
        """
        try:
            # Get enhanced story context with continuity prompt
            enhanced_prompt = player_action
            if self.story_manager and session_id:
                enhanced_prompt = self.story_manager.generate_continuity_prompt(session_id, player_action)
                logger.info(f"Using enhanced continuity prompt for session {session_id}")
            
            # Generate streaming response
            full_response = ""
            for chunk in self.generator.generate_streaming_with_continuity(
                prompt=enhanced_prompt,
                story_context="",  # Context is already in the enhanced prompt
                max_tokens=800,
                temperature=0.8
            ):
                full_response += chunk
                yield chunk
            
            # Update story context if manager is available
            if self.story_manager and session_id and full_response:
                self.story_manager.update_story_context(
                    session_id=session_id,
                    player_action=player_action,
                    ai_response=full_response
                )
                
        except Exception as e:
            logger.error(f"❌ Error in streaming narrative: {e}")
            yield f"You {player_action} and observe the result."
    
    def generate_suggestions(self, session_id: str = None) -> List[str]:
        """
        Generate action suggestions based on current context
        
        Args:
            session_id: Current session ID
            
        Returns:
            List of suggested actions
        """
        try:
            # Get current context
            context = ""
            if self.story_manager and session_id:
                context = self.story_manager.get_story_summary(session_id)
            
            return self.generator.generate_suggestions(context, max_suggestions=3)
            
        except Exception as e:
            logger.error(f"❌ Error generating suggestions: {e}")
            return ["explore", "talk to NPC", "check inventory"]
