# Rebuild into build/native and compare with the checked-in modules.
param(
    [string]$LlvmBin = "$env:ProgramFiles\LLVM\bin",
    [string]$Python = 'python'
)
$ErrorActionPreference = 'Stop'
Push-Location -LiteralPath (Split-Path -Parent $PSScriptRoot)
try {
    $out = 'build/native'
    New-Item -ItemType Directory -Path $out -Force | Out-Null
    $flags = @('--target=x86_64-pc-windows-msvc', '-fno-jump-tables', '-Wall', '-Werror',
               '-O2', '-ffreestanding', '-fno-stack-protector', '-funwind-tables', '-fno-builtin')
    # The linked DLL name is embedded in the read-only data.
    foreach ($name in 'plan-sd', 'plan-hd', 'render') {
        $source = 'native/controls.c'
        $packer = 'native/pack.py'
        $defines = @()
        $options = @()
        if ($name -eq 'plan-hd') {
            $defines = @('-DCMTS_HD')
            $options = @('--hd')
        } elseif ($name -eq 'render') {
            $source = 'native/render.c'
            $packer = 'native/pack_render.py'
        }
        & (Join-Path $LlvmBin 'clang.exe') @flags @defines -c $source -o "$out/$name.obj"
        if ($LASTEXITCODE) { throw "Compilation failed for $name" }
        & (Join-Path $LlvmBin 'lld-link.exe') /dll /noentry /nodefaultlib "/out:$out/$name.dll" /timestamp:0 /base:0x180000000 "$out/$name.obj"
        if ($LASTEXITCODE) { throw "Linking failed for $name" }
        & $Python $packer "$out/$name.dll" @options --check
        if ($LASTEXITCODE) { throw "Verification failed for $name" }
    }
} finally {
    Pop-Location
}
