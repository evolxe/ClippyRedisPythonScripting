# PowerShell script to create Clippy-specific indices for vector database
# Creates indices for Clippy docs and feedback in both PROD and TEST environments

param(
    [string]$CredentialsFile = "credentials.json"
)

Write-Host "Creating Clippy indices for vector database..." -ForegroundColor Green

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

# Check if Python is available (preferred method)
if (Get-Command python -ErrorAction SilentlyContinue) {
    Write-Host "Using Python to create indices..." -ForegroundColor Cyan
    python create-clippy-indices.py
    exit $LASTEXITCODE
}

# Fallback to CLI if Python not available
Write-Host "Python not found, using CLI method..." -ForegroundColor Yellow

# Check if memurai-cli is available
$memuraiCli = "memurai-cli"
$redisCli = "redis-cli"

$cliCommand = $null
if (Get-Command $memuraiCli -ErrorAction SilentlyContinue) {
    $cliCommand = $memuraiCli
} elseif (Get-Command $redisCli -ErrorAction SilentlyContinue) {
    $cliCommand = $redisCli
} else {
    Write-Host "Error: Neither memurai-cli nor redis-cli found in PATH" -ForegroundColor Red
    Write-Host "Please install Memurai Developer or use Python (python create-clippy-indices.py)" -ForegroundColor Yellow
    exit 1
}

$connectionArgs = @(
    "-h", $RedisHost,
    "-p", $Port.ToString(),
    "-a", $Password
)

# Test connection
Write-Host "Testing connection..." -ForegroundColor Cyan
$testResult = & $cliCommand $connectionArgs "PING" 2>&1
if ($LASTEXITCODE -ne 0 -or $testResult -notmatch "PONG") {
    Write-Host "Connection failed. Please check your credentials." -ForegroundColor Red
    exit 1
}

Write-Host "Connection successful!" -ForegroundColor Green

# Define Clippy indices
$clippyIndices = @(
    @{
        Name = "clippy:docs:prod"
        Description = "Clippy documentation index for PROD environment"
        Type = "HASH"
    },
    @{
        Name = "clippy:docs:test"
        Description = "Clippy documentation index for TEST environment"
        Type = "HASH"
    },
    @{
        Name = "clippy:feedback:prod"
        Description = "Clippy feedback index for PROD environment"
        Type = "HASH"
    },
    @{
        Name = "clippy:feedback:test"
        Description = "Clippy feedback index for TEST environment"
        Type = "HASH"
    }
)

Write-Host "`nCreating Clippy indices..." -ForegroundColor Cyan

foreach ($index in $clippyIndices) {
    Write-Host "Creating index: $($index.Name) ($($index.Type))" -ForegroundColor Yellow
    
    $keyName = $index.Name
    
    # Add to indices registry
    & $cliCommand $connectionArgs "SADD" "vector:indices:registry" $keyName | Out-Null
    
    # Create index metadata
    $metadataKey = "$keyName:meta"
    & $cliCommand $connectionArgs "HSET" $metadataKey "name" $index.Name | Out-Null
    & $cliCommand $connectionArgs "HSET" $metadataKey "type" $index.Type | Out-Null
    & $cliCommand $connectionArgs "HSET" $metadataKey "description" $index.Description | Out-Null
    & $cliCommand $connectionArgs "HSET" $metadataKey "created" (Get-Date -Format "yyyy-MM-dd HH:mm:ss") | Out-Null
    & $cliCommand $connectionArgs "HSET" $metadataKey "ttl" "86400" | Out-Null
    
    # Set expiration (24 hours)
    & $cliCommand $connectionArgs "EXPIRE" $metadataKey 86400 | Out-Null
    
    Write-Host "  [OK] Created $($index.Name)" -ForegroundColor Green
}

# List all Clippy indices
Write-Host "`nListing Clippy indices..." -ForegroundColor Cyan
$allIndices = & $cliCommand $connectionArgs "SMEMBERS" "vector:indices:registry" 2>&1
$clippyIndices = $allIndices | Where-Object { $_ -like "clippy:*" }

Write-Host "`nClippy Indices Summary:" -ForegroundColor Cyan
Write-Host "=" * 60 -ForegroundColor White
foreach ($indexName in $clippyIndices) {
    if ($indexName -and $indexName -ne "") {
        $metaKey = "$indexName:meta"
        $metaInfo = & $cliCommand $connectionArgs "HGETALL" $metaKey 2>&1
        Write-Host "`n$indexName:" -ForegroundColor Yellow
        Write-Host $metaInfo -ForegroundColor White
    }
}

Write-Host "`nIndices creation complete!" -ForegroundColor Green
Write-Host "Created $($clippyIndices.Count) Clippy indices." -ForegroundColor Cyan

