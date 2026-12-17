# Launch SchemeSaathi FastAPI Backend + Streamlit Frontend locally
$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent (Split-Path -Parent $MyInvocation.MyCommand.Path)
Set-Location $Root

if (-not (Test-Path ".env")) {
    Copy-Item ".env.example" ".env"
    Write-Host "Created .env from .env.example. Add your GEMINI_API_KEY in .env to enable Gemini synthesis." -ForegroundColor Yellow
}

$Python = Join-Path $Root ".venv\Scripts\python.exe"
if (-not (Test-Path $Python)) {
    Write-Error "Virtual environment not found at .venv. Create it first and install requirements.txt."
    exit 1
}

Write-Host "Starting FastAPI backend on http://127.0.0.1:8000 ..." -ForegroundColor Cyan
$Backend = Start-Process -FilePath $Python -ArgumentList "-m", "uvicorn", "app.backend.main:app", "--host", "127.0.0.1", "--port", "8000" -PassThru -NoNewWindow

try {
    Start-Sleep -Seconds 2
    Write-Host "Starting Streamlit frontend on http://localhost:8501 ..." -ForegroundColor Green
    & $Python -m streamlit run app/frontend/streamlit_app.py --server.port 8501
}
finally {
    if ($Backend -and -not $Backend.HasExited) {
        Write-Host "Stopping FastAPI backend..." -ForegroundColor Yellow
        Stop-Process -Id $Backend.Id -Force
    }
}
