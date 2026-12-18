# Genera dist\LinkSaver\LinkSaver.exe (carpeta autocontenida, no requiere Python).
# Uso: .\build.ps1
Set-Location $PSScriptRoot

.\venv\Scripts\python.exe -m PyInstaller --noconfirm --clean --windowed `
    --name LinkSaver `
    --exclude-module numpy `
    main.py
if ($LASTEXITCODE -ne 0) { throw "PyInstaller falló" }

Write-Host "Listo: dist\LinkSaver\LinkSaver.exe"
