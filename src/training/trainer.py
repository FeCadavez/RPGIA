"""
Main trainer for RPGIA roleplaying AI model.
"""

import os
import logging
import json
from pathlib import Path
from typing import Optional, Dict, Any
from datetime import datetime

import torch
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    EarlyStoppingCallback
)
from datasets import DatasetDict

from .config import TrainingConfig
from .data_loader import TrainingDataLoader

logger = logging.getLogger(__name__)


class ModelTrainer:
    """Main trainer for RPGIA roleplaying AI model."""
    
    def __init__(self, config: TrainingConfig):
        self.config = config
        self.data_loader = TrainingDataLoader(config)
        self.model = None
        self.tokenizer = None
        self.trainer = None
        self.training_args = None
        
        # Setup output directory
        self.output_dir = Path(config.output_dir)
        self.output_dir.mkdir(parents=True, exist_ok=True)
        
        # Setup logging
        self.setup_logging()
    
    def setup_logging(self):
        """Setup logging for training."""
        log_file = self.output_dir / f"training_{datetime.now().strftime('%Y%m%d_%H%M%S')}.log"
        
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler(log_file),
                logging.StreamHandler()
            ]
        )
    
    def load_model_and_tokenizer(self):
        """Load the base model and tokenizer."""
        logger.info(f"Loading model: {self.config.model_name}")
        
        # Load tokenizer
        self.tokenizer = AutoTokenizer.from_pretrained(self.config.model_name)
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Load model
        self.model = AutoModelForCausalLM.from_pretrained(
            self.config.model_name,
            torch_dtype=torch.float16 if self.config.fp16 else torch.float32,
            device_map="auto" if torch.cuda.is_available() else None,
        )
        
        # Resize token embeddings if needed
        self.model.resize_token_embeddings(len(self.tokenizer))
        
        logger.info(f"Model loaded with {self.model.num_parameters():,} parameters")
    
    def prepare_training_args(self) -> TrainingArguments:
        """Prepare training arguments."""
        logger.info("Preparing training arguments...")
        
        self.training_args = TrainingArguments(
            output_dir=str(self.output_dir),
            overwrite_output_dir=True,
            num_train_epochs=self.config.num_epochs,
            per_device_train_batch_size=self.config.batch_size,
            per_device_eval_batch_size=self.config.batch_size,
            gradient_accumulation_steps=self.config.gradient_accumulation_steps,
            learning_rate=self.config.learning_rate,
            weight_decay=self.config.weight_decay,
            warmup_steps=self.config.warmup_steps,
            logging_steps=self.config.logging_steps,
            eval_strategy=self.config.evaluation_strategy,
            eval_steps=self.config.eval_steps,
            save_steps=self.config.save_steps,
            save_total_limit=self.config.save_total_limit,
            load_best_model_at_end=self.config.load_best_model_at_end,
            metric_for_best_model=self.config.metric_for_best_model,
            greater_is_better=self.config.greater_is_better,
            dataloader_num_workers=self.config.dataloader_num_workers,
            remove_unused_columns=self.config.remove_unused_columns,
            fp16=self.config.fp16,
            optim=self.config.optimizer,
            lr_scheduler_type=self.config.scheduler,
            push_to_hub=self.config.push_to_hub,
            hub_model_id=self.config.hub_model_id,
            report_to=[],  # Disable wandb/tensorboard for now
            run_name=f"rpgia-{datetime.now().strftime('%Y%m%d-%H%M%S')}",
        )
        
        return self.training_args
    
    def prepare_datasets(self) -> DatasetDict:
        """Prepare datasets for training."""
        logger.info("Preparing datasets...")
        
        # Load and analyze data
        self.data_loader.print_data_analysis()
        
        # Prepare datasets
        datasets = self.data_loader.prepare_datasets()
        
        return datasets
    
    def setup_trainer(self, datasets: DatasetDict):
        """Setup the trainer with model, data, and arguments."""
        logger.info("Setting up trainer...")
        
        # Get data collator
        data_collator = self.data_loader.get_data_collator()
        
        # Setup callbacks
        callbacks = [
            EarlyStoppingCallback(early_stopping_patience=3),
        ]
        
        # Create trainer
        self.trainer = Trainer(
            model=self.model,
            args=self.training_args,
            train_dataset=datasets["train"],
            eval_dataset=datasets["validation"],
            tokenizer=self.tokenizer,
            data_collator=data_collator,
            callbacks=callbacks,
        )
        
        logger.info("Trainer setup complete")
    
    def train(self) -> Dict[str, Any]:
        """Run the training process."""
        logger.info("Starting training process...")
        
        # Load model and tokenizer
        self.load_model_and_tokenizer()
        
        # Prepare training arguments
        self.prepare_training_args()
        
        # Prepare datasets
        datasets = self.prepare_datasets()
        
        # Setup trainer
        self.setup_trainer(datasets)
        
        # Start training
        logger.info("Beginning training...")
        training_result = self.trainer.train()
        
        # Save final model
        logger.info("Saving final model...")
        self.trainer.save_model()
        self.tokenizer.save_pretrained(self.output_dir)
        
        # Save training results
        self.save_training_results(training_result)
        
        logger.info("Training completed successfully!")
        return training_result
    
    def save_training_results(self, training_result: Dict[str, Any]):
        """Save training results and configuration."""
        results_file = self.output_dir / "training_results.json"
        
        results = {
            "training_result": training_result,
            "config": self.config.to_dict(),
            "training_completed_at": datetime.now().isoformat(),
        }
        
        with open(results_file, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        logger.info(f"Training results saved to {results_file}")
    
    def evaluate(self, test_dataset: Optional[DatasetDict] = None) -> Dict[str, float]:
        """Evaluate the trained model."""
        if self.trainer is None:
            raise ValueError("Trainer not initialized. Run train() first.")
        
        logger.info("Evaluating model...")
        
        if test_dataset is None:
            # Use validation dataset for evaluation
            eval_results = self.trainer.evaluate()
        else:
            # Use provided test dataset
            eval_results = self.trainer.evaluate(test_dataset["test"])
        
        logger.info(f"Evaluation results: {eval_results}")
        return eval_results
    
    def save_model_for_inference(self, save_path: Optional[str] = None):
        """Save model optimized for inference."""
        if save_path is None:
            save_path = self.output_dir / "inference_model"
        
        logger.info(f"Saving model for inference to {save_path}")
        
        # Save model and tokenizer
        self.model.save_pretrained(save_path)
        self.tokenizer.save_pretrained(save_path)
        
        # Save model info
        model_info = {
            "model_name": self.config.model_name,
            "base_model": self.config.model_name,
            "training_data": self.config.training_data_path,
            "training_config": self.config.to_dict(),
            "model_type": "causal_lm",
            "framework": "pytorch",
            "vocab_size": self.tokenizer.vocab_size,
            "max_length": self.config.max_length,
        }
        
        with open(Path(save_path) / "model_info.json", 'w') as f:
            json.dump(model_info, f, indent=2)
        
        logger.info(f"Model saved for inference at {save_path}")
    
    def generate_sample(self, prompt: str, max_length: int = 100) -> str:
        """Generate a sample response from the trained model."""
        if self.model is None or self.tokenizer is None:
            raise ValueError("Model not loaded. Run train() first.")
        
        # Tokenize input
        inputs = self.tokenizer(prompt, return_tensors="pt", truncation=True, max_length=512)
        
        # Generate
        with torch.no_grad():
            outputs = self.model.generate(
                inputs["input_ids"],
                max_length=max_length,
                num_return_sequences=1,
                temperature=0.7,
                do_sample=True,
                pad_token_id=self.tokenizer.eos_token_id,
            )
        
        # Decode
        generated_text = self.tokenizer.decode(outputs[0], skip_special_tokens=True)
        
        return generated_text
    
    def print_training_summary(self):
        """Print a summary of the training setup."""
        print("\n" + "="*60)
        print("RPGIA MODEL TRAINING SUMMARY")
        print("="*60)
        print(f"Base Model: {self.config.model_name}")
        print(f"Training Data: {self.config.training_data_path}")
        print(f"Output Directory: {self.output_dir}")
        print(f"Batch Size: {self.config.batch_size}")
        print(f"Learning Rate: {self.config.learning_rate}")
        print(f"Epochs: {self.config.num_epochs}")
        print(f"Max Length: {self.config.max_length}")
        print(f"Mixed Precision: {self.config.fp16}")
        print("="*60 + "\n")
