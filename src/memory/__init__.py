"""
Módulo de memória persistente para RPGIA
Sistema de armazenamento e consulta de histórico do jogo
"""

from .db_handler import (
    save_chat,
    save_action,
    save_combat_state,
    save_narrative,
    save_inventory_change,
    save_character_status,
    fetch_chat_history,
    fetch_dataset_scenario,
    fetch_player_actions,
    fetch_combat_history,
    fetch_character_status,
    fetch_inventory_history,
    MemoryHandler
)

__all__ = [
    'save_chat',
    'save_action', 
    'save_combat_state',
    'save_narrative',
    'save_inventory_change',
    'save_character_status',
    'fetch_chat_history',
    'fetch_dataset_scenario',
    'fetch_player_actions',
    'fetch_combat_history',
    'fetch_character_status',
    'fetch_inventory_history',
    'MemoryHandler'
]

