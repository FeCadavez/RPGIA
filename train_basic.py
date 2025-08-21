#!/usr/bin/env python3
"""
Basic Training Script for RPGIA Model

This script uses a manual training loop to avoid all the complex issues.
"""

import sys
import json
import torch
import torch.nn as nn
from pathlib import Path
from transformers import (
    AutoModelForCausalLM,
    AutoTokenizer,
    get_linear_schedule_with_warmup
)
from torch.optim import AdamW
import logging
from tqdm import tqdm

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
                # Truncate to first 100 characters to avoid memory issues
                text = text[:100]
                data.append(text)
    
    return data

def main():
    print("🚀 Basic RPGIA Training")
    print("=" * 40)
    
    # Check if training data exists
    data_path = "adventures/final_training_data.jsonl"
    if not Path(data_path).exists():
        print(f"❌ Training data not found: {data_path}")
        return
    
    # Load and prepare data
    print("📊 Loading and preparing training data...")
    texts = load_and_prepare_data(data_path)
    print(f"✅ Prepared {len(texts)} examples")
    
    # Load model and tokenizer
    print("🤖 Loading model...")
    model_name = "microsoft/DialoGPT-large"
    tokenizer = AutoTokenizer.from_pretrained(model_name)
    model = AutoModelForCausalLM.from_pretrained(model_name)
    
    # Add padding token if needed
    if tokenizer.pad_token is None:
        tokenizer.pad_token = tokenizer.eos_token
    
    print(f"✅ Model loaded: {model_name}")
    print(f"📊 Model parameters: {sum(p.numel() for p in model.parameters()):,}")
    
    # Tokenize all texts
    print("🔤 Tokenizing data...")
    tokenized_texts = []
    for text in texts:
        tokens = tokenizer(
            text,
            truncation=True,
            padding=True,
            max_length=32,  # Very short
            return_tensors="pt"
        )
        tokenized_texts.append(tokens)
    
    print(f"✅ Tokenized {len(tokenized_texts)} examples")
    
    # Split data
    train_size = int(0.8 * len(tokenized_texts))
    train_data = tokenized_texts[:train_size]
    eval_data = tokenized_texts[train_size:]
    
    print(f"📈 Train: {len(train_data)}, Eval: {len(eval_data)}")
    
    # Setup training
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model.to(device)
    model.train()
    
    optimizer = AdamW(model.parameters(), lr=1e-4)
    criterion = nn.CrossEntropyLoss()
    
    # Training loop
    print("🚀 Starting training...")
    num_epochs = 1
    
    for epoch in range(num_epochs):
        print(f"📚 Epoch {epoch + 1}/{num_epochs}")
        
        total_loss = 0
        progress_bar = tqdm(train_data, desc="Training")
        
        for i, batch in enumerate(progress_bar):
            # Move batch to device
            input_ids = batch["input_ids"].to(device)
            attention_mask = batch["attention_mask"].to(device)
            
            # Forward pass
            outputs = model(input_ids=input_ids, attention_mask=attention_mask)
            logits = outputs.logits
            
            # Calculate loss (shift by 1 for next token prediction)
            shift_logits = logits[..., :-1, :].contiguous()
            shift_labels = input_ids[..., 1:].contiguous()
            
            loss = criterion(shift_logits.view(-1, shift_logits.size(-1)), shift_labels.view(-1))
            
            # Backward pass
            optimizer.zero_grad()
            loss.backward()
            optimizer.step()
            
            total_loss += loss.item()
            progress_bar.set_postfix({"loss": f"{loss.item():.4f}"})
            
            # Print progress every 10 steps
            if (i + 1) % 10 == 0:
                print(f"Step {i + 1}/{len(train_data)}, Loss: {loss.item():.4f}")
        
        avg_loss = total_loss / len(train_data)
        print(f"✅ Epoch {epoch + 1} completed. Average loss: {avg_loss:.4f}")
    
    # Save model
    print("💾 Saving model...")
    output_dir = "./models/rpgia-basic"
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    model.save_pretrained(output_dir)
    tokenizer.save_pretrained(output_dir)
    print(f"✅ Model saved to {output_dir}")
    
    # Test generation
    print("🧪 Testing generation...")
    model.eval()
    test_input = tokenizer("Combat Rule:", return_tensors="pt", max_length=32, truncation=True, padding=True)
    test_input = {k: v.to(device) for k, v in test_input.items()}
    
    with torch.no_grad():
        output = model.generate(
            test_input["input_ids"],
            max_length=50,
            num_return_sequences=1,
            temperature=0.7,
            do_sample=True,
            pad_token_id=tokenizer.eos_token_id
        )
    
    generated_text = tokenizer.decode(output[0], skip_special_tokens=True)
    print(f"Generated: {generated_text}")
    
    print("🎉 Training completed successfully!")

if __name__ == "__main__":
    main()
