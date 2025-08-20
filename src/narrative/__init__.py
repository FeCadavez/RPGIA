"""
Módulo de Narrativas para RPGIA
Sistema de geração e integração de narrativas ricas e variadas
"""

from .integrator import (
    NarrativeIntegrator,
    create_narrative_response,
    get_narrative_suggestions
)

__all__ = [
    'NarrativeIntegrator',
    'create_narrative_response', 
    'get_narrative_suggestions'
]
