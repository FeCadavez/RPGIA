#!/usr/bin/env python3
"""
Ultra-Simple Training Script for RPGIA Model

This script uses the most basic approach possible to ensure training works.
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

def load_and_prepare_data(file_path: str):
    """Load and prepare training data with very short sequences."""
    data = []
    with open(file_path, 'r', encoding='utf-8') as f:
        for line in f:
            if line.strip():
                item = json.loads(line)
                # Combine prompt and completion, but limit length
                text = f"{item['prompt']} {item['completion']}"
                # Truncate to first 200 characters to avoid memory issues
                text = text[:200]
                data.append({"text": text})
    
    return data

def main():
    print("🚀 Ultra-Simple RPGIA Training")
    print("=" * 40)
    
    # Check if training data exists
    data_path = "adventures/final_training_data.jsonl"
    if not Path(data_path).exists():
        print(f"❌ Training data not found: {data_path}")
        return
    
    # Load and prepare data
    print("📊 Loading and preparing training data...")
    data = load_and_prepare_data(data_path)
    print(f"✅ Prepared {len(data)} examples")
    
    # Create dataset
    dataset = Dataset.from_list(data)
    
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
    
    # Simple tokenization function
    def tokenize_function(examples):
        # Tokenize with very short max length
        return tokenizer(
            examples["text"],
            truncation=True,
            padding=True,
            max_length=64,  # Very short to avoid issues
            return_tensors=None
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
        mlm=False,
    )
    
    # Ultra-simple training arguments
    training_args = TrainingArguments(
        output_dir="./models/rpgia-ultra-simple",
        overwrite_output_dir=True,
        num_train_epochs=1,
        per_device_train_batch_size=1,
        per_device_eval_batch_size=1,
        warmup_steps=5,
        logging_steps=2,
        eval_strategy="steps",
        eval_steps=5,
        save_steps=10,
        save_total_limit=1,
        load_best_model_at_end=False,
        fp16=False,
        dataloader_num_workers=0,
        remove_unused_columns=False,
        report_to=[],
        gradient_accumulation_steps=1,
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
        
        # Test generation
        print("🧪 Testing generation...")
        test_input = tokenizer("Combat Rule:", return_tensors="pt", max_length=64, truncation=True, padding=True)
        with torch.no_grad():
            output = model.generate(
                test_input["input_ids"],
                max_length=100,
                num_return_sequences=1,
                temperature=0.7,
                do_sample=True,
                pad_token_id=tokenizer.eos_token_id
            )
        generated_text = tokenizer.decode(output[0], skip_special_tokens=True)
        print(f"Generated: {generated_text}")
        
    except Exception as e:
        print(f"❌ Training failed: {e}")
        import traceback
        traceback.print_exc()

if __name__ == "__main__":
    main()
