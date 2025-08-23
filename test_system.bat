@echo off
echo ========================================
echo    Testando Sistema RPGIA
echo ========================================
echo.

echo Testando dependencias...
python -c "import textual, rich, click, loguru, tabulate, psycopg2; print('Dependencias OK')"
if errorlevel 1 (
    echo ERRO: Dependencias nao encontradas
    pause
    exit /b 1
)

echo.
echo Testando banco de dados...
python -c "from src.memory.db_handler import MemoryHandler; mh = MemoryHandler(); print('Banco de dados OK')"
if errorlevel 1 (
    echo ERRO: Problema com banco de dados
    pause
    exit /b 1
)

echo.
echo Testando sistema de historia...
python -c "from src.memory.story_manager import StoryManager; sm = StoryManager(); print('Sistema de historia OK')"
if errorlevel 1 (
    echo ERRO: Problema com sistema de historia
    pause
    exit /b 1
)

echo.
echo Testando Ollama...
python -c "from src.ollama_enhanced import EnhancedRPGIAContentManager; cm = EnhancedRPGIAContentManager(); print('Ollama OK')"
if errorlevel 1 (
    echo ERRO: Problema com Ollama
    pause
    exit /b 1
)

echo.
echo ========================================
echo    Sistema OK! Pode executar RPGIA
echo ========================================
echo.
pause
