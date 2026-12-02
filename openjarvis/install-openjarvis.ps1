# OpenJarvis Windows installer
# Official installer URL from the OpenJarvis project documentation.

$ErrorActionPreference = "Stop"

Write-Host "=== OpenJarvis Windows installation ===" -ForegroundColor Cyan
Write-Host ""

$installer = "https://open-jarvis.github.io/OpenJarvis/install.ps1"

Write-Host "Downloading and starting the official OpenJarvis installer..." -ForegroundColor Yellow
irm $installer | iex

Write-Host ""
Write-Host "OpenJarvis installation finished." -ForegroundColor Green
Write-Host "Run: jarvis" -ForegroundColor Green
Write-Host "GUI: jarvis gui" -ForegroundColor Green
