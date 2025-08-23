@echo off
REM RPGIA - Windows Test Runner Script
REM This script runs the test suite for the D&D Rules Engine

echo.
echo ========================================
echo RPGIA - Test Suite Runner
echo ========================================
echo.

REM Check if we're in the right directory
if not exist "requirements.txt" (
    echo ERROR: requirements.txt not found
    echo Please run this script from the RPGIA project root directory
    pause
    exit /b 1
)

REM Check if Python is available
python --version >nul 2>&1
if errorlevel 1 (
    echo ERROR: Python is not installed or not in PATH
    pause
    exit /b 1
)

REM Check if pytest is installed
python -c "import pytest" >nul 2>&1
if errorlevel 1 (
    echo ERROR: pytest not found
    echo Please run scripts\win\init_env.bat first
    pause
    exit /b 1
)

echo ✓ Environment ready for testing

REM Parse command line arguments
set TEST_TYPE=all
set VERBOSE=
set COVERAGE=

:parse_args
if "%1"=="" goto :run_tests
if "%1"=="--rules" set TEST_TYPE=rules
if "%1"=="--combat" set TEST_TYPE=combat
if "%1"=="--aurora" set TEST_TYPE=aurora
if "%1"=="--integration" set TEST_TYPE=integration
if "%1"=="--verbose" set VERBOSE=-v
if "%1"=="--coverage" set COVERAGE=--cov=src --cov-report=html
shift
goto :parse_args

:run_tests
echo.
echo Running tests: %TEST_TYPE%
if defined VERBOSE echo Verbose mode enabled
if defined COVERAGE echo Coverage reporting enabled
echo.

REM Run basic rules test first
echo Running basic rules test...
python tools\rpgia_cli.py test-rules
if errorlevel 1 (
    echo ERROR: Basic rules test failed
    pause
    exit /b 1
)
echo ✓ Basic rules test passed
echo.

REM Run specific test categories
if "%TEST_TYPE%"=="all" (
    echo Running all tests...
    python -m pytest tests\ %VERBOSE% %COVERAGE%
) else if "%TEST_TYPE%"=="rules" (
    echo Running rules tests...
    python -m pytest tests\test_rules\ %VERBOSE% %COVERAGE%
) else if "%TEST_TYPE%"=="combat" (
    echo Running combat tests...
    python -m pytest tests\test_combat\ %VERBOSE% %COVERAGE%
) else if "%TEST_TYPE%"=="aurora" (
    echo Running Aurora parser tests...
    python -m pytest tests\test_aurora\ %VERBOSE% %COVERAGE%
) else if "%TEST_TYPE%"=="integration" (
    echo Running integration tests...
    python -m pytest tests\test_integration\ %VERBOSE% %COVERAGE%
)

if errorlevel 1 (
    echo.
    echo ❌ Some tests failed
    echo Check the output above for details
    pause
    exit /b 1
)

echo.
echo ========================================
echo ✓ All tests passed!
echo ========================================
echo.

if defined COVERAGE (
    echo Coverage report generated in htmlcov\index.html
    echo Open it in your browser to view detailed coverage
    echo.
)

echo Test Summary:
echo - Test type: %TEST_TYPE%
echo - Verbose: %VERBOSE%
echo - Coverage: %COVERAGE%
echo.
pause
