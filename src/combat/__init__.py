"""
RPGIA Combat System - Initiative, Turns, Actions, Attacks

This package implements the core combat mechanics for the RPGIA system,
following SRD 5.1 guidelines for initiative, turn order, and combat actions.
"""

from .attacks import AttackRoll, AttackResult, resolve_attack

__all__ = [
    # Attacks
    'AttackRoll',
    'AttackResult',
    'resolve_attack',
]
