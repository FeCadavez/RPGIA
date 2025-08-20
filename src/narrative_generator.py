"""
Gerador de Narrativas para RPGIA
Expande o dataset narrativo com variações e novos exemplos
"""

import json
import random
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime

class NarrativeGenerator:
    """Gerador de narrativas para treinamento do modelo"""
    
    def __init__(self, data_dir: str = "data"):
        self.data_dir = Path(data_dir)
        self.data_dir.mkdir(exist_ok=True)
        
        # Carregar dataset base
        self.base_dataset = self._load_base_dataset()
        
        # Templates para variações
        self.templates = self._load_templates()
        
        # Dados de RPG para consistência
        self.rpg_data = self._load_rpg_data()
    
    def _load_base_dataset(self) -> Dict[str, Any]:
        """Carrega o dataset base"""
        dataset_file = self.data_dir / "narrative_dataset.json"
        if dataset_file.exists():
            with open(dataset_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {"narrative_examples": [], "metadata": {}}
    
    def _load_templates(self) -> Dict[str, List[str]]:
        """Carrega templates para variações"""
        return {
            "locais": [
                "taverna", "ruinas", "estrada", "feira", "cripta", "cabana", 
                "caverna_dragao", "cidade", "biblioteca", "mercado_escravos",
                "navio", "castelo", "campo_torneio", "laboratorio", "templo",
                "floresta", "forja", "cemiterio", "castelo_real", "cripta_lich",
                "masmorra", "torre_magica", "vila_pesqueira", "acampamento_nomade",
                "ruinas_elficas", "mina_anao", "pantano", "deserto", "montanha",
                "ilha_deserta", "portal_dimensional"
            ],
            "npcs": [
                "taverneiro", "mercador", "ferreiro", "bibliotecario", "capitao",
                "prefeito", "sacerdote", "guarda", "curandeiro", "artesao",
                "bardo", "mago", "guerreiro", "ladino", "druida", "paladino",
                "ranger", "barbaro", "monge", "feiticeiro", "bruxo", "clérigo"
            ],
            "inimigos": [
                "bandido", "goblin", "orc", "troll", "dragão", "lich", "fantasma",
                "zumbi", "esqueleto", "vampiro", "lobo", "urso", "serpente",
                "aracnideo", "elemental", "demônio", "fada_maligna", "gigante",
                "kobold", "hobgoblin", "bugbear", "ogro", "minotauro"
            ],
            "climas": [
                "acolhedor", "misterioso", "tenso", "movimentado", "emocional",
                "intenso", "festivo", "sombrio", "perigoso", "assustador",
                "competitivo", "loucura", "sagrado", "caotico", "quente",
                "elegante", "mortal", "tranquilo", "agitado", "melancolico"
            ],
            "acoes": [
                "explorar", "atacar", "negociar", "curar", "investigar",
                "socializar", "meditar", "forjar", "estudar", "navegar",
                "combater", "fugir", "esconder", "persuadir", "intimidar",
                "enganar", "observar", "escutar", "tocar", "cheirar"
            ]
        }
    
    def _load_rpg_data(self) -> Dict[str, Any]:
        """Carrega dados de RPG para consistência"""
        return {
            "racas": ["Humano", "Elfo", "Anão", "Halfling", "Gnomo", "Meio-Elfo", "Meio-Orc", "Tiefling"],
            "classes": ["Guerreiro", "Mago", "Clérigo", "Ladino", "Ranger", "Paladino", "Bárbaro", "Bardo", "Druida", "Monge", "Feiticeiro", "Bruxo"],
            "magias": ["Bola de Fogo", "Luz Sagrada", "Cura de Ferimentos", "Invisibilidade", "Teletransporte", "Proteção contra Mal", "Raio", "Névoa", "Escudo Mágico", "Detectar Magia"],
            "itens": ["Espada Longa", "Armadura de Couro", "Poção de Cura", "Varinha Mágica", "Pergaminho", "Anel de Proteção", "Botas de Velocidade", "Capa da Invisibilidade", "Amuleto de Saúde", "Cinturão de Força"]
        }
    
    def generate_variation(self, base_example: Dict[str, Any]) -> Dict[str, Any]:
        """Gera uma variação de um exemplo base"""
        variation = base_example.copy()
        
        # Variações de local
        if "local" in variation:
            variation["local"] = random.choice(self.templates["locais"])
        
        # Variações de NPC
        if "npc" in variation:
            variation["npc"] = random.choice(self.templates["npcs"])
        
        # Variações de clima
        if "clima" in variation:
            variation["clima"] = random.choice(self.templates["climas"])
        
        # Variações de ação
        if "entrada_jogador" in variation:
            variation["entrada_jogador"] = random.choice(self.templates["acoes"])
        
        # Gerar nova resposta baseada nas variações
        variation["resposta_IA"] = self._generate_response_variation(variation)
        
        # Novo ID
        variation["id"] = len(self.base_dataset["narrative_examples"]) + 1
        
        return variation
    
    def _generate_response_variation(self, variation: Dict[str, Any]) -> str:
        """Gera uma variação da resposta baseada nos novos elementos"""
        # Templates mais específicos e ricos
        templates = {
            "interacao_social": "O {npc} se aproxima com {expressao}. '{dialogo}', diz com {tom}. O ambiente está {clima} e você sente {sensacao}.",
            "exploracao": "Você {acao} cuidadosamente pela {local}, sentindo {sensacao}. O ar está pesado com o cheiro de {aroma} e você ouve {som}.",
            "combate": "O {inimigo} avança com {movimento}. Você {acao} com {resultado}. O {local} ecoa com o som de {som}.",
            "cura": "Suas mãos brilham com {magia} enquanto você {acao}. O {local} fica {clima} e você sente {sensacao}.",
            "puzzle": "Na {local}, você encontra {objeto}. {desafio} O ar está {clima} e você sente {sensacao}.",
            "recuperacao": "No {local}, você {acao} e sente {sensacao}. O ambiente está {clima} e você ouve {som}.",
            "artesanato": "Na {local}, o {npc} {acao} com {habilidade}. O ar está cheio de {aroma} e você sente {sensacao}.",
            "evento_social": "O {local} está {clima} com {atividade}. {npc} se aproxima e diz: '{dialogo}'.",
            "sobrevivencia": "Você {acao} no {local}, enfrentando {desafio}. O ambiente está {clima} e você sente {sensacao}.",
            "encontro_sobrenatural": "No {local}, você encontra {entidade}. {evento} O ar está {clima} e você sente {sensacao}."
        }
        
        # Elementos aleatórios mais ricos
        elementos = {
            "comida": ["carne assada", "pão fresco", "queijo curado", "sopa quente", "peixe grelhado", "frutas exóticas"],
            "bebida": ["cerveja", "vinho", "hidromel", "chá", "café", "suco de frutas"],
            "expressao": ["interesse genuíno", "curiosidade cautelosa", "desconfiança", "alegria contida", "preocupação", "admiração"],
            "som": ["passos distantes", "vento sussurrando", "água pingando", "correntes rangendo", "música distante", "vozes abafadas"],
            "aroma": ["terra úmida", "mofo antigo", "magia arcana", "metal oxidado", "flores selvagens", "fumaça de lenha"],
            "inimigo": ["bandido", "goblin", "orc", "troll", "esqueleto", "zumbi"],
            "movimento": ["graça assassina", "brutalidade", "astúcia", "força bruta", "agilidade", "determinação"],
            "acao": ["ataca com precisão", "defende habilmente", "esquiva elegantemente", "contra-ataca", "prepara-se", "observa"],
            "resultado": ["precisão mortal", "defesa perfeita", "esquiva elegante", "contra-ataque devastador", "posição vantajosa", "momento oportuno"],
            "sensacao": ["o peso da história", "a presença do perigo", "a magia no ar", "a solidão do lugar", "a energia da vida", "o mistério do momento"],
            "dialogo": ["Bem-vindo, viajante", "Que posso fazer por você?", "Interessante...", "Precisa de ajuda?", "Que história você traz?", "Que aventura o trouxe aqui?"],
            "tom": ["voz rouca", "tom amigável", "sussurro misterioso", "autoridade", "gentileza", "seriedade"],
            "magia": ["luz dourada", "energia azul", "chamas sagradas", "cura divina", "proteção mágica", "força arcana"],
            "objeto": ["símbolos antigos", "mecanismo complexo", "pedra rúnica", "altar sagrado", "portal mágico", "artefato perdido"],
            "desafio": "Um enigma espera para ser resolvido.",
            "habilidade": ["maestria", "experiência", "dedicação", "arte", "técnica", "perfeição"],
            "atividade": ["música e dança", "conversas animadas", "negociações", "celebrações", "rituais", "festividades"],
            "entidade": ["fantasma", "espírito", "criatura mágica", "deidade menor", "manifestação", "presença"],
            "evento": "Algo sobrenatural acontece."
        }
        
        # Escolher template baseado no tipo
        template = templates.get(variation.get("tipo", "exploracao"), templates["exploracao"])
        
        # Substituir elementos
        response = template
        for key, values in elementos.items():
            if "{" + key + "}" in response:
                response = response.replace("{" + key + "}", random.choice(values))
        
        # Substituir elementos específicos da variação
        if "local" in variation:
            response = response.replace("{local}", variation["local"])
        if "npc" in variation:
            response = response.replace("{npc}", variation["npc"])
        if "clima" in variation:
            response = response.replace("{clima}", variation["clima"])
        
        return response
    
    def generate_additional_examples(self, count: int = 30) -> List[Dict[str, Any]]:
        """Gera exemplos adicionais baseados nos templates"""
        examples = []
        
        for i in range(count):
            example = {
                "id": len(self.base_dataset["narrative_examples"]) + i + 1,
                "contexto": f"Cena {i+1}: Jogador em situação variada",
                "entrada_jogador": random.choice(self.templates["acoes"]),
                "tipo": random.choice(["exploracao", "combate", "social", "puzzle", "recuperacao"]),
                "local": random.choice(self.templates["locais"]),
                "clima": random.choice(self.templates["climas"]),
                "sentidos": random.sample(["visao", "audicao", "olfato", "tato"], random.randint(2, 4))
            }
            
            # Adicionar NPC ou inimigo baseado no tipo
            if example["tipo"] in ["social", "comercial"]:
                example["npc"] = random.choice(self.templates["npcs"])
            elif example["tipo"] in ["combate", "sobrevivencia"]:
                example["inimigo"] = random.choice(self.templates["inimigos"])
            
            # Gerar resposta
            example["resposta_IA"] = self._generate_response_variation(example)
            
            examples.append(example)
        
        return examples
    
    def expand_dataset(self, total_examples: int = 100) -> None:
        """Expande o dataset para o número total desejado"""
        current_count = len(self.base_dataset["narrative_examples"])
        
        if current_count >= total_examples:
            print(f"Dataset já tem {current_count} exemplos")
            return
        
        # Gerar variações dos exemplos existentes
        variations = []
        for example in self.base_dataset["narrative_examples"]:
            for _ in range(2):  # 2 variações por exemplo
                variation = self.generate_variation(example)
                variations.append(variation)
        
        # Gerar exemplos adicionais
        additional = self.generate_additional_examples(total_examples - current_count - len(variations))
        
        # Combinar tudo
        all_examples = self.base_dataset["narrative_examples"] + variations + additional
        
        # Atualizar dataset
        self.base_dataset["narrative_examples"] = all_examples
        
        # Atualizar metadata
        if "metadata" not in self.base_dataset:
            self.base_dataset["metadata"] = {}
        
        self.base_dataset["metadata"]["total_examples"] = len(all_examples)
        self.base_dataset["metadata"]["generated_at"] = datetime.now().isoformat()
        
        # Adicionar listas de tipos, locais e climas
        tipos = list(set(example.get("tipo", "geral") for example in all_examples))
        locais = list(set(example.get("local", "desconhecido") for example in all_examples))
        climas = list(set(example.get("clima", "neutro") for example in all_examples))
        
        self.base_dataset["metadata"]["tipos_variados"] = tipos
        self.base_dataset["metadata"]["locais_variados"] = locais
        self.base_dataset["metadata"]["climas_emocionais"] = climas
        
        # Salvar
        self.save_dataset()
        
        print(f"Dataset expandido para {len(all_examples)} exemplos")
    
    def save_dataset(self) -> None:
        """Salva o dataset atualizado"""
        dataset_file = self.data_dir / "narrative_dataset.json"
        with open(dataset_file, 'w', encoding='utf-8') as f:
            json.dump(self.base_dataset, f, indent=2, ensure_ascii=False)
    
    def export_for_training(self, format: str = "json") -> None:
        """Exporta o dataset em formato para treinamento"""
        if format == "json":
            # Salvar em formato simplificado para treinamento
            training_data = []
            for example in self.base_dataset["narrative_examples"]:
                training_data.append({
                    "contexto": example["contexto"],
                    "entrada_jogador": example["entrada_jogador"],
                    "resposta_IA": example["resposta_IA"]
                })
            
            training_file = self.data_dir / "training_data.json"
            with open(training_file, 'w', encoding='utf-8') as f:
                json.dump(training_data, f, indent=2, ensure_ascii=False)
            
            print(f"Dados de treinamento salvos em {training_file}")
        
        elif format == "csv":
            # Exportar como CSV
            import csv
            csv_file = self.data_dir / "training_data.csv"
            with open(csv_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(["contexto", "entrada_jogador", "resposta_IA"])
                for example in self.base_dataset["narrative_examples"]:
                    writer.writerow([
                        example["contexto"],
                        example["entrada_jogador"],
                        example["resposta_IA"]
                    ])
            
            print(f"Dados de treinamento salvos em {csv_file}")


def main():
    """Função principal para gerar e expandir o dataset"""
    print("🎲 Gerador de Narrativas RPGIA")
    print("=" * 40)
    
    generator = NarrativeGenerator()
    
    # Expandir dataset para 100 exemplos
    generator.expand_dataset(100)
    
    # Exportar para treinamento
    generator.export_for_training("json")
    generator.export_for_training("csv")
    
    print("\n✅ Dataset expandido com sucesso!")
    print("📊 Estatísticas:")
    print(f"   - Total de exemplos: {len(generator.base_dataset['narrative_examples'])}")
    
    # Verificar se metadata existe
    if 'metadata' in generator.base_dataset:
        metadata = generator.base_dataset['metadata']
        if 'tipos_variados' in metadata:
            print(f"   - Tipos variados: {len(metadata['tipos_variados'])}")
        if 'locais_variados' in metadata:
            print(f"   - Locais variados: {len(metadata['locais_variados'])}")
        if 'climas_emocionais' in metadata:
            print(f"   - Climas emocionais: {len(metadata['climas_emocionais'])}")
    else:
        print("   - Metadata não disponível")


if __name__ == "__main__":
    main()
