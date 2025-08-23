# 🎮 Guia de Uso - Sistema RPGIA

## ✅ **Status Atual: FUNCIONANDO!**

O sistema RPGIA está funcionando perfeitamente com a versão simplificada. Todos os componentes principais estão operacionais:

- ✅ **Python 3.13.7** - Funcionando
- ✅ **Arquivos de Dados JSON** - Criados e funcionando
- ✅ **Ollama LLM** - Conectado com modelo gpt-oss:20b
- ✅ **Interface Rich** - Funcionando com cores e tabelas

## 🚀 **Como Usar o Sistema**

### 1. **Executar o Sistema**
```powershell
python src/main_simple.py
```

### 2. **Estrutura de Dados Criada**
O sistema criou automaticamente a pasta `data/` com os seguintes arquivos:

- `characters.json` - Personagens do jogador (vazio, pronto para uso)
- `npcs.json` - NPCs do mundo (1 NPC: Gareth, o Taverneiro)
- `locations.json` - Locações (1 local: Taverna do Dragão Dourado)
- `items.json` - Itens disponíveis (3 itens básicos)
- `game_history.json` - Histórico de jogo (vazio, pronto para uso)

### 3. **Componentes Disponíveis**

#### 🤖 **Ollama LLM**
- **Modelo**: gpt-oss:20b (12.8 GB)
- **Status**: Conectado e funcionando
- **Uso**: Para gerar narrativas, diálogos e descrições

#### 📁 **Sistema de Arquivos**
- **Formato**: JSON simples e legível
- **Vantagem**: Não requer banco de dados
- **Portabilidade**: Fácil de fazer backup e mover

## 🎯 **Próximos Passos de Desenvolvimento**

### **Fase 1: Sistema Básico (Atual)**
- ✅ Estrutura de dados JSON
- ✅ Conexão com Ollama
- ✅ Interface de terminal rica
- ✅ Dados iniciais do mundo

### **Fase 2: Funcionalidades Core**
1. **Sistema de Personagens**
   - Criação de personagens
   - Atributos e habilidades
   - Progressão de nível

2. **Sistema de Dados**
   - Rolagens de dados virtuais
   - Cálculos de combate
   - Mecânicas de jogo

3. **Sistema de Narrativa**
   - Geração de descrições
   - Diálogos com NPCs
   - Eventos aleatórios

### **Fase 3: Interface de Jogo**
1. **Menu Principal**
   - Criar/gerenciar personagens
   - Iniciar sessão de jogo
   - Ver histórico

2. **Sessão de Jogo**
   - Comandos de ação
   - Interação com NPCs
   - Exploração de locações

## 🔧 **Configuração Avançada**

### **Arquivo de Configuração**
Edite `config.env` para personalizar:

```env
# Configurações do Ollama
OLLAMA_HOST=http://localhost
OLLAMA_PORT=11434
OLLAMA_MODEL=gpt-oss:20b

# Configurações de Jogo
DEFAULT_CHARACTER_CLASS=fighter
STARTING_LOCATION=Taverna do Dragão Dourado

# Configurações de Narrativa
NARRATIVE_STYLE=fantasy
STORY_TONE=adventure
MAX_NARRATIVE_LENGTH=500
```

### **Adicionando Conteúdo**
Você pode editar diretamente os arquivos JSON para adicionar:

- **Novos NPCs** em `data/npcs.json`
- **Novas Locações** em `data/locations.json`
- **Novos Itens** em `data/items.json`

## 🎲 **Exemplo de Uso Futuro**

```python
# Exemplo de como será usado
from src.character import CharacterManager
from src.dice import DiceSystem
from src.narrative import NarrativeGenerator

# Criar personagem
char_manager = CharacterManager()
character = char_manager.create_character("Aragorn", "ranger")

# Rolar dados
dice = DiceSystem()
result = dice.roll("1d20+5")  # Teste de habilidade

# Gerar narrativa
narrative = NarrativeGenerator()
story = narrative.generate_description(
    character=character,
    action="exploration",
    location="Taverna do Dragão Dourado"
)
```

## 📋 **Comandos Úteis**

### **Desenvolvimento**
```powershell
# Executar sistema
python src/main_simple.py

# Executar testes
python -m pytest tests/

# Formatar código
black src/

# Verificar tipos
mypy src/
```

### **Manutenção**
```powershell
# Fazer backup dos dados
copy data\*.json backup\

# Restaurar dados
copy backup\*.json data\

# Limpar histórico
echo [] > data\game_history.json
```

## 🎉 **Conclusão**

O sistema RPGIA está **funcionando perfeitamente** com:

- ✅ **Arquitetura modular** pronta para expansão
- ✅ **Dados persistentes** em JSON
- ✅ **Integração com IA** via Ollama
- ✅ **Interface rica** e responsiva
- ✅ **Estrutura escalável** para novas funcionalidades

**Próximo passo**: Desenvolver os módulos de personagens, dados e narrativa para criar uma experiência de jogo completa!

---

*Sistema desenvolvido com ❤️ para RPG Solo com IA*

