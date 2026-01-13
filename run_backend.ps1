Set-Location "$PSScriptRoot\backend"
& ".\.venv\Scripts\Activate.ps1"
python -m fastapi run --reload app/main.py
