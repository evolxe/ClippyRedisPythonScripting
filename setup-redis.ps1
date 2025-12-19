# PowerShell script to configure Redis connection and settings
# This script connects to the remote Redis instance and configures it

param(
    [string]$CredentialsFile = "credentials.json"
)

Write-Host "Setting up Redis configuration..." -ForegroundColor Green

# Load credentials from file
if (-not (Test-Path $CredentialsFile)) {
    Write-Host "Error: Credentials file not found: $CredentialsFile" -ForegroundColor Red
    Write-Host "Please create credentials.json with your Redis connection details." -ForegroundColor Yellow
    exit 1
}

try {
    $credentials = Get-Content $CredentialsFile | ConvertFrom-Json
    $RedisHost = $credentials.redis.host
    $Port = $credentials.redis.port
    $User = $credentials.redis.username
    $Password = $credentials.redis.password
    Write-Host "Loaded credentials from $CredentialsFile" -ForegroundColor Cyan
} catch {
    Write-Host "Error: Failed to load credentials from $CredentialsFile" -ForegroundColor Red
    Write-Host $_.Exception.Message -ForegroundColor Red
    exit 1
}

# Check if memurai-cli is available
$memuraiCli = "memurai-cli"
$redisCli = "redis-cli"

$cliCommand = $null
if (Get-Command $memuraiCli -ErrorAction SilentlyContinue) {
    $cliCommand = $memuraiCli
    Write-Host "Using Memurai CLI" -ForegroundColor Cyan
} elseif (Get-Command $redisCli -ErrorAction SilentlyContinue) {
    $cliCommand = $redisCli
    Write-Host "Using Redis CLI" -ForegroundColor Cyan
} else {
    Write-Host "Error: Neither memurai-cli nor redis-cli found in PATH" -ForegroundColor Red
    Write-Host "Please install Memurai Developer or add Redis CLI to your PATH" -ForegroundColor Yellow
    exit 1
}

# Build connection command
$connectionArgs = @(
    "-h", $RedisHost,
    "-p", $Port.ToString(),
    "-a", $Password
)

Write-Host "Connecting to Redis at $RedisHost`:$Port..." -ForegroundColor Cyan

# Test connection
Write-Host "Testing connection..." -ForegroundColor Cyan
$testResult = & $cliCommand $connectionArgs "PING" 2>&1
if ($LASTEXITCODE -eq 0 -and $testResult -match "PONG") {
    Write-Host "Connection successful!" -ForegroundColor Green
} else {
    Write-Host "Connection failed. Please check your credentials and network connection." -ForegroundColor Red
    Write-Host "Error: $testResult" -ForegroundColor Red
    exit 1
}

# Configure maxmemory (30,000 MB = 30,000 * 1024 * 1024 bytes = 31457280000 bytes)
Write-Host "Configuring maxmemory to 30,000 MB..." -ForegroundColor Cyan
$maxMemoryBytes = 30000 * 1024 * 1024
$memoryResult = & $cliCommand $connectionArgs "CONFIG" "SET" "maxmemory" $maxMemoryBytes.ToString() 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "Maxmemory configured successfully" -ForegroundColor Green
} else {
    Write-Host "Warning: Could not set maxmemory. Error: $memoryResult" -ForegroundColor Yellow
}

# Configure eviction policy
Write-Host "Configuring eviction policy to volatile-lru..." -ForegroundColor Cyan
$policyResult = & $cliCommand $connectionArgs "CONFIG" "SET" "maxmemory-policy" "volatile-lru" 2>&1
if ($LASTEXITCODE -eq 0) {
    Write-Host "Eviction policy configured successfully" -ForegroundColor Green
} else {
    Write-Host "Warning: Could not set eviction policy. Error: $policyResult" -ForegroundColor Yellow
}

# Verify configuration
Write-Host "`nVerifying configuration..." -ForegroundColor Cyan
$verifyMemory = & $cliCommand $connectionArgs "CONFIG" "GET" "maxmemory" 2>&1
$verifyPolicy = & $cliCommand $connectionArgs "CONFIG" "GET" "maxmemory-policy" 2>&1

Write-Host "Current maxmemory: $verifyMemory" -ForegroundColor White
Write-Host "Current maxmemory-policy: $verifyPolicy" -ForegroundColor White

# Get memory info
Write-Host "`nMemory Information:" -ForegroundColor Cyan
$infoMemory = & $cliCommand $connectionArgs "INFO" "memory" 2>&1
Write-Host $infoMemory -ForegroundColor White

Write-Host "`nConfiguration complete!" -ForegroundColor Green
Write-Host "You can now use the Redis instance for vector database indices." -ForegroundColor Cyan

