#!/usr/bin/env python3
"""
RPGIA Model Training Script

This script trains a roleplaying AI model on the processed adventure data.
"""

import argparse
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from training import ModelTrainer, TrainingConfig
from training.config import TrainingConfig


def main():
    parser = argparse.ArgumentParser(description="Train RPGIA roleplaying AI model")
    parser.add_argument(
        "--config", 
        type=str, 
        default="fast",
        choices=["fast", "default", "large", "memory-optimized"],
        help="Training configuration preset"
    )
    parser.add_argument(
        "--data-path", 
        type=str, 
        default="adventures/final_training_data.jsonl",
        help="Path to training data JSONL file"
    )
    parser.add_argument(
        "--output-dir", 
        type=str, 
        default="models/rpgia-trained",
        help="Output directory for trained model"
    )
    parser.add_argument(
        "--epochs", 
        type=int, 
        default=None,
        help="Number of training epochs (overrides config)"
    )
    parser.add_argument(
        "--batch-size", 
        type=int, 
        default=None,
        help="Batch size (overrides config)"
    )
    parser.add_argument(
        "--learning-rate", 
        type=float, 
        default=None,
        help="Learning rate (overrides config)"
    )
    parser.add_argument(
        "--analyze-only", 
        action="store_true",
        help="Only analyze the training data, don't train"
    )
    parser.add_argument(
        "--test-generation", 
        action="store_true",
        help="Test generation after training"
    )
    
    args = parser.parse_args()
    
    # Load configuration based on preset
    if args.config == "fast":
        config = TrainingConfig.get_fast_config()
    elif args.config == "large":
        config = TrainingConfig.get_large_config()
    elif args.config == "memory-optimized":
        config = TrainingConfig.get_memory_optimized_config()
    else:
        config = TrainingConfig.get_default_config()
    
    # Override config with command line arguments
    if args.data_path:
        config.training_data_path = args.data_path
    if args.output_dir:
        config.output_dir = args.output_dir
    if args.epochs:
        config.num_epochs = args.epochs
    if args.batch_size:
        config.batch_size = args.batch_size
    if args.learning_rate:
        config.learning_rate = args.learning_rate
    
    # Check if training data exists
    if not Path(config.training_data_path).exists():
        print(f"❌ Training data not found: {config.training_data_path}")
        print("Please run the data processing script first:")
        print("python adventures/final_training_processor.py")
        return 1
    
    # Create trainer
    trainer = ModelTrainer(config)
    
    # Print training summary
    trainer.print_training_summary()
    
    if args.analyze_only:
        print("🔍 Analyzing training data only...")
        trainer.data_loader.print_data_analysis()
        return 0
    
    try:
        # Start training
        print("🚀 Starting model training...")
        training_result = trainer.train()
        
        # Evaluate model
        print("📊 Evaluating model...")
        eval_results = trainer.evaluate()
        
        # Save model for inference
        print("💾 Saving model for inference...")
        trainer.save_model_for_inference()
        
        # Test generation if requested
        if args.test_generation:
            print("🧪 Testing model generation...")
            test_prompts = [
                "Combat Rule:",
                "NPC Stats:",
                "Narrative Context:",
                "Spell Rule:"
            ]
            
            for prompt in test_prompts:
                print(f"\n--- Testing: {prompt} ---")
                try:
                    generated = trainer.generate_sample(prompt, max_length=150)
                    print(f"Generated: {generated}")
                except Exception as e:
                    print(f"Generation failed: {e}")
        
        print("\n✅ Training completed successfully!")
        print(f"📁 Model saved to: {config.output_dir}")
        print(f"📊 Training loss: {training_result.get('train_loss', 'N/A')}")
        print(f"📊 Evaluation loss: {eval_results.get('eval_loss', 'N/A')}")
        
        return 0
        
    except Exception as e:
        print(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()
        return 1


if __name__ == "__main__":
    exit(main())
