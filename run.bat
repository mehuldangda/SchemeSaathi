@echo off
setlocal
cd /d "%~dp0"

echo ===================================================
echo   SchemeSaathi - Local Backend ^& Frontend Launcher
echo ===================================================
echo.

if not exist ".env" (
    if exist ".env.example" (
        copy ".env.example" ".env" >nul
        echo [INFO] Created .env from .env.example.
        echo [INFO] Add your GROQ_API_KEY in .env to enable Groq RAG answers.
        echo.
    )
)

set "PYTHON_EXE=.venv\Scripts\python.exe"
if not exist "%PYTHON_EXE%" (
    echo [ERROR] Virtual environment not found at .venv\Scripts\python.exe
    echo         Create it first with:
    echo           python -m venv .venv
    echo           .venv\Scripts\pip install -r requirements.txt
    pause
    exit /b 1
)

if not exist "data\vector_store\index.faiss" (
    echo [INFO] FAISS vector index not found. Building index from verified PDFs...
    "%PYTHON_EXE%" -m app.ingestion.build_vector_index
    if errorlevel 1 (
        echo [ERROR] Failed to build FAISS vector index.
        pause
        exit /b 1
    )
)

echo [1/2] Starting FastAPI Backend on http://127.0.0.1:8000 ...
start "SchemeSaathi Backend (FastAPI :8000)" cmd /k ""%PYTHON_EXE%" -m uvicorn app.backend.main:app --host 127.0.0.1 --port 8000"

timeout /t 3 /nobreak >nul

echo [2/2] Starting Streamlit Frontend on http://localhost:8501 ...
echo       Close the FastAPI Backend window when done to stop the backend server.
echo.
"%PYTHON_EXE%" -m streamlit run app/frontend/streamlit_app.py --server.port 8501

endlocal
