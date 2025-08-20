# Módulo de acesso a dados
# Responsável por conexões com PostgreSQL e operações CRUD

from .connection import DatabaseConnection
from .models import *

__all__ = ['DatabaseConnection']
