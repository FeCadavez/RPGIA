"""
Training configuration for RPGIA roleplaying AI model.
"""

from dataclasses import dataclass
from pathlib import Path
from typing import Optional, List, Dict, Any
import json


@dataclass
class TrainingConfig:
    """Configuration for model training."""
    
    # Data configuration
    training_data_path: str = "adventures/final_training_data.jsonl"
    validation_split: float = 0.1
    test_split: float = 0.05
    
    # Model configuration
    model_name: str = "microsoft/DialoGPT-medium"  # Base model to fine-tune
    max_length: int = 512
    padding: str = "max_length"
    truncation: bool = True
    
    # Training hyperparameters
    learning_rate: float = 2e-5
    batch_size: int = 4
    num_epochs: int = 3
    warmup_steps: int = 500
    weight_decay: float = 0.01
    gradient_accumulation_steps: int = 4
    
    # Optimization
    optimizer: str = "adamw_torch"
    scheduler: str = "linear"
    fp16: bool = True  # Use mixed precision training
    
    # Evaluation
    evaluation_strategy: str = "steps"
    eval_steps: int = 500
    save_steps: int = 500  # Changed to be multiple of eval_steps
    logging_steps: int = 100
    
    # Output configuration
    output_dir: str = "models/rpgia-trained"
    save_total_limit: int = 3
    load_best_model_at_end: bool = True
    metric_for_best_model: str = "eval_loss"
    greater_is_better: bool = False
    
    # Advanced settings
    dataloader_num_workers: int = 4
    remove_unused_columns: bool = False
    push_to_hub: bool = False
    hub_model_id: Optional[str] = None
    
    # Custom settings for RPG data
    rpg_context_length: int = 1024
    include_mechanics: bool = True
    include_narrative: bool = True
    include_stats: bool = True
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert config to dictionary."""
        return {
            "training_data_path": self.training_data_path,
            "validation_split": self.validation_split,
            "test_split": self.test_split,
            "model_name": self.model_name,
            "max_length": self.max_length,
            "padding": self.padding,
            "truncation": self.truncation,
            "learning_rate": self.learning_rate,
            "batch_size": self.batch_size,
            "num_epochs": self.num_epochs,
            "warmup_steps": self.warmup_steps,
            "weight_decay": self.weight_decay,
            "gradient_accumulation_steps": self.gradient_accumulation_steps,
            "optimizer": self.optimizer,
            "scheduler": self.scheduler,
            "fp16": self.fp16,
            "evaluation_strategy": self.evaluation_strategy,
            "eval_steps": self.eval_steps,
            "save_steps": self.save_steps,
            "logging_steps": self.logging_steps,
            "output_dir": self.output_dir,
            "save_total_limit": self.save_total_limit,
            "load_best_model_at_end": self.load_best_model_at_end,
            "metric_for_best_model": self.metric_for_best_model,
            "greater_is_better": self.greater_is_better,
            "dataloader_num_workers": self.dataloader_num_workers,
            "remove_unused_columns": self.remove_unused_columns,
            "push_to_hub": self.push_to_hub,
            "hub_model_id": self.hub_model_id,
            "rpg_context_length": self.rpg_context_length,
            "include_mechanics": self.include_mechanics,
            "include_narrative": self.include_narrative,
            "include_stats": self.include_stats,
        }
    
    def save(self, path: str):
        """Save configuration to file."""
        config_dict = self.to_dict()
        with open(path, 'w') as f:
            json.dump(config_dict, f, indent=2)
    
    @classmethod
    def load(cls, path: str) -> "TrainingConfig":
        """Load configuration from file."""
        with open(path, 'r') as f:
            config_dict = json.load(f)
        
        return cls(**config_dict)
    
    @classmethod
    def get_default_config(cls) -> "TrainingConfig":
        """Get default configuration optimized for RPG data."""
        return cls(
            model_name="microsoft/DialoGPT-medium",
            max_length=512,
            learning_rate=1e-5,
            batch_size=2,
            num_epochs=5,
            warmup_steps=100,
            eval_steps=200,
            save_steps=400,  # Changed to be multiple of eval_steps
            rpg_context_length=1024,
        )
    
    @classmethod
    def get_large_config(cls) -> "TrainingConfig":
        """Get configuration for larger models."""
        return cls(
            model_name="microsoft/DialoGPT-large",
            max_length=512,  # Reduced from 1024 to save memory
            learning_rate=5e-6,
            batch_size=1,
            num_epochs=3,
            warmup_steps=200,
            eval_steps=100,
            save_steps=100,  # Fixed to be exactly equal to eval_steps
            rpg_context_length=1024,  # Reduced from 2048
            gradient_accumulation_steps=4,  # Added to reduce memory usage
            fp16=True,  # Enable mixed precision to save memory
        )
    
    @classmethod
    def get_memory_optimized_config(cls) -> "TrainingConfig":
        """Get configuration optimized for memory usage (64GB RAM)."""
        return cls(
            model_name="microsoft/DialoGPT-medium",  # Use medium instead of large
            max_length=256,  # Smaller context to save memory
            learning_rate=2e-5,
            batch_size=2,
            num_epochs=3,
            warmup_steps=100,
            eval_steps=50,
            save_steps=50,  # Small save interval
            rpg_context_length=512,
            gradient_accumulation_steps=2,
            fp16=True,  # Enable mixed precision
            dataloader_num_workers=0,  # Reduce memory usage
        )
    
    @classmethod
    def get_fast_config(cls) -> "TrainingConfig":
        """Get configuration for faster training (smaller model)."""
        return cls(
            model_name="microsoft/DialoGPT-small",
            max_length=256,
            learning_rate=3e-5,
            batch_size=8,
            num_epochs=2,
            warmup_steps=50,
            eval_steps=100,
            save_steps=100,  # Changed to be multiple of eval_steps
            rpg_context_length=512,
        )
