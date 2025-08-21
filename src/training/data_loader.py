"""
Data loader for RPGIA training data.
"""

import json
import logging
from pathlib import Path
from typing import List, Dict, Any, Optional, Tuple
from datasets import Dataset, DatasetDict
from transformers import AutoTokenizer
import torch
from .config import TrainingConfig

logger = logging.getLogger(__name__)


class TrainingDataLoader:
    """Loads and prepares training data for RPGIA model training."""
    
    def __init__(self, config: TrainingConfig):
        self.config = config
        self.tokenizer = None
        self.datasets = None
    
    def load_data(self) -> DatasetDict:
        """Load training data from JSONL file."""
        logger.info(f"Loading training data from {self.config.training_data_path}")
        
        if not Path(self.config.training_data_path).exists():
            raise FileNotFoundError(f"Training data file not found: {self.config.training_data_path}")
        
        # Load JSONL data
        data = []
        with open(self.config.training_data_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    data.append(json.loads(line))
        
        logger.info(f"Loaded {len(data)} training examples")
        
        # Convert to HuggingFace dataset
        dataset = Dataset.from_list(data)
        
        # Split into train/validation/test
        splits = dataset.train_test_split(
            test_size=self.config.validation_split + self.config.test_split,
            seed=42
        )
        
        if self.config.test_split > 0:
            test_val_size = self.config.test_split / (self.config.validation_split + self.config.test_split)
            val_test_splits = splits['test'].train_test_split(
                test_size=test_val_size,
                seed=42
            )
            datasets = DatasetDict({
                'train': splits['train'],
                'validation': val_test_splits['train'],
                'test': val_test_splits['test']
            })
        else:
            datasets = DatasetDict({
                'train': splits['train'],
                'validation': splits['test']
            })
        
        self.datasets = datasets
        logger.info(f"Dataset splits: {len(datasets['train'])} train, {len(datasets['validation'])} validation")
        
        return datasets
    
    def load_tokenizer(self) -> AutoTokenizer:
        """Load and configure tokenizer."""
        logger.info(f"Loading tokenizer for model: {self.config.model_name}")
        
        self.tokenizer = AutoTokenizer.from_pretrained(self.config.model_name)
        
        # Add padding token if not present
        if self.tokenizer.pad_token is None:
            self.tokenizer.pad_token = self.tokenizer.eos_token
        
        # Set padding side
        self.tokenizer.padding_side = "left"
        
        logger.info(f"Tokenizer loaded with vocab size: {self.tokenizer.vocab_size}")
        return self.tokenizer
    
    def preprocess_function(self, examples: Dict[str, Any]) -> Dict[str, Any]:
        """Preprocess examples for training."""
        if self.tokenizer is None:
            raise ValueError("Tokenizer not loaded. Call load_tokenizer() first.")
        
        # Combine prompt and completion
        texts = []
        for prompt, completion in zip(examples['prompt'], examples['completion']):
            # Format for RPG training
            formatted_text = f"{prompt}: {completion}"
            texts.append(formatted_text)
        
        # Tokenize
        tokenized = self.tokenizer(
            texts,
            truncation=self.config.truncation,
            padding=self.config.padding,
            max_length=self.config.max_length,
            return_tensors="pt"
        )
        
        # Set labels to input_ids for causal language modeling
        tokenized["labels"] = tokenized["input_ids"].clone()
        
        return tokenized
    
    def prepare_datasets(self) -> DatasetDict:
        """Prepare datasets for training."""
        if self.datasets is None:
            self.load_data()
        
        if self.tokenizer is None:
            self.load_tokenizer()
        
        logger.info("Preprocessing datasets...")
        
        # Apply preprocessing to all splits
        processed_datasets = {}
        for split_name, dataset in self.datasets.items():
            logger.info(f"Processing {split_name} split...")
            processed_dataset = dataset.map(
                self.preprocess_function,
                batched=True,
                remove_columns=dataset.column_names,
                desc=f"Processing {split_name}"
            )
            processed_datasets[split_name] = processed_dataset
        
        return DatasetDict(processed_datasets)
    
    def get_data_collator(self):
        """Get data collator for training."""
        from transformers import DataCollatorForLanguageModeling
        
        return DataCollatorForLanguageModeling(
            tokenizer=self.tokenizer,
            mlm=False,  # We're doing causal language modeling, not masked
        )
    
    def analyze_data(self) -> Dict[str, Any]:
        """Analyze the training data."""
        if self.datasets is None:
            self.load_data()
        
        analysis = {
            "total_examples": len(self.datasets['train']) + len(self.datasets['validation']),
            "train_examples": len(self.datasets['train']),
            "validation_examples": len(self.datasets['validation']),
            "prompt_types": {},
            "avg_completion_length": 0,
            "max_completion_length": 0,
            "min_completion_length": float('inf'),
        }
        
        # Analyze prompt types
        completion_lengths = []
        
        # Analyze train dataset
        for example in self.datasets['train']:
            prompt_type = example['prompt']
            analysis["prompt_types"][prompt_type] = analysis["prompt_types"].get(prompt_type, 0) + 1
            
            completion_length = len(example['completion'].split())
            completion_lengths.append(completion_length)
        
        # Analyze validation dataset
        for example in self.datasets['validation']:
            prompt_type = example['prompt']
            analysis["prompt_types"][prompt_type] = analysis["prompt_types"].get(prompt_type, 0) + 1
            
            completion_length = len(example['completion'].split())
            completion_lengths.append(completion_length)
        
        if completion_lengths:
            analysis["avg_completion_length"] = sum(completion_lengths) / len(completion_lengths)
            analysis["max_completion_length"] = max(completion_lengths)
            analysis["min_completion_length"] = min(completion_lengths)
        
        return analysis
    
    def print_data_analysis(self):
        """Print data analysis to console."""
        analysis = self.analyze_data()
        
        print("\n" + "="*50)
        print("TRAINING DATA ANALYSIS")
        print("="*50)
        print(f"Total examples: {analysis['total_examples']}")
        print(f"Train examples: {analysis['train_examples']}")
        print(f"Validation examples: {analysis['validation_examples']}")
        print(f"\nPrompt types:")
        for prompt_type, count in analysis['prompt_types'].items():
            percentage = (count / analysis['total_examples']) * 100
            print(f"  {prompt_type}: {count} ({percentage:.1f}%)")
        print(f"\nCompletion length statistics:")
        print(f"  Average: {analysis['avg_completion_length']:.1f} words")
        print(f"  Min: {analysis['min_completion_length']} words")
        print(f"  Max: {analysis['max_completion_length']} words")
        print("="*50 + "\n")
