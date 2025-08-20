@echo off
echo ========================================
echo    RPGIA - Solo RPG System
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
python -c "import textual, rich, click, loguru, tabulate" >nul 2>&1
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

echo.
echo ========================================
echo    Iniciando RPGIA...
echo ========================================
echo.
echo Controles:
echo - F1: Tela Principal
echo - F2: Tela de Combate  
echo - F3: Tela de Inventario
echo - Ctrl+Q: Sair
echo.
echo Pressione qualquer tecla para continuar...
pause >nul

REM Executar o RPGIA
python run_ui.py

echo.
echo RPGIA finalizado.
pause
