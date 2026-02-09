# SimplyMobilizing Translation Tool - Setup Script
# Run: .\setup.ps1

$ErrorActionPreference = "Stop"

Write-Host "=== Translation Tool Setup ===" -ForegroundColor Cyan

# Check prerequisites
Write-Host "`nChecking prerequisites..." -ForegroundColor Yellow

# Check Python
try {
    $pythonVersion = python --version 2>&1
    Write-Host "  Python: $pythonVersion" -ForegroundColor Green
} catch {
    Write-Host "  Python not found. Please install Python 3.10+" -ForegroundColor Red
    exit 1
}

# Check Node.js
try {
    $nodeVersion = node --version 2>&1
    Write-Host "  Node.js: $nodeVersion" -ForegroundColor Green
} catch {
    Write-Host "  Node.js not found. Please install Node.js 18+" -ForegroundColor Red
    exit 1
}

# Check for .env file
if (-not (Test-Path ".env")) {
    Write-Host "`n  Warning: .env file not found!" -ForegroundColor Yellow
    Write-Host "  Create .env with: GEMINI_API_KEY=your_key_here" -ForegroundColor Yellow
}

# Backend setup
Write-Host "`nSetting up backend..." -ForegroundColor Yellow
Push-Location "translation-tool/backend"

if (-not (Test-Path "venv")) {
    Write-Host "  Creating virtual environment..."
    python -m venv venv
}

Write-Host "  Activating virtual environment..."
& .\venv\Scripts\Activate.ps1

Write-Host "  Installing Python dependencies..."
pip install -r requirements.txt --quiet

Pop-Location

# Frontend setup
Write-Host "`nSetting up frontend..." -ForegroundColor Yellow
Push-Location "translation-tool/frontend"

Write-Host "  Installing Node.js dependencies..."
npm install --silent

Pop-Location

Write-Host "`n=== Setup Complete ===" -ForegroundColor Green
Write-Host "`nTo run the application:" -ForegroundColor Cyan
Write-Host "  Backend:  cd translation-tool/backend; .\venv\Scripts\Activate.ps1; python run.py"
Write-Host "  Frontend: cd translation-tool/frontend; npm run dev"
Write-Host "`nOr use: .\start.ps1" -ForegroundColor Cyan
