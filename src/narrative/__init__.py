"""
Módulo de Narrativa para RPGIA
Sistema de geração de narrativas dinâmicas e contextuais
"""

from .integrator import (
    create_narrative_response,
    get_narrative_suggestions,
    NarrativeIntegrator
)

from .generator import (
    generate_narrative,
    get_narrative_suggestions as get_advanced_suggestions,
    AdvancedNarrativeGenerator
)

__all__ = [
    'create_narrative_response',
    'get_narrative_suggestions',
    'NarrativeIntegrator',
    'generate_narrative',
    'get_advanced_suggestions',
    'AdvancedNarrativeGenerator'
]
