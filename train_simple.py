#!/usr/bin/env python3
"""
Simple Training Script for RPGIA Model

This script uses the most basic settings to ensure training works.
"""

import sys
import json
import torch
from pathlib import Path
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    TrainingArguments,
    Trainer,
    DataCollatorForLanguageModeling
)
from datasets import Dataset
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def load_training_data(file_path: str):
    """Load training data from JSONL file."""
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                data.append(json.loads(line))
    return data

def prepare_dataset(data):
    """Prepare dataset for training."""
    # Combine prompt and completion
    texts = []
    for item in data:
        text = f"{item['prompt']} {item['completion']}"
        texts.append(text)
    
    return Dataset.from_dict({"text": texts})

def main():
    print("🚀 Simple RPGIA Training")
    print("=" * 40)
    
    # Check if training data exists
    data_path = "adventures/final_training_data.jsonl"
    if not Path(data_path).exists():
        print(f"❌ Training data not found: {data_path}")
        return
    
    # Load data
    print("📊 Loading training data...")
    data = load_training_data(data_path)
    print(f"✅ Loaded {len(data)} examples")
    
    # Prepare dataset
    print("🔧 Preparing dataset...")
    dataset = prepare_dataset(data)
    
    # Load model and tokenizer
    print("🤖 Loading model...")
    model_name = "microsoft/DialoGPT-small"  # Use smallest model
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(model_name)
    
    # Add padding token if needed
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    print(f"✅ Model loaded: {model_name}")
    print(f"📊 Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Tokenize function
    def tokenize_function(examples):
        return tokenizer(
            examples["text"],
            truncation=True,
            padding=True,
            max_length=128,  # Very short to save memory
            return_tensors=None  # Don't return tensors here
        )
    
    # Tokenize dataset first
    print("🔤 Tokenizing dataset...")
    tokenized_dataset = dataset.map(tokenize_function, batched=True)
    
    # Split tokenized dataset
    train_size = int(0.8 * len(tokenized_dataset))
    eval_size = len(tokenized_dataset) - train_size
    train_dataset, eval_dataset = torch.utils.data.random_split(
        tokenized_dataset, [train_size, eval_size]
    )
    
    print(f"📈 Train: {len(train_dataset)}, Eval: {len(eval_dataset)}")
    
    # Data collator
    data_collator = DataCollatorForLanguageModeling(
        tokenizer=tokenizer,
        mlm=False,  # We're doing causal language modeling
    )
    
    # Training arguments - very simple
    training_args = TrainingArguments(
        output_dir="./models/rpgia-simple",
        overwrite_output_dir=True,
        num_train_epochs=1,  # Just 1 epoch
        per_device_train_batch_size=1,  # Minimal batch size
        per_device_eval_batch_size=1,
        warmup_steps=10,
        logging_steps=5,
        eval_strategy="steps",  # Fixed parameter name
        eval_steps=10,
        save_steps=20,
        save_total_limit=2,
        load_best_model_at_end=False,  # Disable to avoid issues
        fp16=False,  # Disable mixed precision
        dataloader_num_workers=0,  # No multiprocessing
        remove_unused_columns=False,
        report_to=[],  # No wandb/tensorboard
    )
    
    # Create trainer
    print("🏋️ Setting up trainer...")
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_dataset,
        eval_dataset=eval_dataset,
        data_collator=data_collator,
    )
    
    # Start training
    print("🚀 Starting training...")
    try:
        result = trainer.train()
        print("✅ Training completed!")
        print(f"📊 Training loss: {result.training_loss}")
        
        # Save model
        trainer.save_model()
        print("💾 Model saved!")
        
    except Exception as e:
        print(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
