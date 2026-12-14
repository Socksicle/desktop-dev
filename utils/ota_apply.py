"""Windows OTA transaction run outside the Socksicle executable."""

APPLY_SCRIPT = r"""
param([Parameter(Mandatory=$true)][string]$Job,
      [Parameter(Mandatory=$true)][string]$App,
      [Parameter(Mandatory=$true)][int]$ParentId)
$ErrorActionPreference = 'Stop'
if ($PSVersionTable.PSVersion.Major -lt 5) { throw 'Windows PowerShell 5 is required' }
$exe = Join-Path $App 'Socksicle.exe'
$stage = Join-Path $Job 'stage'
$backup = Join-Path $Job 'backup'
$result = Join-Path (Split-Path -Parent $Job) 'last-result.json'
$nonce = [Guid]::NewGuid().ToString('N')
$changed = New-Object System.Collections.Generic.List[object]
$dirs = New-Object System.Collections.Generic.List[string]

function Safe-Child([string]$root, [string]$path) {
    $out = $root
    foreach ($part in $path.Split('/')) {
        if ($part -notmatch '^[A-Za-z0-9_. @+!-]{1,120}$' -or
            $part -match '[. ]$|^(con|prn|aux|nul|com[0-9]|lpt[0-9])(\.|$)') {
            throw 'Invalid update path'
        }
        $out = Join-Path $out $part
        $attrs = Get-Item -LiteralPath $out -Force -ErrorAction SilentlyContinue
        if ($null -ne $attrs -and ($attrs.Attributes -band [IO.FileAttributes]::ReparsePoint)) {
            throw 'A link in the update path is not allowed'
        }
    }
    return $out
}
function File-Sha([string]$path) {
    $file = [IO.File]::OpenRead($path)
    $hasher = [Security.Cryptography.SHA256]::Create()
    try { return [BitConverter]::ToString($hasher.ComputeHash($file)).Replace('-', '').ToLowerInvariant() }
    finally {
        $hasher.Dispose()
        $file.Dispose()
    }
}
function Ensure-InstallDir([string]$path) {
    if ([IO.Directory]::Exists($path)) { return }
    Ensure-InstallDir ([IO.Path]::GetDirectoryName($path))
    [void][IO.Directory]::CreateDirectory($path)
    $dirs.Add($path)
}
function Write-Result([string]$status) {
    $temp = Join-Path $Job 'result.json'
    $value = @{ status = $status; version = $plan.version; job = (Split-Path -Leaf $Job) } | ConvertTo-Json -Compress
    [IO.File]::WriteAllText($temp, $value)
    Move-Item -LiteralPath $temp -Destination $result -Force
}
function Replace-File([string]$from, [string]$to) {
    $pending = "$to.socksicle-$nonce.tmp"
    try {
        [IO.File]::Copy($from, $pending, $false)
        if ([IO.File]::Exists($to)) {
            [IO.File]::Replace($pending, $to, [NullString]::Value)
        } else {
            [IO.File]::Move($pending, $to)
        }
    } finally {
        if ([IO.File]::Exists($pending)) { [IO.File]::Delete($pending) }
    }
}
$plan = Get-Content -LiteralPath (Join-Path $Job 'plan.json') -Raw | ConvertFrom-Json
if ($plan.version -notmatch '^\d+\.\d+\.\d+(-[A-Za-z0-9]+([.-][A-Za-z0-9]+)*)?$' -or
    $plan.files.Count -lt 4 -or $plan.files.Count -gt 4000) { throw 'Invalid update plan' }
$parent = [Diagnostics.Process]::GetProcessById($ParentId)
if ($parent.MainModule.FileName -ine $exe) { throw 'Unexpected running host' }
# Keep a handle to the actual process, not a repeatedly looked-up PID.
$null = $parent.Handle
$lockPath = Join-Path (Split-Path -Parent $Job) 'apply.lock'
$lock = [IO.File]::Open($lockPath, 'OpenOrCreate', 'ReadWrite', 'None')
try {
    [IO.File]::WriteAllText((Join-Path $Job 'ready'), $nonce)
    if (-not $parent.WaitForExit(60000)) {
        Write-Result 'shutdown_timeout'
        return
    }
    if ($parent.ExitCode -ne 0) {
        Write-Result 'shutdown_failed'
        Start-Process -FilePath $exe -WorkingDirectory $App
        return
    }
    $inTest = $null
    $allowRestore = $true
    $rollbackStatus = 'rolled_back'
    try {
        $targets = @{}
        foreach ($entry in $plan.files) {
            $rel = [string]$entry.path
            if ($rel -cnotmatch '^(pyproject\.toml|(socksicle_core|ui|utils)\.[a-zA-Z0-9_-]+\.pyd|(assets|data)/.+)$' -or
                $entry.sha256 -cnotmatch '^[a-f0-9]{64}$' -or $targets.ContainsKey($rel)) {
                throw 'Unexpected staged update entry'
            }
            $targets[$rel] = $true
            $src = Safe-Child $stage $rel
            $dst = Safe-Child $App $rel
            if ((File-Sha $src) -cne $entry.sha256) { throw 'Staged update file no longer matches' }
            $exists = [IO.File]::Exists($dst)
            if ($exists -and (File-Sha $dst) -ceq $entry.sha256) { continue }
            $copy = Safe-Child $backup $rel
            if ($exists) {
                [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName($copy))
                [IO.File]::Copy($dst, $copy)
                if ((File-Sha $copy) -cne (File-Sha $dst)) { throw 'Update backup verification failed' }
            }
            $changed.Add(@{ dest = $dst; backup = $copy; existed = $exists })
            Ensure-InstallDir ([IO.Path]::GetDirectoryName($dst))
            Replace-File $src $dst
            if ((File-Sha $dst) -cne $entry.sha256) { throw 'Installed file did not verify' }
        }

        $env:SOCKSICLE_BASE_TEST_DIR = $Job
        $env:SOCKSICLE_BASE_TEST_NONCE = $nonce
        try {
            $inTest = Start-Process -FilePath $exe -WorkingDirectory $App -ArgumentList @('--base-test', $plan.version) -PassThru -WindowStyle Hidden
        } finally {
            Remove-Item Env:\SOCKSICLE_BASE_TEST_DIR -ErrorAction SilentlyContinue
            Remove-Item Env:\SOCKSICLE_BASE_TEST_NONCE -ErrorAction SilentlyContinue
        }
        if (-not $inTest.WaitForExit(25000)) {
            $allowRestore = $false
            $rollbackStatus = 'rolled_back_timeout'
            $inTest.Kill()
            $allowRestore = $inTest.WaitForExit(5000)
            throw 'Base test timed out'
        }
        $proof = Join-Path $Job 'base-test.ok'
        if ($inTest.ExitCode -ne 0 -or -not [IO.File]::Exists($proof) -or
            [IO.File]::ReadAllText($proof) -cne "$nonce/$($plan.version)") {
            throw 'New build failed its base test'
        }
        Write-Result 'success'
        Start-Process -FilePath $exe -WorkingDirectory $App
        foreach ($item in $changed) {
            if ($item.existed) { Remove-Item -LiteralPath $item.backup -ErrorAction SilentlyContinue }
        }
    } catch {
        [Console]::Error.WriteLine($_.Exception.Message)
        if ($null -ne $inTest -and -not $inTest.HasExited) { $allowRestore = $false }
        $recovered = $allowRestore
        if ($allowRestore) {
            for ($i = $changed.Count - 1; $i -ge 0; $i--) {
                $item = $changed[$i]
                try {
                    if ($item.existed) {
                        Replace-File $item.backup $item.dest
                        if ((File-Sha $item.dest) -cne (File-Sha $item.backup)) { throw 'Rollback verification failed' }
                    } elseif ([IO.File]::Exists($item.dest)) {
                        [IO.File]::Delete($item.dest)
                    }
                } catch { $recovered = $false }
            }
            for ($i = $dirs.Count - 1; $i -ge 0; $i--) {
                try { [IO.Directory]::Delete($dirs[$i], $false) } catch { }
            }
        }
        if ($recovered) {
            Write-Result $rollbackStatus
            Start-Process -FilePath $exe -WorkingDirectory $App
        } else {
            Write-Result 'recovery_needed'
            # Keep the backup; never start a partly restored installation.
        }
    }
} finally {
    $lock.Dispose()
    $parent.Dispose()
}
"""
