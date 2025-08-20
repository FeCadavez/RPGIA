@echo off
echo ========================================
echo    RPGIA - Teste e Correcao Automatica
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

REM Executar teste de integração
echo Executando teste de integracao...
python test_integration.py

echo.
echo Teste concluido!
echo Verifique os logs em logs/ para detalhes
echo.

REM Perguntar se quer executar o RPGIA
set /p choice="Deseja executar o RPGIA agora? (s/n): "
if /i "%choice%"=="s" (
    echo.
    echo Iniciando RPGIA...
    python run_ui.py
)

echo.
echo Processo finalizado.
pause
