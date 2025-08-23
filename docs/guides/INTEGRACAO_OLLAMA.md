# 🎲 Integração Ollama + RPGIA

Este documento descreve a integração completa entre o RPGIA e o Ollama para geração automática de conteúdo RPG.

## 🚀 Visão Geral

A integração Ollama + RPGIA permite que o sistema gere automaticamente:
- **NPCs dinâmicos** com stats e backgrounds
- **Quest hooks** e missões envolventes
- **Descrições de locais** e cenários
- **Regras de combate** personalizadas
- **Itens mágicos** e tesouros
- **Encontros** e desafios
- **Puzzles** e enigmas

## 📋 Pré-requisitos

### 1. Ollama Instalado
```bash
# Instalar Ollama (se ainda não tiver)
# Windows: Baixar de https://ollama.ai
# Linux/Mac: curl -fsSL https://ollama.ai/install.sh | sh
```

### 2. Modelo Llama2 Baixado
```bash
# Baixar o modelo Llama2 13B (recomendado)
ollama pull llama2:13b

# Verificar modelos disponíveis
ollama list
```

### 3. Dependências Python
```bash
pip install -r requirements.txt
```

## 🔧 Configuração

### 1. Arquivo de Configuração
Certifique-se de que o `config.env` está configurado:
```env
# Configurações do Ollama
OLLAMA_HOST=http://localhost
OLLAMA_PORT=11434
```

### 2. Iniciar o Ollama
```bash
# Iniciar o servidor Ollama
ollama serve
```

## 🎯 Como Usar

### 1. Teste do Sistema Principal
```bash
python src/main.py
```
Este comando testa:
- ✅ Conexão com banco de dados
- ✅ Conexão com Ollama
- ✅ Geração de conteúdo RPG

### 2. Demonstração Interativa
```bash
python demo_ollama_rpgia.py
```
Oferece um menu interativo com:
- Geração básica de conteúdo
- Funções especializadas
- Gerenciador de conteúdo
- Modo interativo

### 3. Uso Programático

#### Gerador Básico
```python
from src.ollama_integration import OllamaRPGGenerator

# Criar gerador
generator = OllamaRPGGenerator()

# Gerar conteúdo
result = generator.generate_rpg_content("Create a magical sword description")
print(result)
```

#### Gerenciador de Conteúdo
```python
from src.ollama_integration import RPGIAContentManager

# Inicializar gerenciador
manager = RPGIAContentManager()
manager.initialize()

# Criar NPC
npc = manager.create_npc(role="wizard", personality="mysterious")
print(npc)

# Criar quest hook
quest = manager.create_adventure_hook(theme="mystery", setting="desert")
print(quest)
```

#### Função Rápida
```python
from src.ollama_integration import quick_generate

# Geração rápida
result = quick_generate("Describe a dragon's lair")
print(result)
```

## 🎲 Funcionalidades Disponíveis

### OllamaRPGGenerator
- `generate_rpg_content(prompt, max_tokens=500, temperature=0.8)`
- `generate_combat_rule(description="")`
- `generate_npc_stats(npc_type="warrior", level=1)`
- `generate_spell_description(spell_name="fireball", level=3)`
- `generate_monster_stats(monster_type="dragon")`
- `generate_quest_hook(setting="fantasy village")`
- `generate_location_description(location_type="tavern")`
- `generate_magic_item(item_type="sword")`

### RPGIAContentManager
- `create_adventure_hook(theme="mystery", setting="fantasy")`
- `create_npc(role="merchant", personality="friendly")`
- `create_encounter(difficulty="medium", environment="forest")`
- `create_puzzle(theme="ancient ruins")`
- `create_treasure(rarity="uncommon")`
- `create_location_description(location_type="tavern")`
- `create_magic_item(item_type="sword")`

## 📊 Exemplos de Uso

### Criando um NPC Completo
```python
manager = RPGIAContentManager()
manager.initialize()

npc = manager.create_npc(
    role="blacksmith", 
    personality="grumpy"
)
```

**Resultado:**
```
Name: Thorgar Ironfist
Race: Dwarf
Class: Artisan (Blacksmith)
Level: 3

STR: 16 (+3) | DEX: 12 (+1) | CON: 14 (+2)
INT: 10 (+0) | WIS: 8 (-1) | CHA: 6 (-2)

Background: Thorgar is a grumpy dwarf blacksmith who has been crafting weapons for 50 years...
```

### Criando um Quest Hook
```python
quest = manager.create_adventure_hook(
    theme="mystery", 
    setting="desert oasis"
)
```

**Resultado:**
```
"The Vanishing Caravan"

A merchant caravan traveling through the scorching desert has disappeared without a trace...
```

### Criando um Encontro
```python
encounter = manager.create_encounter(
    difficulty="hard", 
    environment="cave"
)
```

**Resultado:**
```
"The Cave Ambush"

The party enters a dark cave system when suddenly...
```

## 🔧 Personalização

### Ajustando Parâmetros
```python
# Gerador com parâmetros personalizados
generator = OllamaRPGGenerator(
    model_name="llama2:13b",  # Modelo específico
    base_url="http://localhost:11434"  # URL personalizada
)

# Geração com parâmetros específicos
result = generator.generate_rpg_content(
    prompt="Create a magical forest",
    max_tokens=800,  # Mais tokens = resposta mais longa
    temperature=0.9  # Mais criativo (0.0-1.0)
)
```

### Prompts Personalizados
```python
# Prompt específico para D&D 5e
prompt = """
Create a D&D 5e monster stat block for a:
- CR 5 creature
- Aquatic environment
- With magical abilities
"""

result = generator.generate_rpg_content(prompt)
```

## 🚨 Solução de Problemas

### Ollama não conecta
```bash
# Verificar se o Ollama está rodando
ollama list

# Reiniciar o Ollama
ollama serve
```

### Modelo não encontrado
```bash
# Baixar o modelo necessário
ollama pull llama2:13b

# Verificar modelos disponíveis
ollama list
```

### Erro de memória
- Use um modelo menor: `llama2:7b`
- Reduza `max_tokens` nas chamadas
- Feche outros aplicativos que usam muita RAM

### Respostas muito lentas
- Use `temperature=0.7` para respostas mais rápidas
- Reduza `max_tokens`
- Considere usar um modelo menor

## 📈 Performance

### Modelos Recomendados
- **llama2:13b** - Melhor qualidade, mais lento
- **llama2:7b** - Boa qualidade, mais rápido
- **deepseek-coder:6.7b** - Para conteúdo técnico

### Otimizações
```python
# Para respostas rápidas
generator.generate_rpg_content(
    prompt="Quick description",
    max_tokens=200,
    temperature=0.7
)

# Para conteúdo detalhado
generator.generate_rpg_content(
    prompt="Detailed description",
    max_tokens=800,
    temperature=0.9
)
```

## 🔮 Próximos Passos

1. **Integração com UI**: Criar interface gráfica
2. **Fine-tuning**: Treinar modelo específico para RPG
3. **Cache**: Implementar cache de respostas
4. **Múltiplos modelos**: Suporte a diferentes modelos
5. **Templates**: Sistema de templates para prompts

## 📝 Logs e Debug

```python
import logging

# Ativar logs detalhados
logging.basicConfig(level=logging.DEBUG)

# Ver logs de conexão e geração
generator = OllamaRPGGenerator()
generator.test_connection()
```

## 🎉 Conclusão

A integração Ollama + RPGIA está **totalmente funcional** e pronta para uso! 

**Status atual:**
- ✅ Banco de dados conectado
- ✅ Ollama funcionando
- ✅ Geração de conteúdo RPG ativa
- ✅ Todas as funcionalidades testadas

O sistema agora pode gerar automaticamente todo o conteúdo necessário para uma sessão de RPG, tornando a experiência muito mais dinâmica e envolvente!

