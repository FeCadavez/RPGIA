# RPGIA - Sistema de RPG Solo com IA

Sistema completo de RPG Solo que combina regras de jogo, narrativa gerada por IA e persistência de dados.

## Arquitetura do Sistema

### Componentes Principais

1. **Backend Python** (`src/`)
   - `core/` - Lógica de regras e cálculos
   - `character/` - Gerenciamento de fichas de personagem
   - `dice/` - Sistema de rolagens de dados
   - `narrative/` - Integração com LLM para narrativas
   - `database/` - Camada de acesso a dados

2. **Banco de Dados PostgreSQL** (`database/`)
   - Schema para personagens, histórico, NPCs e mundo
   - Migrações e scripts de inicialização

3. **Integração LLM** (`src/narrative/`)
   - Conecta com Ollama para geração de narrativas
   - Contexto baseado em dados do banco

4. **Orquestração** (`src/`)
   - Pipeline principal que coordena todos os módulos

## Estrutura de Diretórios

```
RPGIA/
├── src/
│   ├── core/           # Lógica central de regras
│   ├── character/      # Gerenciamento de personagens
│   ├── dice/          # Sistema de dados
│   ├── narrative/     # Integração LLM
│   ├── database/      # Acesso a dados
│   ├── ui/            # Interface gráfica (Textual)
│   └── main.py        # Ponto de entrada
├── database/
│   ├── schema.sql     # Schema inicial
│   ├── migrations/    # Migrações futuras
│   └── init.sql       # Script de inicialização
├── tests/             # Testes unitários
├── config/            # Configurações
├── requirements.txt   # Dependências Python
├── run_ui.py          # Script para executar interface gráfica
├── rpgia.css          # Estilos da interface
└── README.md         # Este arquivo
```

## Pré-requisitos

- Python 3.8+
- PostgreSQL 12+
- Ollama (já instalado)
- Windows 10/11

## Instalação

1. **Clone o repositório**
```powershell
git clone <repository-url>
cd RPGIA
```

2. **Instale as dependências Python**
```powershell
pip install -r requirements.txt
```

3. **Configure o banco PostgreSQL**
```powershell
# Execute o script de inicialização
psql -U postgres -f database/init.sql
```

4. **Configure as variáveis de ambiente**
```powershell
# Crie um arquivo .env baseado no .env.example
copy .env.example .env
# Edite o arquivo .env com suas configurações
```

5. **Teste a instalação**
```powershell
python src/main.py
```

## Uso

### Interface Gráfica (Recomendado)
```powershell
python run_ui.py
```

### Execução Básica
```powershell
python src/main_simple.py
```

### Testes
```powershell
python -m pytest tests/
python src/test_ui.py
```

### Controles da Interface Gráfica
- **F1** - Tela Principal
- **F2** - Tela de Combate
- **F3** - Tela de Inventário
- **Ctrl+Q** - Sair
- **Tab** - Navegar entre elementos
- **Enter** - Ativar botões/campos
- **Setas** - Navegar em tabelas

## Desenvolvimento

### Adicionando Novas Funcionalidades
1. Crie módulos na pasta `src/` apropriada
2. Adicione testes em `tests/`
3. Atualize a documentação
4. Execute os testes antes do commit

### Estrutura de Módulos
Cada módulo deve seguir o padrão:
- `__init__.py` - Interface pública
- `models.py` - Classes de dados
- `logic.py` - Lógica de negócio
- `tests/` - Testes específicos

## Licença

MIT License - veja LICENSE para detalhes.
