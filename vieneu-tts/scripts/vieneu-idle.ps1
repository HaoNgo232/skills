param(
    [int]$IdleMinutes = 10,
    [int]$CpuThreshold = 15,
    [switch]$DryRun
)

$ErrorActionPreference = "SilentlyContinue"
$container = "vieneu-tts-api-cpu"
$stateFile = Join-Path $PSScriptRoot "vieneu-last-active.txt"
$logFile = Join-Path $PSScriptRoot "vieneu-idle.log"

function Write-IdleLog([string]$Message) {
    $ts = Get-Date -Format "yyyy-MM-dd HH:mm:ss"
    try {
        if ((Test-Path $logFile) -and ((Get-Item $logFile).Length -gt 1MB)) {
            Move-Item -Path $logFile -Destination ($logFile + ".old") -Force
        }
        Add-Content -Path $logFile -Value "$ts $Message" -Encoding UTF8
    } catch {}
}

# Docker daemon must be running for anything to do.
$dockerReady = $false
try {
    & docker info 2>$null | Out-Null
    if ($LASTEXITCODE -eq 0) { $dockerReady = $true }
} catch {}

if (-not $dockerReady) {
    if (Test-Path $stateFile) { Remove-Item -Path $stateFile -Force }
    exit 0
}

$status = (& docker inspect -f "{{.State.Status}}" $container 2>$null | Select-Object -First 1)
$ourRunning = ($status -eq "running")

$runningIds = @(& docker ps -q 2>$null)
$anyRunning = ($runningIds.Count -gt 0)

# If other containers are running and ours is not, leave Docker alone.
if (-not $ourRunning -and $anyRunning) {
    if (Test-Path $stateFile) { Remove-Item -Path $stateFile -Force }
    exit 0
}

$active = $false
if ($ourRunning) {
    $conns = @(Get-NetTCPConnection -LocalPort 8000 -State Established -ErrorAction SilentlyContinue)
    if ($conns.Count -gt 0) {
        $active = $true
    }
    if (-not $active) {
        $cpuRaw = (& docker stats --no-stream --format "{{.CPUPerc}}" $container 2>$null | Select-Object -First 1)
        if ($cpuRaw -match '([0-9]+(\.[0-9]+)?)%') {
            if ([double]$Matches[1] -gt $CpuThreshold) { $active = $true }
        }
    }
}

$now = Get-Date

if ($active) {
    Set-Content -Path $stateFile -Value $now.ToString("o") -Encoding UTF8
    exit 0
}

if (-not (Test-Path $stateFile)) {
    Set-Content -Path $stateFile -Value $now.ToString("o") -Encoding UTF8
    if ($DryRun) { Write-Output "Idle timer started at $($now.ToString('HH:mm:ss'))" }
    exit 0
}

$lastActive = (Get-Item $stateFile).LastWriteTime
$idleFor = ($now - $lastActive).TotalMinutes
if ($idleFor -lt $IdleMinutes) {
    if ($DryRun) {
        Write-Output ("Idle {0:N1}/{1} min" -f $idleFor, $IdleMinutes)
    }
    exit 0
}

if ($DryRun) {
    Write-Output ("DRY-RUN: idle {0:N1} min -> would stop container, Docker Desktop and WSL2" -f $idleFor)
    exit 0
}

Write-IdleLog ("Idle {0:N1} min; stopping service to free RAM." -f $idleFor)

if ($ourRunning) {
    & docker stop -t 20 $container 2>$null | Out-Null
}

$stillRunning = @(& docker ps -q 2>$null)
if ($stillRunning.Count -eq 0) {
    & docker desktop stop --timeout 30 2>$null | Out-Null
    & wsl --shutdown 2>$null | Out-Null
    Write-IdleLog "Stopped container, Docker Desktop and WSL2."
} else {
    Write-IdleLog "Stopped container only (other Docker containers are running)."
}

if (Test-Path $stateFile) { Remove-Item -Path $stateFile -Force }
