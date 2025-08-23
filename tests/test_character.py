"""
Testes para o módulo de personagens
"""

import pytest
import sys
import tempfile
import shutil
from pathlib import Path

# Adiciona o diretório src ao path
sys.path.insert(0, str(Path(__file__).parent.parent / "src"))

from character import Character, NPC, CharacterStats, CharacterCombat, CharacterManager


class TestCharacterStats:
    """Testes para a classe CharacterStats"""
    
    def test_default_stats(self):
        """Testa se os atributos padrão são 10"""
        stats = CharacterStats()
        assert stats.strength == 10
        assert stats.dexterity == 10
        assert stats.constitution == 10
        assert stats.intelligence == 10
        assert stats.wisdom == 10
        assert stats.charisma == 10
    
    def test_custom_stats(self):
        """Testa criação com atributos personalizados"""
        stats = CharacterStats(
            strength=16,
            dexterity=14,
            constitution=12,
            intelligence=18,
            wisdom=15,
            charisma=8
        )
        assert stats.strength == 16
        assert stats.dexterity == 14
        assert stats.constitution == 12
        assert stats.intelligence == 18
        assert stats.wisdom == 15
        assert stats.charisma == 8
    
    def test_modifiers(self):
        """Testa cálculo de modificadores"""
        stats = CharacterStats(
            strength=16,  # +3
            dexterity=14,  # +2
            constitution=8,  # -1
            intelligence=18,  # +4
            wisdom=10,  # +0
            charisma=6   # -2
        )
        
        assert stats.get_modifier("strength") == 3
        assert stats.get_modifier("dexterity") == 2
        assert stats.get_modifier("constitution") == -1
        assert stats.get_modifier("intelligence") == 4
        assert stats.get_modifier("wisdom") == 0
        assert stats.get_modifier("charisma") == -2


class TestCharacterCombat:
    """Testes para a classe CharacterCombat"""
    
    def test_default_combat(self):
        """Testa valores padrão de combate"""
        combat = CharacterCombat()
        assert combat.max_hp == 10
        assert combat.current_hp == 10
        assert combat.max_mana == 0
        assert combat.current_mana == 0
        assert combat.armor_class == 10
        assert combat.level == 1
        assert combat.experience == 0
    
    def test_take_damage(self):
        """Testa aplicação de dano"""
        combat = CharacterCombat(max_hp=20, current_hp=20)
        
        # Dano normal
        result = combat.take_damage(5)
        assert result == True  # Ainda vivo
        assert combat.current_hp == 15
        
        # Dano fatal
        result = combat.take_damage(20)
        assert result == False  # Morto
        assert combat.current_hp == 0
    
    def test_heal(self):
        """Testa cura"""
        combat = CharacterCombat(max_hp=20, current_hp=10)
        
        # Cura parcial
        healed = combat.heal(5)
        assert healed == 5
        assert combat.current_hp == 15
        
        # Cura excessiva
        healed = combat.heal(10)
        assert healed == 5  # Só pode curar até o máximo
        assert combat.current_hp == 20
    
    def test_is_alive(self):
        """Testa verificação de vida"""
        combat = CharacterCombat(current_hp=10)
        assert combat.is_alive() == True
        
        combat.current_hp = 0
        assert combat.is_alive() == False


class TestCharacter:
    """Testes para a classe Character"""
    
    def test_character_creation(self):
        """Testa criação de personagem"""
        char = Character("Aragorn", "ranger")
        
        assert char.info.name == "Aragorn"
        assert char.info.character_class == "ranger"
        assert char.info.race == "Human"
        assert char.combat.level == 1
        assert char.combat.is_alive() == True
    
    def test_hp_calculation(self):
        """Testa cálculo de HP baseado na classe"""
        # Ranger com constituição alta
        stats = CharacterStats(constitution=16)  # +3
        char = Character("Ranger", "ranger", stats=stats)
        
        # HP base do ranger = 10 + modificador de constituição = 13
        assert char.combat.max_hp == 13
        assert char.combat.current_hp == 13
        
        # Wizard com constituição baixa
        stats = CharacterStats(constitution=8)  # -1
        char = Character("Wizard", "wizard", stats=stats)
        
        # HP base do wizard = 6 + modificador de constituição = 5
        assert char.combat.max_hp == 5
        assert char.combat.current_hp == 5
    
    def test_take_damage(self):
        """Testa aplicação de dano no personagem"""
        char = Character("Test", "fighter")
        initial_hp = char.combat.current_hp
        
        result = char.take_damage(5)
        
        assert result["damage_taken"] == 5
        assert result["current_hp"] == initial_hp - 5
        assert result["is_alive"] == True
        assert char.combat.current_hp == initial_hp - 5
    
    def test_heal(self):
        """Testa cura do personagem"""
        char = Character("Test", "fighter")
        char.combat.current_hp = 5
        
        result = char.heal(3)
        
        assert result["heal_amount"] == 3
        assert result["current_hp"] == 8
        assert char.combat.current_hp == 8
    
    def test_experience(self):
        """Testa ganho de experiência"""
        char = Character("Test", "fighter")
        
        # Adiciona experiência
        result = char.add_experience(150)
        assert result["level_up"] == False
        assert char.combat.experience == 150
        
        # Adiciona mais experiência para subir de nível
        result = char.add_experience(200)
        assert result["level_up"] == True
        assert result["new_level"] == 2
        assert char.combat.level == 2
        assert char.combat.max_hp == 15  # +5 HP no level up


class TestNPC:
    """Testes para a classe NPC"""
    
    def test_npc_creation(self):
        """Testa criação de NPC"""
        npc = NPC(
            name="Gareth",
            npc_type="ally",
            location="Taverna",
            personality="Amigável",
            background="Taverneiro"
        )
        
        assert npc.info.name == "Gareth"
        assert npc.npc_type == "ally"
        assert npc.location == "Taverna"
        assert npc.personality == "Amigável"
        assert npc.background == "Taverneiro"
        assert npc.mood == "neutral"
    
    def test_npc_summary(self):
        """Testa resumo do NPC"""
        npc = NPC("Gareth", "ally", "Taverna")
        summary = npc.get_npc_summary()
        
        assert summary["name"] == "Gareth"
        assert summary["npc_type"] == "ally"
        assert summary["location"] == "Taverna"
        assert summary["mood"] == "neutral"


class TestCharacterManager:
    """Testes para o CharacterManager"""
    
    @pytest.fixture
    def temp_dir(self):
        """Cria um diretório temporário para testes"""
        temp_dir = tempfile.mkdtemp()
        yield temp_dir
        shutil.rmtree(temp_dir)
    
    def test_manager_creation(self, temp_dir):
        """Testa criação do gerenciador"""
        manager = CharacterManager(temp_dir)
        
        assert manager.data_dir == Path(temp_dir)
        assert len(manager.characters) == 0
        assert len(manager.npcs) == 0
    
    def test_create_character(self, temp_dir):
        """Testa criação de personagem"""
        manager = CharacterManager(temp_dir)
        
        char = manager.create_character("Aragorn", "ranger")
        
        assert char.info.name == "Aragorn"
        assert char.info.character_class == "ranger"
        assert len(manager.characters) == 1
        assert char.id in manager.characters
    
    def test_create_npc(self, temp_dir):
        """Testa criação de NPC"""
        manager = CharacterManager(temp_dir)
        
        npc = manager.create_npc(
            name="Gareth",
            npc_type="ally",
            location="Taverna",
            personality="Amigável"
        )
        
        assert npc.info.name == "Gareth"
        assert npc.npc_type == "ally"
        assert npc.location == "Taverna"
        assert len(manager.npcs) == 1
        assert npc.id in manager.npcs
    
    def test_duplicate_names(self, temp_dir):
        """Testa prevenção de nomes duplicados"""
        manager = CharacterManager(temp_dir)
        
        # Cria primeiro personagem
        manager.create_character("Aragorn", "ranger")
        
        # Tenta criar outro com mesmo nome
        with pytest.raises(ValueError, match="Já existe um personagem"):
            manager.create_character("Aragorn", "fighter")
    
    def test_get_by_name(self, temp_dir):
        """Testa busca por nome"""
        manager = CharacterManager(temp_dir)
        
        # Cria personagem e NPC
        char = manager.create_character("Aragorn", "ranger")
        npc = manager.create_npc("Gareth", "ally", "Taverna")
        
        # Busca por nome
        found_char = manager.get_character_by_name("Aragorn")
        found_npc = manager.get_npc_by_name("Gareth")
        
        assert found_char is not None
        assert found_char.id == char.id
        assert found_npc is not None
        assert found_npc.id == npc.id
    
    def test_get_by_location(self, temp_dir):
        """Testa busca por localização"""
        manager = CharacterManager(temp_dir)
        
        # Cria NPCs em diferentes locações
        npc1 = manager.create_npc("Gareth", "ally", "Taverna")
        npc2 = manager.create_npc("Marcus", "neutral", "Portão")
        npc3 = manager.create_npc("Elena", "neutral", "Taverna")
        
        # Busca NPCs na taverna
        tavern_npcs = manager.get_npcs_by_location("Taverna")
        assert len(tavern_npcs) == 2
        assert any(npc.info.name == "Gareth" for npc in tavern_npcs)
        assert any(npc.info.name == "Elena" for npc in tavern_npcs)
    
    def test_sample_data_creation(self, temp_dir):
        """Testa criação de dados de exemplo"""
        manager = CharacterManager(temp_dir)
        
        # Inicializa dados de exemplo
        manager.initialize_sample_data()
        
        # Verifica se foram criados
        assert len(manager.characters) > 0
        assert len(manager.npcs) > 0
        
        # Verifica se Aragorn foi criado
        aragorn = manager.get_character_by_name("Aragorn")
        assert aragorn is not None
        assert aragorn.info.character_class == "ranger"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])

