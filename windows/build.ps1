# Build one or both editions. The SD build works from a source archive.
param(
    [string]$Python = 'python',
    [ValidateSet('SD', 'HD', 'Both')][string]$Edition = 'SD'
)
$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
try {
    $editions = if ($Edition -eq 'Both') { 'SD', 'HD' } else { $Edition.ToUpperInvariant() }
    foreach ($variant in $editions) {
        $name = "CMTS-enhanced-$variant"
        $assets = @()
        if ($variant -eq 'HD') {
            & $Python -B -c 'from cmts import textures as t; import sys; sys.exit(0 if all(t.digest(t.BUNDLE / name) == digest for name, digest in t.ATLAS.items()) else 1)'
            if ($LASTEXITCODE) { throw 'HD textures missing or invalid. Use the full Git checkout.' }
            foreach ($atlas in 'build.png', 'pack.png', 'people.png') {
                $assets += @('--add-data', "$PSScriptRoot/../gfx/hd4x/${atlas}:gfx/hd4x")
            }
        }
        & $Python -m PyInstaller --onefile --console --noupx --name $name --specpath build --version-file "$PSScriptRoot/version.txt" @assets patcher.py
        if ($LASTEXITCODE) { throw "PyInstaller build failed for $variant" }
    }
} finally {
    Pop-Location
}
