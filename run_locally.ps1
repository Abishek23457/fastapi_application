$ErrorActionPreference = "Stop"

Write-Host "Setting up Backend..."
Set-Location backend

# Ensure correct python version
Write-Host "Syncing backend dependencies (Python 3.12) [Skipping dev packages]..."
uv sync --no-dev --python 3.12

Write-Host "Initializing Database (SQLite)..."
$env:POSTGRES_SERVER = "sqlite"
uv run --no-dev python app/initial_data.py

Write-Host "Starting Backend Server in background..."
Start-Process -NoNewWindow uv "run --no-dev fastapi dev app/main.py --port 8000"

Set-Location ..

Write-Host "Setting up Frontend..."
Set-Location frontend

if (-not (Test-Path "node_modules")) {
    Write-Host "Installing frontend dependencies..."
    npm install
}
else {
    Write-Host "Frontend dependencies found. If it fails, delete node_modules and try again."
}

Write-Host "Starting Frontend..."
npm run dev
