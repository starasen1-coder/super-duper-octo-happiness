# Start OpenJarvis
$ErrorActionPreference = "Stop"

if (Get-Command jarvis -ErrorAction SilentlyContinue) {
    jarvis
} else {
    Write-Host "OpenJarvis is not installed. Run install-openjarvis.ps1 first." -ForegroundColor Red
    exit 1
}
