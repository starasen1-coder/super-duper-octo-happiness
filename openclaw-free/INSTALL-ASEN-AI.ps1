$ErrorActionPreference = "Stop"

# Official OpenClaw Windows Hub release v2026.12.16 (x64).
$Version = "v2026.12.16"
$Url = "https://github.com/openclaw/openclaw-windows-node/releases/download/v2026.12.16/OpenClawCompanion-Setup-x64.exe"
$ExpectedSha256 = "ebb521fae99694c22aa8888d4eb1f3bf815987817d19783f30ef6b8f01013238"
$Installer = Join-Path $env:TEMP "OpenClawCompanion-Setup-x64-$Version.exe"

Write-Host "ASEN AI — OpenClaw Windows Hub installer" -ForegroundColor Cyan
Write-Host "This installs the local agent application. It does not install a local AI model or enable trading."

$os = Get-CimInstance Win32_OperatingSystem
$build = [int]($os.BuildNumber)
if ($build -lt 19042) {
    throw "Windows 10 20H2 (build 19042) or newer is required. Detected build: $build"
}
if ([Environment]::Is64BitOperatingSystem -ne $true) {
    throw "This installer is for 64-bit Windows."
}

Write-Host "Downloading official release $Version..."
Invoke-WebRequest -Uri $Url -OutFile $Installer -UseBasicParsing

$actual = (Get-FileHash -Path $Installer -Algorithm SHA256).Hash.ToLowerInvariant()
if ($actual -ne $ExpectedSha256) {
    Remove-Item -LiteralPath $Installer -Force -ErrorAction SilentlyContinue
    throw "SHA-256 mismatch. Installer deleted. Expected $ExpectedSha256; got $actual"
}

Write-Host "SHA-256 verified." -ForegroundColor Green
$sig = Get-AuthenticodeSignature -FilePath $Installer
Write-Host "Authenticode status: $($sig.Status)"
if ($sig.Status -ne "Valid") {
    Remove-Item -LiteralPath $Installer -Force -ErrorAction SilentlyContinue
    throw "Authenticode signature is not valid. Installer deleted; stop here."
}

Write-Host "Starting installer. Follow the installer prompts."
Start-Process -FilePath $Installer -Wait

Write-Host ""
Write-Host "Next steps in OpenClaw Windows Hub:" -ForegroundColor Yellow
Write-Host "1. Open OpenClaw Companion from the Start menu."
Write-Host "2. Choose a local Gateway (native) if marked Recommended."
Write-Host "3. Choose OpenAI / Codex OAuth and sign in with your existing ChatGPT account."
Write-Host "4. Do NOT add an API key, payment method, or paid provider."
Write-Host "5. Do NOT enable public network access, messaging channels, or third-party plugins yet."
Write-Host "6. When the Gateway is healthy, run CONFIGURE-ASEN-AI.ps1 from this folder."
Write-Host ""
Write-Host "If Codex OAuth is unavailable to this Free account, stop and send the exact error. Do not upgrade or enable API billing."
