@echo off
REM =====================================================
REM SCRIPT DE INSTALAÇÃO SIMPLIFICADA RPGIA - WINDOWS
REM =====================================================

echo.
echo ==========================================
echo    INSTALANDO SISTEMA RPGIA (SIMPLIFICADO)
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

REM Atualiza pip primeiro
echo.
echo [INFO] Atualizando pip...
python -m pip install --upgrade pip

REM Instala dependências básicas primeiro
echo.
echo [INFO] Instalando dependencias basicas...
pip install python-dotenv==1.0.0
pip install requests==2.31.0
pip install pydantic==2.5.0
pip install click==8.1.7

REM Instala dependências de logging
echo.
echo [INFO] Instalando dependencias de logging...
pip install loguru==0.7.2
pip install rich==13.7.0

REM Instala dependências de banco de dados
echo.
echo [INFO] Instalando dependencias de banco de dados...
pip install psycopg2-binary==2.9.7
pip install sqlalchemy==2.0.23

REM Instala dependências de desenvolvimento
echo.
echo [INFO] Instalando dependencias de desenvolvimento...
pip install pytest==7.4.3
pip install pytest-cov==4.1.0
pip install black==23.11.0
pip install flake8==6.1.0
pip install mypy==1.7.1

REM Instala dependências alternativas
echo.
echo [INFO] Instalando dependencias alternativas...
pip install tabulate==0.9.0
pip install openpyxl==3.1.2
pip install xlrd==2.0.1

REM Verifica se arquivo de configuração existe
if not exist "config.env" (
    echo.
    echo [INFO] Criando arquivo de configuracao...
    copy config.env.example config.env
    echo [AVISO] Por favor, edite o arquivo config.env com suas configuracoes
    echo         especialmente a senha do banco PostgreSQL
)

echo.
echo ==========================================
echo    INSTALACAO SIMPLIFICADA CONCLUIDA!
echo ==========================================
echo.
echo Dependencias instaladas com sucesso!
echo.
echo Proximos passos:
echo 1. Configure o arquivo config.env com suas credenciais
echo 2. Instale o PostgreSQL se ainda nao tiver
echo 3. Crie o banco de dados: psql -U postgres -f database/init.sql
echo 4. Execute o sistema: python src/main.py
echo.
echo Para testar: python -m pytest tests/
echo.
pause

