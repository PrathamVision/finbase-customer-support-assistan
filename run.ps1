# One-command setup and start (Windows). Run from the project folder.
$ErrorActionPreference = "Stop"
function Check { if ($LASTEXITCODE -ne 0) { throw "The last step failed. See the message above." } }
Set-Location "$PSScriptRoot\backend"
if (-not (Test-Path .env) -or (Select-String -Path .env -Pattern "your_api_key" -Quiet)) {
    $key = Read-Host "Paste your Gemini API key"
    (Get-Content .env.example) -replace "your_api_key", $key.Trim() | Set-Content .env -Encoding ascii
}
if (-not (Test-Path .env) -or (Select-String -Path .env -Pattern "your_api_key" -Quiet)) { py -3.12 -m venv venv; Check }
.\venv\Scripts\python.exe -m pip install -q -r requirements.txt; Check
.\venv\Scripts\python.exe -m app.services.vector_store; Check
Set-Location "$PSScriptRoot\frontend"
if (-not (Test-Path node_modules)) { npm install; Check }
Start-Process powershell -ArgumentList "-NoExit", "-Command", "Set-Location '$PSScriptRoot\backend'; .\venv\Scripts\python.exe -m uvicorn app.main:app"
Write-Host "Open http://localhost:5173 once the backend window says 'Application startup complete'."
npm run dev
