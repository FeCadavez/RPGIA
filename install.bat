@echo off
REM =====================================================
REM SCRIPT DE INSTALAÇÃO RPGIA - WINDOWS
REM =====================================================

echo.
echo ==========================================
echo    INSTALANDO SISTEMA RPGIA
echo ==========================================
echo.

REM Verifica se Python está instalado
python --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] Python nao encontrado!
    echo Por favor, instale o Python 3.8+ de https://python.org
    pause
    exit /b 1
)

echo [OK] Python encontrado
python --version

REM Verifica se pip está disponível
pip --version >nul 2>&1
if errorlevel 1 (
    echo [ERRO] pip nao encontrado!
    echo Por favor, reinstale o Python com pip
    pause
    exit /b 1
)

echo [OK] pip encontrado

REM Instala dependências Python
echo.
echo [INFO] Instalando dependencias Python...
pip install -r requirements.txt

if errorlevel 1 (
    echo [ERRO] Falha ao instalar dependencias!
    pause
    exit /b 1
)

echo [OK] Dependencias instaladas com sucesso!

REM Verifica se arquivo de configuração existe
if not exist "config.env" (
    echo.
    echo [INFO] Criando arquivo de configuracao...
    copy config.env.example config.env
    echo [AVISO] Por favor, edite o arquivo config.env com suas configuracoes
    echo         especialmente a senha do banco PostgreSQL
)

REM Verifica se PostgreSQL está instalado
echo.
echo [INFO] Verificando PostgreSQL...
psql --version >nul 2>&1
if errorlevel 1 (
    echo [AVISO] PostgreSQL nao encontrado no PATH
    echo Por favor, instale o PostgreSQL 12+ e adicione ao PATH
    echo Ou configure manualmente o banco de dados
    echo.
    echo Para instalar PostgreSQL:
    echo 1. Baixe de https://postgresql.org/download/windows/
    echo 2. Instale com as configuracoes padrao
    echo 3. Adicione o diretorio bin ao PATH do sistema
    echo.
    pause
) else (
    echo [OK] PostgreSQL encontrado
    psql --version
)

echo.
echo ==========================================
echo    INSTALACAO CONCLUIDA!
echo ==========================================
echo.
echo Proximos passos:
echo 1. Configure o arquivo config.env com suas credenciais
echo 2. Crie o banco de dados executando: psql -U postgres -f database/init.sql
echo 3. Execute o sistema: python src/main.py
echo.
echo Para testar: python -m pytest tests/
echo.
pause

