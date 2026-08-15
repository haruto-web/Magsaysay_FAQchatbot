@echo off
REM Setup script for Magsaysay Academy FAQ Chatbot (Windows)
REM This script automates the initial setup

echo.
echo ===============================================
echo   Magsaysay Academy FAQ Chatbot Setup
echo ===============================================
echo.

REM Create directories
echo [*] Creating directories...
if not exist documents\pdfs mkdir documents\pdfs
if not exist chroma_data mkdir chroma_data
echo [OK] Directories created
echo.

REM Setup backend
echo [*] Setting up backend...
cd backend

REM Create virtual environment
if not exist venv (
    echo Creating virtual environment...
    python -m venv venv
    echo [OK] Virtual environment created
) else (
    echo [!] Virtual environment already exists
)

REM Activate virtual environment
call venv\Scripts\activate.bat

REM Install requirements
echo Installing Python dependencies...
pip install -r requirements.txt >nul 2>&1
echo [OK] Dependencies installed
echo.

REM Create .env file if it doesn't exist
if not exist .env (
    echo Creating .env file from template...
    copy .env.example .env >nul
    echo [!] Please edit .env and add your OpenAI API key
) else (
    echo [!] .env file already exists
)
echo.

REM Initialize database
echo Initializing database...
python -c "from database import init_db; init_db()" >nul 2>&1
echo [OK] Database initialized
echo.

cd ..

echo.
echo ===============================================
echo   Setup Complete!
echo ===============================================
echo.
echo Next steps:
echo 1. Edit backend\.env and add your OpenAI API key
echo 2. Start backend: cd backend ^& python main.py
echo 3. In another terminal, start frontend: cd frontend ^& python -m http.server 3000
echo 4. Open http://localhost:3000 in your browser
echo.
echo For more info, see QUICKSTART.md
echo.
pause
