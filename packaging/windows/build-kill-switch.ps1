param([string] $Destination = (Join-Path $PSScriptRoot "../.."))

$ErrorActionPreference = 'Stop'
if (-not (Get-Command cl.exe -ErrorAction SilentlyContinue)) {
    throw 'Run this script from an x64 Visual Studio Developer PowerShell (Windows SDK required).'
}

$destinationPath = (Resolve-Path -LiteralPath $Destination).Path
$scratch = Join-Path ([System.IO.Path]::GetTempPath()) ([System.IO.Path]::GetRandomFileName())
$null = New-Item -ItemType Directory -Path $scratch
try {
    Push-Location -LiteralPath $scratch
    try {
        $source = Join-Path $PSScriptRoot 'kill_switch.cpp'
        & cl.exe /nologo /std:c++17 /EHsc /O2 /W4 /WX /MT /LD $source /link /MACHINE:X64 /OUT:socksicle-wfp.dll fwpuclnt.lib iphlpapi.lib ws2_32.lib
        if ($LASTEXITCODE -ne 0) { throw "WFP backend build failed (exit $LASTEXITCODE)" }
        Copy-Item -LiteralPath 'socksicle-wfp.dll' -Destination $destinationPath -Force
    } finally { Pop-Location }
} finally { Remove-Item -LiteralPath $scratch -Recurse -Force }
