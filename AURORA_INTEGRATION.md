# Integração com Aurora Builder

Este documento explica como usar a integração do sistema RPGIA com o Aurora Builder, um aplicativo popular para criação de personagens de D&D 5e.

## Visão Geral

A integração permite:
- Ler arquivos XML (.dnd5e) do Aurora Builder
- Converter personagens para o formato do RPGIA
- Sincronizar dados automaticamente
- Criar NPCs a partir de personagens do Aurora
- Manter histórico de sincronizações

## Estrutura do Módulo

```
src/aurora/
├── __init__.py          # Exportações do módulo
├── models.py            # Modelos de dados do Aurora
├── parser.py            # Parser XML do Aurora Builder
└── integrator.py        # Integrador com o sistema RPGIA
```

## Modelos de Dados

### AuroraCharacter
Representa um personagem completo do Aurora Builder:

```python
@dataclass
class AuroraCharacter:
    name: str                    # Nome do personagem
    character_id: str           # ID único
    player_name: str            # Nome do jogador
    level: int                  # Nível
    experience: int             # Experiência
    ability_scores: AuroraAbilityScores  # Atributos
    race: AuroraRace            # Raça
    character_class: AuroraClass # Classe
    background: AuroraBackground # Background
    spells: List[AuroraSpell]   # Magias
    equipment: List[AuroraItem] # Equipamento
    # ... outros campos
```

### Outros Modelos
- `AuroraAbilityScores`: Atributos (Força, Destreza, etc.)
- `AuroraRace`: Raça e subraça
- `AuroraClass`: Classe e arquétipo
- `AuroraSpell`: Magias conhecidas
- `AuroraItem`: Itens e equipamento
- `AuroraProficiency`: Proficiências

## Uso Básico

### 1. Parser Simples

```python
from src.aurora import AuroraParser

# Criar parser
parser = AuroraParser("Aurora")  # Diretório do Aurora Builder

# Fazer parse de um arquivo específico
character = parser.parse_character_file("Aurora/Characters/Lyllya.dnd5e")

# Fazer parse de todos os arquivos
characters = parser.parse_all_characters()

print(f"Personagem: {character.name}")
print(f"Classe: {character.character_class.name}")
print(f"Nível: {character.level}")
```

### 2. Integração Completa

```python
from src.aurora import AuroraIntegrator

# Criar integrador
integrator = AuroraIntegrator("Aurora", "data")

# Verificar status
status = integrator.get_integration_status()
print(f"Arquivos Aurora: {status['total_aurora_files']}")

# Sincronizar personagens
stats = integrator.sync_aurora_characters()
print(f"Novos personagens: {stats['new_characters']}")
print(f"Atualizados: {stats['updated_characters']}")

# Forçar sincronização completa
stats = integrator.sync_aurora_characters(force=True)
```

### 3. Criar NPCs

```python
# Converter personagem do Aurora para NPC
aurora_character = parser.parse_character_file("Aurora/Characters/Lyllya.dnd5e")
npc = integrator.create_npc_from_aurora(
    aurora_character,
    npc_type="merchant",
    location="Taverna do Dragão Dourado"
)

# Adicionar ao gerenciador
character_manager = CharacterManager("data")
character_manager.npcs[npc.id] = npc
character_manager._save_data()
```

### 4. Exportar Dados

```python
# Exportar todos os dados do Aurora para JSON
export_data = integrator.export_aurora_data("aurora_export.json")
print(f"Exportados {export_data['total_characters']} personagens")
```

## Estrutura de Arquivos Esperada

```
Aurora/
├── Characters/
│   ├── Lyllya.dnd5e
│   ├── The Nameless One.dnd5e
│   └── ...
└── ...
```

## Funcionalidades do Parser

### Informações Extraídas

1. **Informações Básicas**
   - Nome, jogador, nível, experiência
   - Gênero, backstory

2. **Atributos**
   - Força, Destreza, Constituição
   - Inteligência, Sabedoria, Carisma

3. **Raça e Classe**
   - Raça principal e subraça
   - Classe e arquétipo
   - Características raciais

4. **Magias**
   - Cantrips e magias de nível
   - Slots de magia disponíveis
   - IDs das magias

5. **Equipamento**
   - Itens no inventário
   - Moeda (cobre, prata, ouro, etc.)

6. **Proficiências**
   - Armas, armaduras, ferramentas
   - Habilidades e idiomas

### Limitações

- Algumas informações complexas podem não ser extraídas completamente
- Magias são identificadas por ID, não por descrição completa
- Equipamento é extraído como texto simples

## Funcionalidades do Integrador

### Sincronização Inteligente

- Detecta arquivos novos automaticamente
- Atualiza personagens existentes sem perder dados
- Mantém HP atual ao atualizar HP máximo
- Preserva inventário existente

### Mapeamento de Dados

- Converte atributos do Aurora para RPGIA
- Calcula HP baseado na classe e constituição
- Determina AC básico baseado na destreza
- Identifica classes conjuradoras

### Metadados de Integração

O integrador mantém um arquivo `data/aurora_integration.json` com:

```json
{
  "last_sync": "2024-01-15T10:30:00",
  "processed_files": [
    "Aurora/Characters/Lyllya.dnd5e",
    "Aurora/Characters/The Nameless One.dnd5e"
  ],
  "character_mappings": {
    "uuid-1": {
      "aurora_file": "Aurora/Characters/Lyllya.dnd5e",
      "name": "Lyllya",
      "last_sync": "2024-01-15T10:30:00"
    }
  },
  "sync_history": [...]
}
```

## Script de Teste

Execute o script de demonstração para testar a integração:

```bash
python src/test_aurora_integration.py
```

Este script:
1. Testa o parser do Aurora Builder
2. Testa a integração com o RPGIA
3. Testa o gerenciador de personagens
4. Mostra estatísticas detalhadas

## Exemplos de Uso

### Exemplo 1: Importar Personagem Específico

```python
from src.aurora import AuroraParser, AuroraIntegrator

# Fazer parse
parser = AuroraParser("Aurora")
character = parser.parse_character_file("Aurora/Characters/Lyllya.dnd5e")

# Integrar
integrator = AuroraIntegrator("Aurora", "data")
rpgia_character = integrator._convert_aurora_to_rpgia(character)

print(f"Personagem importado: {rpgia_character.info.name}")
print(f"HP: {rpgia_character.combat.current_hp}/{rpgia_character.combat.max_hp}")
```

### Exemplo 2: Criar NPCs de Personagens

```python
# Criar NPCs a partir de personagens do Aurora
aurora_files = list(Path("Aurora/Characters").glob("*.dnd5e"))

for file_path in aurora_files:
    aurora_char = parser.parse_character_file(str(file_path))
    
    # Criar NPC baseado no personagem
    npc = integrator.create_npc_from_aurora(
        aurora_char,
        npc_type="villager",
        location="Vila de Bree"
    )
    
    print(f"NPC criado: {npc.name} ({npc.npc_type})")
```

### Exemplo 3: Monitorar Mudanças

```python
# Verificar se há novos arquivos
status = integrator.get_integration_status()
total_files = status["total_aurora_files"]
processed_files = status["processed_files"]

if total_files > processed_files:
    print(f"Novos arquivos detectados: {total_files - processed_files}")
    stats = integrator.sync_aurora_characters()
    print(f"Sincronizados: {stats['new_characters']} novos personagens")
else:
    print("Todos os arquivos estão sincronizados")
```

## Troubleshooting

### Problemas Comuns

1. **Diretório Aurora não encontrado**
   - Verifique se o diretório "Aurora" existe no local correto
   - Confirme que contém a subpasta "Characters"

2. **Arquivos .dnd5e não encontrados**
   - Verifique se os arquivos estão na pasta "Aurora/Characters/"
   - Confirme que têm extensão .dnd5e

3. **Erros de parse**
   - Verifique se os arquivos XML estão válidos
   - Alguns campos podem estar vazios (normal)

4. **Problemas de sincronização**
   - Verifique permissões de escrita na pasta "data"
   - Confirme que o arquivo de integração pode ser criado

### Logs

O módulo usa logging para debug. Configure para ver detalhes:

```python
import logging
logging.basicConfig(level=logging.DEBUG)
```

## Próximos Passos

- [ ] Suporte a mais campos do Aurora Builder
- [ ] Extração de descrições completas de magias
- [ ] Integração com banco de dados PostgreSQL
- [ ] Interface gráfica para configuração
- [ ] Sincronização bidirecional (RPGIA → Aurora)

## Contribuição

Para contribuir com a integração:

1. Teste com diferentes arquivos do Aurora Builder
2. Reporte problemas encontrados
3. Sugira melhorias na extração de dados
4. Adicione suporte a novos campos
