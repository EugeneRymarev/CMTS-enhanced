# Build the standalone patcher from the checked-in Python and native modules.
param([string]$Python = 'python')
$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
try {
    & $Python -m PyInstaller --onefile --console --noupx --name CMTS-enhanced --specpath build --version-file "$PSScriptRoot/version.txt" patcher.py
    if ($LASTEXITCODE) { throw 'PyInstaller build failed' }
} finally {
    Pop-Location
}
