@echo off
REM RPGIA - Windows Environment Initialization Script
REM This script sets up the development environment for the D&D Rules Engine

echo.
echo ========================================
echo RPGIA - D&D Rules Engine Setup
echo ========================================
echo.

REM Check if Python is installed
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    echo Please install Python 3.11+ from https://python.org
    pause
    exit /b 1
)

echo ✓ Python found
python --version

REM Check Python version
for /f "tokens=2" %%i in ('python --version 2^>^&1') do set PYTHON_VERSION=%%i
for /f "tokens=2 delims=." %%i in ("%PYTHON_VERSION%") do set PYTHON_MAJOR=%%i
for /f "tokens=3 delims=." %%i in ("%PYTHON_VERSION%") do set PYTHON_MINOR=%%i

if %PYTHON_MAJOR% LSS 3 (
    echo ERROR: Python 3.11+ required, found version %PYTHON_VERSION%
    pause
    exit /b 1
)

if %PYTHON_MAJOR% EQU 3 (
    if %PYTHON_MINOR% LSS 11 (
        echo ERROR: Python 3.11+ required, found version %PYTHON_VERSION%
        pause
        exit /b 1
    )
)

echo ✓ Python version %PYTHON_VERSION% is compatible

REM Upgrade pip
echo.
echo Upgrading pip...
python -m pip install --upgrade pip

REM Install dependencies
echo.
echo Installing Python dependencies...
pip install -r requirements.txt

if errorlevel 1 (
    echo ERROR: Failed to install dependencies
    echo Please check the requirements.txt file and try again
    pause
    exit /b 1
)

echo ✓ Dependencies installed successfully

REM Create necessary directories
echo.
echo Creating project directories...
if not exist "data\rules" mkdir "data\rules"
if not exist "tests\fixtures" mkdir "tests\fixtures"
if not exist "logs" mkdir "logs"

echo ✓ Directories created

REM Test the installation
echo.
echo Testing installation...
python tools\rpgia_cli.py test-rules

if errorlevel 1 (
    echo ERROR: Tests failed
    echo Please check the installation and try again
    pause
    exit /b 1
)

echo ✓ Tests passed

REM Optional: Check for PostgreSQL
echo.
echo Checking for PostgreSQL...
psql --version >nul 2>&1
if errorlevel 1 (
    echo ⚠️  PostgreSQL not found in PATH
    echo   - JSON fallback will be used for data storage
    echo   - Install PostgreSQL for full database support
    echo   - Download from: https://postgresql.org/download/windows/
) else (
    echo ✓ PostgreSQL found
    psql --version
)

echo.
echo ========================================
echo Setup Complete!
echo ========================================
echo.
echo Next steps:
echo 1. Create a character: python tools\rpgia_cli.py new-character --name "Hero" --preset fighter
echo 2. Simulate combat: python tools\rpgia_cli.py simulate-attack --attacker "Hero" --target "Goblin" --times 3
echo 3. Import Aurora data: python tools\rpgia_cli.py import-aurora --path "Aurora\" --enforce-srd yes
echo.
echo For more information, see README.md
echo.
pause
