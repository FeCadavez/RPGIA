#!/usr/bin/env python3
"""
Create Custom RPG Model using Ollama Fine-tuning

This script creates a custom RPG model by fine-tuning Llama2 with RPG content.
"""

import json
import requests
import time
from pathlib import Path
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class RPGModelCreator:
    def __init__(self, base_model="llama2:13b", base_url="http://localhost:11434"):
        self.base_model = base_model
        self.custom_model_name = "rpgia-rpg-model"
        self.base_url = base_url
        self.api_url = f"{base_url}/api"
        
    def test_connection(self):
        """Test if Ollama is running and base model is available."""
        try:
            response = requests.get(f"{self.api_url}/tags")
            if response.status_code == 200:
                models = response.json().get("models", [])
                for model in models:
                    if self.base_model in model.get("name", ""):
                        print(f"✅ Base model {self.base_model} is available")
                        return True
                print(f"❌ Base model {self.base_model} not found")
                return False
            else:
                print(f"❌ Ollama API not responding: {response.status_code}")
                return False
        except Exception as e:
            print(f"❌ Error connecting to Ollama: {e}")
            return False
    
    def create_modelfile(self, training_data_path):
        """Create a Modelfile for fine-tuning with RPG content."""
        print("📝 Creating Modelfile for RPG model...")
        
        # Read training data
        with open(training_data_path, 'r', encoding='utf-8') as f:
            data = [json.loads(line) for line in f if line.strip()]
        
        # Create Modelfile content
        system_prompt = """You are an expert RPG content generator. You create high-quality content for tabletop roleplaying games including:
- Combat rules and mechanics
- NPC stat blocks and descriptions
- Spell descriptions and effects
- Adventure hooks and quests
- Monster stat blocks
- Magic item descriptions
- Fantasy world descriptions
- Dungeon room descriptions

You always respond in a clear, detailed manner that matches the style of professional RPG content."""

        modelfile_content = f"""FROM {self.base_model}

# System prompt for RPG content generation
SYSTEM "{system_prompt}"

"""
        
        # Add training examples
        for i, item in enumerate(data[:50]):  # Limit to 50 examples to avoid too large file
            prompt = item['prompt']
            completion = item['completion']
            
            # Clean and format the content
            prompt_clean = prompt.replace('"', '\\"').replace('\n', '\\n')
            completion_clean = completion.replace('"', '\\"').replace('\n', '\\n')
            
            modelfile_content += f'''

# Training example {i+1}
TEMPLATE """{{{{.Input}}}}"""
PROMPT """{prompt_clean}"""
RESPONSE """{prompt_clean} {completion_clean}"""'''
        
        # Save Modelfile
        modelfile_path = Path("Modelfile")
        with open(modelfile_path, 'w', encoding='utf-8') as f:
            f.write(modelfile_content)
        
        print(f"✅ Modelfile created: {modelfile_path}")
        return modelfile_path
    
    def create_custom_model(self, modelfile_path):
        """Create the custom model using the Modelfile."""
        print(f"🏗️ Creating custom model: {self.custom_model_name}")
        
        try:
            # Read the Modelfile
            with open(modelfile_path, 'r', encoding='utf-8') as f:
                modelfile_content = f.read()
            
            # Create model using Ollama API
            payload = {
                "name": self.custom_model_name,
                "modelfile": modelfile_content
            }
            
            response = requests.post(f"{self.api_url}/create", json=payload)
            
            if response.status_code == 200:
                print(f"✅ Custom model '{self.custom_model_name}' created successfully!")
                return True
            else:
                print(f"❌ Failed to create model: {response.status_code}")
                print(f"Response: {response.text}")
                return False
                
        except Exception as e:
            print(f"❌ Error creating model: {e}")
            return False
    
    def test_custom_model(self):
        """Test the custom RPG model."""
        print(f"🧪 Testing custom model: {self.custom_model_name}")
        
        test_prompts = [
            "Combat Rule:",
            "NPC Stats:",
            "Spell Rule:",
            "Create a monster stat block for a dragon:",
            "Write a quest hook for an adventure:",
            "Describe a fantasy tavern:"
        ]
        
        results = []
        for i, prompt in enumerate(test_prompts):
            print(f"\n📝 Test {i+1}/{len(test_prompts)}")
            print(f"Prompt: {prompt}")
            
            try:
                payload = {
                    "model": self.custom_model_name,
                    "prompt": prompt,
                    "stream": False,
                    "options": {
                        "temperature": 0.8,
                        "num_predict": 300
                    }
                }
                
                response = requests.post(f"{self.api_url}/generate", json=payload)
                
                if response.status_code == 200:
                    generated = response.json().get("response", "")
                    print(f"Generated: {generated[:200]}...")
                    results.append({
                        "prompt": prompt,
                        "generated": generated
                    })
                else:
                    print(f"❌ Generation failed: {response.status_code}")
                
                time.sleep(1)  # Rate limiting
                
            except Exception as e:
                print(f"❌ Error during generation: {e}")
        
        return results
    
    def compare_models(self):
        """Compare base model vs custom model performance."""
        print("🔄 Comparing base model vs custom model...")
        
        test_prompt = "Create a combat rule for D&D 5e:"
        
        # Test base model
        print(f"\n📊 Testing base model ({self.base_model}):")
        try:
            payload = {
                "model": self.base_model,
                "prompt": test_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.8,
                    "num_predict": 200
                }
            }
            
            response = requests.post(f"{self.api_url}/generate", json=payload)
            if response.status_code == 200:
                base_response = response.json().get("response", "")
                print(f"Base model response: {base_response[:200]}...")
            else:
                print("❌ Base model test failed")
                base_response = ""
        except Exception as e:
            print(f"❌ Error testing base model: {e}")
            base_response = ""
        
        time.sleep(2)
        
        # Test custom model
        print(f"\n📊 Testing custom model ({self.custom_model_name}):")
        try:
            payload = {
                "model": self.custom_model_name,
                "prompt": test_prompt,
                "stream": False,
                "options": {
                    "temperature": 0.8,
                    "num_predict": 200
                }
            }
            
            response = requests.post(f"{self.api_url}/generate", json=payload)
            if response.status_code == 200:
                custom_response = response.json().get("response", "")
                print(f"Custom model response: {custom_response[:200]}...")
            else:
                print("❌ Custom model test failed")
                custom_response = ""
        except Exception as e:
            print(f"❌ Error testing custom model: {e}")
            custom_response = ""
        
        return {
            "base_model": self.base_model,
            "custom_model": self.custom_model_name,
            "test_prompt": test_prompt,
            "base_response": base_response,
            "custom_response": custom_response
        }

def main():
    print("🚀 Creating Custom RPG Model with Ollama")
    print("=" * 50)
    
    # Initialize creator
    creator = RPGModelCreator(base_model="llama2:13b")
    
    # Test connection
    if not creator.test_connection():
        print("❌ Cannot connect to Ollama. Please make sure Ollama is running.")
        return
    
    # Load training data
    training_data_path = "adventures/final_training_data.jsonl"
    if not Path(training_data_path).exists():
        print(f"❌ Training data not found: {training_data_path}")
        return
    
    # Create Modelfile
    modelfile_path = creator.create_modelfile(training_data_path)
    
    # Create custom model
    if creator.create_custom_model(modelfile_path):
        print("⏳ Waiting for model to be ready...")
        time.sleep(5)  # Give some time for the model to be ready
        
        # Test custom model
        test_results = creator.test_custom_model()
        
        # Compare models
        comparison = creator.compare_models()
        
        # Save results
        output_dir = Path("ollama_results")
        output_dir.mkdir(exist_ok=True)
        
        results = {
            "custom_model_name": creator.custom_model_name,
            "base_model": creator.base_model,
            "test_results": test_results,
            "comparison": comparison,
            "timestamp": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        
        with open(output_dir / "custom_model_results.json", 'w') as f:
            json.dump(results, f, indent=2)
        
        print(f"\n💾 Results saved to {output_dir / 'custom_model_results.json'}")
        print(f"\n🎉 Custom RPG model '{creator.custom_model_name}' created and tested!")
        
        # Summary
        print(f"\n📊 Summary:")
        print(f"   Base model: {creator.base_model}")
        print(f"   Custom model: {creator.custom_model_name}")
        print(f"   Tests performed: {len(test_results)}")
        
    else:
        print("❌ Failed to create custom model")

if __name__ == "__main__":
    main()
