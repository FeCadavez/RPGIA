#!/usr/bin/env python3
"""
Memory-Efficient Training Script for RPGIA Model

This script is optimized to use less RAM (target: ~16-24GB for 64GB system).
"""

import sys
import gc
import torch
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "src"))

from training import ModelTrainer, TrainingConfig

def main():
    print("🧠 Memory-Efficient RPGIA Training")
    print("=" * 50)
    
    # Force garbage collection
    gc.collect()
    torch.cuda.empty_cache() if torch.cuda.is_available() else None
    
    # Use memory-optimized config
    config = TrainingConfig.get_memory_optimized_config()
    
    # Additional memory optimizations
    config.batch_size = 1  # Minimal batch size
    config.gradient_accumulation_steps = 4  # Effective batch size = 4
    config.max_length = 128  # Very short sequences
    config.fp16 = True  # Mixed precision
    config.dataloader_num_workers = 0  # No multiprocessing
    config.eval_steps = 25  # Frequent evaluation
    config.save_steps = 25  # Frequent saving
    config.num_epochs = 1  # Just 1 epoch for testing
    
    print(f"📊 Memory-Optimized Config:")
    print(f"   Model: {config.model_name}")
    print(f"   Batch Size: {config.batch_size}")
    print(f"   Max Length: {config.max_length}")
    print(f"   Gradient Accumulation: {config.gradient_accumulation_steps}")
    print(f"   Mixed Precision: {config.fp16}")
    print(f"   Epochs: {config.num_epochs}")
    
    # Check if training data exists
    if not Path(config.training_data_path).exists():
        print(f"❌ Training data not found: {config.training_data_path}")
        print("Please run the data processor first:")
        print("python adventures/final_training_processor.py")
        return
    
    try:
        # Initialize trainer
        trainer = ModelTrainer(config)
        
        # Start training
        print("\n🚀 Starting memory-efficient training...")
        result = trainer.train()
        
        if result:
            print("\n✅ Training completed successfully!")
            print(f"📁 Model saved to: {config.output_dir}")
        else:
            print("\n❌ Training failed!")
            
    except Exception as e:
        print(f"\n❌ Training error: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()

