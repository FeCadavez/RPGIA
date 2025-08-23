# RPGIA Model Training Guide

This guide will help you train a custom roleplaying AI model using the processed adventure data.

## 🚀 Quick Start

### 1. Install Training Dependencies

```bash
pip install -r requirements_training.txt
```

### 2. Verify Training Data

Make sure you have processed training data:

```bash
python adventures/final_training_processor.py
```

### 3. Quick Training Test

Run a quick training test to verify everything works:

```bash
python train_quick.py
```

### 4. Full Training

Run the full training with your preferred configuration:

```bash
# Fast training (recommended for testing)
python train_rpgia_model.py --config fast

# Default training (balanced)
python train_rpgia_model.py --config default

# Large model training (requires more resources)
python train_rpgia_model.py --config large
```

## 📊 Training Configurations

### Fast Configuration
- **Model**: DialoGPT-small (117M parameters)
- **Batch Size**: 8
- **Epochs**: 2
- **Max Length**: 256 tokens
- **Use Case**: Quick testing and development

### Default Configuration
- **Model**: DialoGPT-medium (345M parameters)
- **Batch Size**: 2
- **Epochs**: 5
- **Max Length**: 512 tokens
- **Use Case**: Balanced performance and training time

### Large Configuration
- **Model**: DialoGPT-large (774M parameters)
- **Batch Size**: 1
- **Epochs**: 3
- **Max Length**: 1024 tokens
- **Use Case**: Best quality (requires more GPU memory)

## 🎯 Training Options

### Basic Training
```bash
python train_rpgia_model.py --config default
```

### Custom Parameters
```bash
python train_rpgia_model.py \
    --config default \
    --epochs 10 \
    --batch-size 4 \
    --learning-rate 1e-5
```

### Data Analysis Only
```bash
python train_rpgia_model.py --analyze-only
```

### Test Generation After Training
```bash
python train_rpgia_model.py --config fast --test-generation
```

## 📁 Output Structure

After training, you'll find:

```
models/rpgia-trained/
├── config.json              # Model configuration
├── pytorch_model.bin        # Trained model weights
├── tokenizer.json          # Tokenizer
├── training_results.json   # Training metrics
├── training_*.log          # Training logs
└── inference_model/        # Optimized for inference
    ├── model_info.json
    ├── config.json
    ├── pytorch_model.bin
    └── tokenizer.json
```

## 🔧 System Requirements

### Minimum Requirements
- **RAM**: 8GB
- **GPU**: 4GB VRAM (for fast config)
- **Storage**: 5GB free space

### Recommended Requirements
- **RAM**: 16GB+
- **GPU**: 8GB+ VRAM (for default/large configs)
- **Storage**: 10GB+ free space

### GPU Support
The training automatically detects and uses:
- CUDA GPUs (NVIDIA)
- MPS (Apple Silicon)
- CPU (fallback)

## 📈 Monitoring Training

### Logs
Training logs are saved to `models/rpgia-trained/training_*.log`

### Metrics
Key metrics to monitor:
- **Training Loss**: Should decrease over time
- **Validation Loss**: Should be close to training loss
- **Learning Rate**: Automatically scheduled

### Early Stopping
Training automatically stops if validation loss doesn't improve for 3 epochs.

## 🧪 Testing Your Model

### Quick Test
```python
from transformers import AutoModelForCausalLM, AutoTokenizer

# Load your trained model
model_path = "models/rpgia-trained/inference_model"
model = AutoModelForCausalLM.from_pretrained(model_path)
tokenizer = AutoTokenizer.from_pretrained(model_path)

# Generate text
prompt = "Combat Rule:"
inputs = tokenizer(prompt, return_tensors="pt")
outputs = model.generate(inputs["input_ids"], max_length=100)
print(tokenizer.decode(outputs[0], skip_special_tokens=True))
```

### Integration with RPGIA
The trained model can be integrated into the main RPGIA system for:
- NPC dialogue generation
- Combat rule explanations
- Narrative descriptions
- Spell descriptions

## 🔍 Troubleshooting

### Common Issues

**Out of Memory Error**
```bash
# Reduce batch size
python train_rpgia_model.py --config fast --batch-size 2
```

**Training Data Not Found**
```bash
# Process data first
python adventures/final_training_processor.py
```

**Slow Training**
- Use `--config fast` for quicker training
- Reduce `--epochs` for testing
- Ensure GPU is being used

### Performance Tips

1. **Use GPU**: Ensure CUDA is available
2. **Mixed Precision**: Enabled by default (fp16)
3. **Gradient Accumulation**: Automatically configured
4. **Early Stopping**: Prevents overfitting

## 📊 Expected Results

### Training Time Estimates
- **Fast Config**: 10-30 minutes
- **Default Config**: 1-3 hours
- **Large Config**: 3-8 hours

### Quality Expectations
- **Fast Config**: Basic RPG knowledge, simple responses
- **Default Config**: Good RPG knowledge, coherent responses
- **Large Config**: Comprehensive RPG knowledge, detailed responses

## 🔄 Iterative Training

### Improving Your Model

1. **Add More Data**: Process additional adventure PDFs
2. **Adjust Hyperparameters**: Try different learning rates
3. **Increase Training Time**: More epochs or larger model
4. **Fine-tune Prompts**: Adjust the prompt format in data processing

### Continuous Training
```bash
# Train on additional data
python train_rpgia_model.py \
    --config default \
    --data-path adventures/expanded_training_data.jsonl
```

## 📚 Advanced Usage

### Custom Model Architecture
Modify `src/training/config.py` to use different base models:
- GPT-2 variants
- BLOOM models
- Custom models

### Parameter Efficient Fine-tuning
Enable LoRA or QLoRA for memory-efficient training:
```python
# In config.py
use_peft = True
lora_r = 16
lora_alpha = 32
```

### Distributed Training
For multi-GPU training, the trainer automatically handles:
- Data parallelism
- Gradient synchronization
- Mixed precision training

## 🎉 Next Steps

After successful training:

1. **Test the model** with various RPG scenarios
2. **Integrate with RPGIA** main system
3. **Deploy for inference** using Ollama or similar
4. **Share your model** with the community

## 📞 Support

If you encounter issues:

1. Check the training logs in `models/rpgia-trained/`
2. Verify your system meets the requirements
3. Try the quick training test first
4. Check the troubleshooting section above

Happy training! 🎲🤖

