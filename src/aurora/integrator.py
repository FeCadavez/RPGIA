"""
Integrador para conectar dados do Aurora Builder com o sistema RPGIA
"""
import json
from pathlib import Path
from typing import Dict, List, Optional, Any
import logging
from datetime import datetime

from .parser import AuroraParser
from .models import AuroraCharacter
from character.models import Character, CharacterStats, CharacterCombat, CharacterInfo, NPC
from character.manager import CharacterManager

logger = logging.getLogger(__name__)


class AuroraIntegrator:
    """
    Integrador para conectar dados do Aurora Builder com o sistema RPGIA
    """
    
    def __init__(self, aurora_dir: str = "Aurora", data_dir: str = "data"):
        """
        Inicializa o integrador
        
        Args:
            aurora_dir: Diretório onde estão os arquivos do Aurora Builder
            data_dir: Diretório onde estão os dados do RPGIA
        """
        self.aurora_dir = Path(aurora_dir)
        self.data_dir = Path(data_dir)
        self.parser = AuroraParser(aurora_dir)
        self.character_manager = CharacterManager(data_dir)
        
        # Garantir que o diretório de dados existe
        self.data_dir.mkdir(exist_ok=True)
        
        # Arquivo para armazenar metadados de integração
        self.integration_file = self.data_dir / "aurora_integration.json"
        self.integration_data = self._load_integration_data()
    
    def _load_integration_data(self) -> Dict[str, Any]:
        """Carrega dados de integração"""
        if self.integration_file.exists():
            try:
                with open(self.integration_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception as e:
                logger.error(f"Erro ao carregar dados de integração: {e}")
        
        return {
            "last_sync": None,
            "processed_files": [],
            "character_mappings": {},
            "sync_history": []
        }
    
    def _save_integration_data(self):
        """Salva dados de integração"""
        try:
            with open(self.integration_file, 'w', encoding='utf-8') as f:
                json.dump(self.integration_data, f, indent=2, ensure_ascii=False)
        except Exception as e:
            logger.error(f"Erro ao salvar dados de integração: {e}")
    
    def sync_aurora_characters(self, force: bool = False) -> Dict[str, Any]:
        """
        Sincroniza personagens do Aurora Builder com o sistema RPGIA
        
        Args:
            force: Se True, força a sincronização mesmo se o arquivo já foi processado
            
        Returns:
            Dict com estatísticas da sincronização
        """
        logger.info("Iniciando sincronização de personagens do Aurora Builder")
        
        stats = {
            "total_files": 0,
            "processed_files": 0,
            "new_characters": 0,
            "updated_characters": 0,
            "errors": 0,
            "errors_details": []
        }
        
        # Verificar se o diretório do Aurora existe
        if not self.aurora_dir.exists():
            error_msg = f"Diretório do Aurora Builder não encontrado: {self.aurora_dir}"
            logger.error(error_msg)
            stats["errors"] += 1
            stats["errors_details"].append(error_msg)
            return stats
        
        # Encontrar todos os arquivos .dnd5e
        characters_dir = self.aurora_dir / "Characters"
        if not characters_dir.exists():
            error_msg = f"Diretório de personagens não encontrado: {characters_dir}"
            logger.error(error_msg)
            stats["errors"] += 1
            stats["errors_details"].append(error_msg)
            return stats
        
        aurora_files = list(characters_dir.glob("*.dnd5e"))
        stats["total_files"] = len(aurora_files)
        
        for file_path in aurora_files:
            try:
                # Verificar se o arquivo já foi processado (a menos que force=True)
                if not force and str(file_path) in self.integration_data["processed_files"]:
                    logger.debug(f"Arquivo já processado: {file_path}")
                    continue
                
                # Fazer parse do personagem
                aurora_character = self.parser.parse_character_file(str(file_path))
                
                # Converter para personagem do RPGIA
                rpgia_character = self._convert_aurora_to_rpgia(aurora_character)
                
                # Verificar se o personagem já existe
                existing_character = self.character_manager.get_character_by_name(rpgia_character.info.name)
                
                if existing_character:
                    # Atualizar personagem existente
                    self._update_existing_character(existing_character, rpgia_character)
                    self.character_manager.update_character(existing_character)
                    stats["updated_characters"] += 1
                    logger.info(f"Personagem atualizado: {rpgia_character.info.name}")
                else:
                    # Criar novo personagem
                    self.character_manager.characters[rpgia_character.id] = rpgia_character
                    self.character_manager._save_data()
                    stats["new_characters"] += 1
                    logger.info(f"Novo personagem criado: {rpgia_character.info.name}")
                
                # Marcar arquivo como processado
                self.integration_data["processed_files"].append(str(file_path))
                self.integration_data["character_mappings"][rpgia_character.id] = {
                    "aurora_file": str(file_path),
                    "name": rpgia_character.info.name,
                    "last_sync": datetime.now().isoformat()
                }
                
                stats["processed_files"] += 1
                
            except Exception as e:
                error_msg = f"Erro ao processar {file_path}: {e}"
                logger.error(error_msg)
                stats["errors"] += 1
                stats["errors_details"].append(error_msg)
                continue
        
        # Atualizar metadados de integração
        self.integration_data["last_sync"] = datetime.now().isoformat()
        self.integration_data["sync_history"].append({
            "timestamp": datetime.now().isoformat(),
            "stats": stats
        })
        
        # Manter apenas os últimos 10 registros de sincronização
        if len(self.integration_data["sync_history"]) > 10:
            self.integration_data["sync_history"] = self.integration_data["sync_history"][-10:]
        
        self._save_integration_data()
        
        logger.info(f"Sincronização concluída: {stats}")
        return stats
    
    def _convert_aurora_to_rpgia(self, aurora_character: AuroraCharacter) -> Character:
        """
        Converte um personagem do Aurora Builder para o formato do RPGIA
        
        Args:
            aurora_character: Personagem do Aurora Builder
            
        Returns:
            Character: Personagem no formato do RPGIA
        """
        # Converter atributos
        stats = CharacterStats(
            strength=aurora_character.ability_scores.strength,
            dexterity=aurora_character.ability_scores.dexterity,
            constitution=aurora_character.ability_scores.constitution,
            intelligence=aurora_character.ability_scores.intelligence,
            wisdom=aurora_character.ability_scores.wisdom,
            charisma=aurora_character.ability_scores.charisma
        )
        
        # Calcular HP baseado na classe e constituição
        hit_die = self._get_hit_die_for_class(aurora_character.character_class.name)
        base_hp = hit_die + stats.get_modifier("constitution")
        
        # Calcular HP total (simplificado - nível * HP médio)
        total_hp = base_hp + (aurora_character.level - 1) * ((hit_die // 2) + 1 + stats.get_modifier("constitution"))
        
        combat = CharacterCombat(
            max_hp=total_hp,
            current_hp=total_hp,
            armor_class=10 + stats.get_modifier("dexterity"),  # AC básico
            initiative=stats.get_modifier("dexterity"),
            experience=aurora_character.experience,
            level=aurora_character.level
        )
        
        # Criar informações básicas
        info = CharacterInfo(
            id=aurora_character.character_id,
            name=aurora_character.name,
            character_class=aurora_character.character_class.name,
            race=aurora_character.race.name
        )
        
        # Criar personagem
        character = Character(
            name=aurora_character.name,
            character_class=aurora_character.character_class.name,
            race=aurora_character.race.name,
            stats=stats,
            combat=combat,
            character_id=aurora_character.character_id
        )
        
        # Adicionar informações adicionais
        character.info = info
        
        # Adicionar equipamento ao inventário
        for item in aurora_character.equipment:
            character.inventory.append(item.name)
        
        # Adicionar magias conhecidas (se for uma classe conjuradora)
        if self._is_spellcasting_class(aurora_character.character_class.name):
            for spell in aurora_character.spells:
                character.inventory.append(f"Spell: {spell.name} (Level {spell.level})")
        
        return character
    
    def _update_existing_character(self, existing: Character, new: Character):
        """
        Atualiza um personagem existente com dados do Aurora Builder
        
        Args:
            existing: Personagem existente no RPGIA
            new: Personagem novo do Aurora Builder
        """
        # Atualizar atributos
        existing.stats = new.stats
        
        # Atualizar combate
        existing.combat.max_hp = new.combat.max_hp
        existing.combat.level = new.combat.level
        existing.combat.experience = new.combat.experience
        
        # Manter HP atual se não for 0 (não resetar HP)
        if existing.combat.current_hp > 0:
            # Ajustar HP atual proporcionalmente se o HP máximo mudou
            if existing.combat.max_hp != new.combat.max_hp:
                ratio = existing.combat.current_hp / existing.combat.max_hp
                existing.combat.current_hp = int(new.combat.max_hp * ratio)
        else:
            existing.combat.current_hp = new.combat.max_hp
        
        # Atualizar inventário (adicionar novos itens)
        for item in new.inventory:
            if item not in existing.inventory:
                existing.inventory.append(item)
        
        # Atualizar informações básicas
        existing.info.character_class = new.info.character_class
        existing.info.race = new.info.race
    
    def _get_hit_die_for_class(self, class_name: str) -> int:
        """Retorna o hit die para uma classe"""
        hit_dice = {
            "Barbarian": 12,
            "Fighter": 10,
            "Paladin": 10,
            "Ranger": 10,
            "Wizard": 6,
            "Sorcerer": 6,
            "Bard": 8,
            "Cleric": 8,
            "Druid": 8,
            "Monk": 8,
            "Rogue": 8,
            "Warlock": 8
        }
        return hit_dice.get(class_name, 8)
    
    def _is_spellcasting_class(self, class_name: str) -> bool:
        """Verifica se uma classe é conjuradora"""
        spellcasting_classes = [
            "Wizard", "Sorcerer", "Bard", "Cleric", "Druid", 
            "Warlock", "Paladin", "Ranger"
        ]
        return class_name in spellcasting_classes
    
    def create_npc_from_aurora(self, aurora_character: AuroraCharacter, 
                             npc_type: str = "villager", 
                             location: str = "Unknown") -> NPC:
        """
        Cria um NPC a partir de um personagem do Aurora Builder
        
        Args:
            aurora_character: Personagem do Aurora Builder
            npc_type: Tipo do NPC
            location: Localização do NPC
            
        Returns:
            NPC: NPC criado
        """
        # Converter para personagem base
        base_character = self._convert_aurora_to_rpgia(aurora_character)
        
        # Criar NPC
        npc = NPC(
            name=aurora_character.name,
            npc_type=npc_type,
            location=location,
            personality=self._generate_npc_personality(aurora_character),
            background=aurora_character.backstory,
            character_class=aurora_character.character_class.name,
            character_id=aurora_character.character_id
        )
        
        # Copiar dados do personagem base
        npc.stats = base_character.stats
        npc.combat = base_character.combat
        npc.inventory = base_character.inventory
        
        return npc
    
    def _generate_npc_personality(self, aurora_character: AuroraCharacter) -> str:
        """Gera uma personalidade para NPC baseada nos dados do Aurora"""
        personality_traits = []
        
        # Adicionar características baseadas na raça
        if aurora_character.race.name:
            personality_traits.append(f"Raça: {aurora_character.race.name}")
        
        # Adicionar características baseadas na classe
        if aurora_character.character_class.name:
            personality_traits.append(f"Classe: {aurora_character.character_class.name}")
        
        # Adicionar características baseadas no background
        if aurora_character.background.name:
            personality_traits.append(f"Background: {aurora_character.background.name}")
        
        # Adicionar características baseadas nos atributos
        if aurora_character.ability_scores.charisma >= 14:
            personality_traits.append("Carismático")
        elif aurora_character.ability_scores.charisma <= 8:
            personality_traits.append("Tímido")
        
        if aurora_character.ability_scores.intelligence >= 14:
            personality_traits.append("Inteligente")
        elif aurora_character.ability_scores.intelligence <= 8:
            personality_traits.append("Simples")
        
        return ", ".join(personality_traits) if personality_traits else "Personalidade neutra"
    
    def get_integration_status(self) -> Dict[str, Any]:
        """Retorna o status da integração"""
        return {
            "aurora_dir_exists": self.aurora_dir.exists(),
            "characters_dir_exists": (self.aurora_dir / "Characters").exists(),
            "total_aurora_files": len(list((self.aurora_dir / "Characters").glob("*.dnd5e"))) if (self.aurora_dir / "Characters").exists() else 0,
            "processed_files": len(self.integration_data["processed_files"]),
            "last_sync": self.integration_data["last_sync"],
            "character_mappings": len(self.integration_data["character_mappings"]),
            "sync_history": len(self.integration_data["sync_history"])
        }
    
    def export_aurora_data(self, output_file: str = "aurora_export.json"):
        """
        Exporta todos os dados do Aurora Builder para um arquivo JSON
        
        Args:
            output_file: Arquivo de saída
        """
        logger.info("Exportando dados do Aurora Builder")
        
        try:
            characters = self.parser.parse_all_characters()
            
            export_data = {
                "export_timestamp": datetime.now().isoformat(),
                "total_characters": len(characters),
                "characters": [char.to_dict() for char in characters]
            }
            
            output_path = Path(output_file)
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            logger.info(f"Dados exportados para {output_file}")
            return export_data
            
        except Exception as e:
            logger.error(f"Erro ao exportar dados: {e}")
            raise
    
    def load_classes(self) -> List[Dict[str, Any]]:
        """
        Carrega informações sobre classes disponíveis no Aurora Builder
        
        Returns:
            Lista de dicionários com informações das classes
        """
        logger.info("Carregando classes do Aurora Builder")
        
        try:
            # Buscar arquivos de classes no diretório do Aurora
            classes_data = []
            
            # Verificar se existe o diretório de classes
            classes_dir = self.aurora_dir / "Characters" / "custom" / "core" / "players-handbook"
            if classes_dir.exists():
                class_files = list(classes_dir.glob("*.xml"))
                
                for class_file in class_files:
                    try:
                        # Tentar extrair informações básicas da classe
                        class_name = class_file.stem.replace("-", " ").title()
                        classes_data.append({
                            "name": class_name,
                            "file": str(class_file),
                            "source": "Player's Handbook"
                        })
                    except Exception as e:
                        logger.warning(f"Erro ao processar arquivo de classe {class_file}: {e}")
                        continue
            
            # Adicionar classes básicas se não encontrou arquivos
            if not classes_data:
                basic_classes = [
                    "Barbarian", "Bard", "Cleric", "Druid", "Fighter",
                    "Monk", "Paladin", "Ranger", "Rogue", "Sorcerer",
                    "Warlock", "Wizard"
                ]
                
                for class_name in basic_classes:
                    classes_data.append({
                        "name": class_name,
                        "file": None,
                        "source": "Basic Classes"
                    })
            
            logger.info(f"Carregadas {len(classes_data)} classes")
            return classes_data
            
        except Exception as e:
            logger.error(f"Erro ao carregar classes: {e}")
            return []