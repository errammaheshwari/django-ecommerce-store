$ErrorActionPreference = "Stop"
Set-Location $PSScriptRoot
if (Test-Path ".python\python.exe") {
    $python = (Resolve-Path ".python\python.exe").Path
} elseif (Get-Command py -ErrorAction SilentlyContinue) {
    $python = "py"
} else {
    $python = "python"
}
if (-not (Test-Path ".venv\Scripts\python.exe")) {
    & $python -m venv .venv
    if ($LASTEXITCODE -ne 0) { throw "Could not create the Python environment." }
}
$venvPython = (Resolve-Path ".venv\Scripts\python.exe").Path
& $venvPython -m pip install -r requirements.txt
if ($LASTEXITCODE -ne 0) { throw "Could not install dependencies." }
& $venvPython manage.py migrate
if ($LASTEXITCODE -ne 0) { throw "Database setup failed." }
& $venvPython manage.py seed_store
if ($LASTEXITCODE -ne 0) { throw "Sample catalog setup failed." }
Write-Host "Ready. Run .\start.ps1 to open the store."
