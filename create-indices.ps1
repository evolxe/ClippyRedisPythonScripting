# PowerShell script to create Redis indices for vector database
# This script creates various index structures that can be used for vector search

param(
    [string]$CredentialsFile = "credentials.json"
)

Write-Host "Creating Redis indices for vector database..." -ForegroundColor Green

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
} elseif (Get-Command $redisCli -ErrorAction SilentlyContinue) {
    $cliCommand = $redisCli
} else {
    Write-Host "Error: Neither memurai-cli nor redis-cli found in PATH" -ForegroundColor Red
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

# Define index structures for vector database
# These are example indices - adjust based on your vector database requirements

$indices = @(
    @{
        Name = "vector:embeddings"
        Description = "Main index for vector embeddings"
        Type = "HASH"
    },
    @{
        Name = "vector:metadata"
        Description = "Metadata index for vector documents"
        Type = "HASH"
    },
    @{
        Name = "vector:indices:list"
        Description = "List of all vector indices"
        Type = "LIST"
    },
    @{
        Name = "vector:search:index"
        Description = "Search index for vector queries"
        Type = "SET"
    },
    @{
        Name = "vector:documents"
        Description = "Document index for vector storage"
        Type = "HASH"
    }
)

Write-Host "`nCreating indices..." -ForegroundColor Cyan

foreach ($index in $indices) {
    Write-Host "Creating index: $($index.Name) ($($index.Type))" -ForegroundColor Yellow
    
    # Create a placeholder key to establish the index structure
    # The actual structure will depend on your vector database implementation
    $keyName = $index.Name
    
    # Add to indices list
    & $cliCommand $connectionArgs "SADD" "vector:indices:registry" $keyName | Out-Null
    
    # Create index metadata
    $metadataKey = "$keyName:meta"
    & $cliCommand $connectionArgs "HSET" $metadataKey "name" $index.Name | Out-Null
    & $cliCommand $connectionArgs "HSET" $metadataKey "type" $index.Type | Out-Null
    & $cliCommand $connectionArgs "HSET" $metadataKey "description" $index.Description | Out-Null
    & $cliCommand $connectionArgs "HSET" $metadataKey "created" (Get-Date -Format "yyyy-MM-dd HH:mm:ss") | Out-Null
    
    # Set expiration for keys (important for volatile-lru eviction policy)
    # Adjust TTL based on your requirements (86400 = 24 hours)
    & $cliCommand $connectionArgs "EXPIRE" $metadataKey 86400 | Out-Null
    
    Write-Host "  ✓ Created $($index.Name)" -ForegroundColor Green
}

# List all created indices
Write-Host "`nListing all indices..." -ForegroundColor Cyan
$allIndices = & $cliCommand $connectionArgs "SMEMBERS" "vector:indices:registry" 2>&1
Write-Host $allIndices -ForegroundColor White

# Display index information
Write-Host "`nIndex Information:" -ForegroundColor Cyan
foreach ($indexName in $allIndices) {
    if ($indexName -and $indexName -ne "") {
        $metaKey = "$indexName:meta"
        $metaInfo = & $cliCommand $connectionArgs "HGETALL" $metaKey 2>&1
        Write-Host "`n$indexName:" -ForegroundColor Yellow
        Write-Host $metaInfo -ForegroundColor White
    }
}

Write-Host "`nIndices creation complete!" -ForegroundColor Green
Write-Host "You can now use these indices for your vector database." -ForegroundColor Cyan

