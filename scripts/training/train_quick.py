#!/usr/bin/env python3
"""
Quick training script for testing RPGIA model training setup.
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from training import ModelTrainer, TrainingConfig


def main():
    print("🚀 RPGIA Quick Training Test")
    print("=" * 50)
    
    # Use fast config for quick testing
    config = TrainingConfig.get_fast_config()
    config.num_epochs = 1  # Just 1 epoch for testing
    config.eval_steps = 50
    config.save_steps = 100
    config.logging_steps = 10
    
    print(f"📊 Using fast config with {config.num_epochs} epoch")
    print(f"📁 Training data: {config.training_data_path}")
    print(f"📁 Output directory: {config.output_dir}")
    
    # Check if training data exists
    if not Path(config.training_data_path).exists():
        print(f"❌ Training data not found: {config.training_data_path}")
        print("Please run the data processing script first:")
        print("python adventures/final_training_processor.py")
        return 1
    
    try:
        # Create trainer
        trainer = ModelTrainer(config)
        
        # Analyze data first
        print("\n🔍 Analyzing training data...")
        trainer.data_loader.print_data_analysis()
        
        # Start training
        print("\n🚀 Starting quick training...")
        training_result = trainer.train()
        
        print("\n✅ Quick training completed!")
        print(f"📊 Training loss: {training_result.get('train_loss', 'N/A')}")
        
        # Test generation
        print("\n🧪 Testing generation...")
        test_prompt = "Combat Rule:"
        try:
            generated = trainer.generate_sample(test_prompt, max_length=100)
            print(f"Prompt: {test_prompt}")
            print(f"Generated: {generated}")
        except Exception as e:
            print(f"Generation test failed: {e}")
        
        return 0
        
    except Exception as e:
        print(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())

