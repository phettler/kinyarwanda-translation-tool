# SimplyMobilizing Translation Tool - Start Script
# Run: .\start.ps1

Write-Host "=== Starting Translation Tool ===" -ForegroundColor Cyan

# Start backend in new terminal
Write-Host "Starting backend on http://127.0.0.1:8000" -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\translation-tool\backend'; .\venv\Scripts\Activate.ps1; python run.py"

# Give backend a moment to start
Start-Sleep -Seconds 2

# Start frontend in new terminal
Write-Host "Starting frontend on http://localhost:5173" -ForegroundColor Yellow
Start-Process powershell -ArgumentList "-NoExit", "-Command", "cd '$PWD\translation-tool\frontend'; npm run dev"

Write-Host "`n=== Both servers starting ===" -ForegroundColor Green
Write-Host "Frontend: http://localhost:5173" -ForegroundColor Cyan
Write-Host "Backend:  http://127.0.0.1:8000" -ForegroundColor Cyan
