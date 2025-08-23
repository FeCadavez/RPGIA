@echo off
echo ========================================
echo    RPGIA - Solo RPG System
echo    with Story Continuity
echo ========================================
echo.

REM Verificar se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo ERRO: Python nao encontrado no PATH
    echo Por favor, instale o Python 3.8+ e adicione ao PATH
    pause
    exit /b 1
)

echo Python encontrado!
echo.

REM Verificar se as dependências estão instaladas
echo Verificando dependencias...
python -c "import textual, rich, click, loguru, tabulate, psycopg2" >nul 2>&1
if errorlevel 1 (
    echo Instalando dependencias...
    pip install -r requirements.txt
    if errorlevel 1 (
        echo ERRO: Falha ao instalar dependencias
        pause
        exit /b 1
    )
)

echo Dependencias OK!
echo.

REM Verificar se o diretório de dados existe
if not exist "data" (
    echo Criando diretorio de dados...
    mkdir data
)

REM Verificar se há personagens carregados
if not exist "data\characters.json" (
    echo Criando personagens de exemplo...
    python -c "from src.character.manager import CharacterManager; cm = CharacterManager('data'); cm.create_sample_characters()"
)

REM Verificar se as tabelas de história estão configuradas
echo Verificando tabelas de historia...
python -c "from src.memory.db_handler import MemoryHandler; mh = MemoryHandler(); print('Tabelas de historia OK')" >nul 2>&1
if errorlevel 1 (
    echo Configurando tabelas de historia...
    python setup_story_tables.py
    if errorlevel 1 (
        echo ERRO: Falha ao configurar tabelas de historia
        pause
        exit /b 1
    )
)

echo.
echo ========================================
echo    Iniciando RPGIA com Continuidade
echo ========================================
echo.
echo Novos Recursos:
echo - Continuidade de Historia
echo - Sessoes de Aventura Persistentes
echo - Respostas Completas (sem truncamento)
echo - Gerenciamento de Aventuras
echo.
echo Controles:
echo - F1: Tela Principal
echo - F2: Tela de Combate  
echo - F3: Tela de Inventario
echo - F4: Gerenciar Aventuras
echo - Ctrl+S: Salvar e Sair
echo - Ctrl+Q: Sair
echo - Ctrl+C: Copiar texto selecionado (no chat)
echo.
echo Pressione qualquer tecla para continuar...
pause >nul

REM Executar o RPGIA
python src/ui/main_app.py

echo.
echo RPGIA finalizado.
pause
