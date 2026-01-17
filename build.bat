@echo off
REM Universal Python Cross-Compiler - Windows

echo.
echo 🚀 Universal Python Cross-Compiler
echo.

cd /d "%~dp0"

REM Verificar Python
python --version >nul 2>&1
if %errorlevel% neq 0 (
    echo ❌ Python não encontrado!
    pause
    exit /b 1
)

echo ✓ Python encontrado

REM Criar venv se não existir
if not exist "venv" (
    echo 📦 Criando ambiente virtual...
    python -m venv venv
)

REM Ativar venv
call venv\Scripts\activate.bat

REM Atualizar pip
python -m pip install --upgrade pip -q

REM Executar build
echo.
python build.py %*

echo.
echo ✅ Build concluído!
echo.
echo 📁 Arquivos em: %cd%\release
pause

