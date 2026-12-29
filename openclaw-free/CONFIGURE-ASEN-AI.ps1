$ErrorActionPreference = "Stop"

$Source = Split-Path -Parent $MyInvocation.MyCommand.Path
$Workspace = Join-Path $env:USERPROFILE "ASEN_AI\workspace"
$StateDir = Join-Path $env:USERPROFILE ".openclaw"
$Cli = Join-Path $StateDir "bin\openclaw.cmd"

if (-not (Test-Path $Cli)) {
    $cmd = Get-Command openclaw -ErrorAction SilentlyContinue
    if ($cmd) { $Cli = $cmd.Source }
}
if (-not (Test-Path $Cli)) {
    throw "OpenClaw CLI was not found. Complete the Windows Hub first-run setup, then run this script again."
}

New-Item -ItemType Directory -Force -Path $Workspace | Out-Null
$files = @("AGENTS.md", "SOUL.md", "IDENTITY.md", "USER.md", "MEMORY.md")
foreach ($name in $files) {
    $from = Join-Path $Source $name
    if (-not (Test-Path $from)) { throw "Required profile file missing: $from" }
    Copy-Item -LiteralPath $from -Destination (Join-Path $Workspace $name) -Force
}

function Invoke-OpenClaw {
    param([string[]]$Arguments)
    & $Cli @Arguments
    if ($LASTEXITCODE -ne 0) {
        throw "OpenClaw command failed: openclaw $($Arguments -join ' ') (exit $LASTEXITCODE)"
    }
}

# Configure a dedicated workspace and conservative local security defaults.
Invoke-OpenClaw @("config", "set", "agents.defaults.workspace", $Workspace)
Invoke-OpenClaw @("config", "set", "agents.defaults.skipBootstrap", "true")
Invoke-OpenClaw @("config", "set", "tools.fs.workspaceOnly", "true")
Invoke-OpenClaw @("config", "set", "tools.exec.applyPatch.workspaceOnly", "true")
Invoke-OpenClaw @("config", "set", "tools.exec.mode", "ask")
Invoke-OpenClaw @("config", "set", "tools.exec.askFallback", "deny")
Invoke-OpenClaw @("config", "set", "tools.exec.strictInlineEval", "true")
Invoke-OpenClaw @("config", "set", "tools.elevated.enabled", "false")
Invoke-OpenClaw @("config", "set", "gateway.bind", "loopback")

Write-Host ""
Write-Host "ASEN AI workspace configured: $Workspace" -ForegroundColor Green

Write-Host ""
Write-Host "Validating configuration..."
& $Cli config validate
$configStatus = $LASTEXITCODE

Write-Host ""
Write-Host "Checking saved model authentication status (no live model request)... "
& $Cli models status --check
$modelStatus = $LASTEXITCODE

Write-Host ""
Write-Host "Running security audit..."
& $Cli security audit
$auditStatus = $LASTEXITCODE

Write-Host ""
Write-Host "Checking Gateway..."
& $Cli gateway status --json
$gatewayStatus = $LASTEXITCODE

Write-Host ""
if ($configStatus -ne 0 -or $modelStatus -ne 0 -or $auditStatus -ne 0 -or $gatewayStatus -ne 0) {
    Write-Warning "At least one readiness check needs attention. Do not expose the Gateway to the Internet. Send the exact diagnostics for review."
} else {
    Write-Host "Base checks completed. Open the agent UI with: openclaw dashboard" -ForegroundColor Green
}
Write-Host "Initial file access is limited to the ASEN_AI workspace. Command execution requires approval."
Write-Host "No MT5 terminal, broker account, or live trading access has been enabled."
