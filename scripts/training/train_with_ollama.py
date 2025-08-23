#!/usr/bin/env python3
"""
Training Script using Ollama with DeepSeek-Coder

This script uses Ollama's API to fine-tune and generate RPG content.
"""

import json
import requests
import time
from pathlib import Path
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class OllamaTrainer:
    def __init__(self, model_name="deepseek-coder:33b", base_url="http://localhost:11434"):
        self.model_name = model_name
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        
    def test_connection(self):
        """Test if Ollama is running and model is available."""
        try:
            response = requests.get(f"{self.api_url}/tags")
            if response.status_code == 200:
                models = response.json().get("models", [])
                for model in models:
                    if self.model_name in model.get("name", ""):
                        print(f"✅ Model {self.model_name} is available")
                        return True
                print(f"❌ Model {self.model_name} not found")
                return False
            else:
                print(f"❌ Ollama API not responding: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Error connecting to Ollama: {e}")
            return False
    
    def generate_response(self, prompt, max_tokens=500, temperature=0.7):
        """Generate response using Ollama API."""
        try:
            payload = {
                "model": self.model_name,
                "prompt": prompt,
                "stream": False,
                "options": {
                    "temperature": temperature,
                    "num_predict": max_tokens
                }
            }
            
            response = requests.post(f"{self.api_url}/generate", json=payload)
            if response.status_code == 200:
                return response.json().get("response", "")
            else:
                print(f"❌ Generation failed: {response.status_code}")
                return None
        except Exception as e:
            print(f"❌ Error generating response: {e}")
            return None
    
    def create_finetune_data(self, training_data_path):
        """Create fine-tuning data in the format expected by Ollama."""
        print("📊 Creating fine-tuning data...")
        
        with open(training_data_path, 'r', encoding='utf-8') as f:
            data = [json.loads(line) for line in f if line.strip()]
        
        # Create training examples
        training_examples = []
        for item in data:
            prompt = item['prompt']
            completion = item['completion']
            
            # Create a training example
            example = {
                "prompt": f"Generate RPG content for: {prompt}",
                "response": f"{prompt} {completion}"
            }
            training_examples.append(example)
        
        print(f"✅ Created {len(training_examples)} training examples")
        return training_examples
    
    def test_model_performance(self, training_examples, num_tests=5):
        """Test the model's performance on training examples."""
        print(f"\n🧪 Testing model performance on {num_tests} examples...")
        
        test_results = []
        for i, example in enumerate(training_examples[:num_tests]):
            print(f"\n📝 Test {i+1}/{num_tests}")
            print(f"Original prompt: {example['prompt']}")
            print(f"Expected response: {example['response'][:100]}...")
            
            # Generate response
            generated = self.generate_response(example['prompt'], max_tokens=200, temperature=0.7)
            
            if generated:
                print(f"Generated response: {generated[:100]}...")
                test_results.append({
                    "prompt": example['prompt'],
                    "expected": example['response'],
                    "generated": generated
                })
            else:
                print("❌ Generation failed")
            
            time.sleep(1)  # Rate limiting
        
        return test_results
    
    def create_rpg_prompts(self):
        """Create RPG-specific prompts for testing."""
        rpg_prompts = [
            "Generate a combat rule for D&D 5e:",
            "Create an NPC stat block for a goblin warrior:",
            "Write a spell description for a fireball spell:",
            "Describe a fantasy tavern setting:",
            "Create a dungeon room description:",
            "Write a quest hook for an adventure:",
            "Generate a monster stat block for a dragon:",
            "Create a magic item description:"
        ]
        return rpg_prompts
    
    def test_rpg_generation(self, prompts):
        """Test RPG-specific content generation."""
        print(f"\n🎲 Testing RPG content generation...")
        
        results = []
        for i, prompt in enumerate(prompts):
            print(f"\n📝 RPG Test {i+1}/{len(prompts)}")
            print(f"Prompt: {prompt}")
            
            generated = self.generate_response(prompt, max_tokens=300, temperature=0.8)
            
            if generated:
                print(f"Generated: {generated}")
                results.append({
                    "prompt": prompt,
                    "generated": generated
                })
            else:
                print("❌ Generation failed")
            
            time.sleep(1)  # Rate limiting
        
        return results

def main():
    print("🚀 RPGIA Training with Ollama + DeepSeek-Coder")
    print("=" * 50)
    
    # Initialize trainer
    trainer = OllamaTrainer(model_name="deepseek-coder:33b")
    
    # Test connection
    if not trainer.test_connection():
        print("❌ Cannot connect to Ollama. Please make sure Ollama is running.")
        return
    
    # Load training data
    training_data_path = "adventures/final_training_data.jsonl"
    if not Path(training_data_path).exists():
        print(f"❌ Training data not found: {training_data_path}")
        return
    
    # Create fine-tuning data
    training_examples = trainer.create_finetune_data(training_data_path)
    
    # Test model performance on training examples
    test_results = trainer.test_model_performance(training_examples, num_tests=3)
    
    # Test RPG-specific generation
    rpg_prompts = trainer.create_rpg_prompts()
    rpg_results = trainer.test_rpg_generation(rpg_prompts[:4])  # Test first 4 prompts
    
    # Save results
    output_dir = Path("ollama_results")
    output_dir.mkdir(exist_ok=True)
    
    results = {
        "model": trainer.model_name,
        "training_examples": len(training_examples),
        "test_results": test_results,
        "rpg_results": rpg_results,
        "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
    }
    
    with open(output_dir / "generation_results.json", 'w') as f:
        json.dump(results, f, indent=2)
    
    print(f"\n💾 Results saved to {output_dir / 'generation_results.json'}")
    print("\n🎉 Testing completed!")
    
    # Summary
    print(f"\n📊 Summary:")
    print(f"   Model: {trainer.model_name}")
    print(f"   Training examples: {len(training_examples)}")
    print(f"   Tests performed: {len(test_results)}")
    print(f"   RPG prompts tested: {len(rpg_results)}")

if __name__ == "__main__":
    main()

