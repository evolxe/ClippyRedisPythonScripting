# PowerShell script to install Memurai Developer
# Memurai is a Redis-compatible server for Windows

Write-Host "Installing Memurai Developer..." -ForegroundColor Green

# Check if Memurai is already installed
$memuraiPath = "C:\Program Files\Memurai\memurai.exe"
if (Test-Path $memuraiPath) {
    Write-Host "Memurai is already installed at $memuraiPath" -ForegroundColor Yellow
    Write-Host "Checking version..." -ForegroundColor Cyan
    & $memuraiPath --version
    exit 0
}

# Download Memurai Developer
Write-Host "Downloading Memurai Developer installer..." -ForegroundColor Cyan
$downloadUrl = "https://www.memurai.com/getting-started"
$installerPath = "$env:TEMP\memurai-developer-installer.exe"

Write-Host "Please download Memurai Developer from: $downloadUrl" -ForegroundColor Yellow
Write-Host "Or use the direct download link if available." -ForegroundColor Yellow
Write-Host ""
Write-Host "After downloading, run the installer manually, or if you have the installer path, update this script." -ForegroundColor Yellow

# Alternative: If you have direct download link, uncomment and use:
# Invoke-WebRequest -Uri $downloadUrl -OutFile $installerPath
# Start-Process -FilePath $installerPath -Wait

Write-Host ""
Write-Host "Installation steps:" -ForegroundColor Green
Write-Host "1. Visit: https://www.memurai.com/getting-started" -ForegroundColor White
Write-Host "2. Download Memurai Developer" -ForegroundColor White
Write-Host "3. Run the installer" -ForegroundColor White
Write-Host "4. Follow the installation wizard" -ForegroundColor White
Write-Host ""
Write-Host "After installation, run: .\setup-redis.ps1" -ForegroundColor Cyan

