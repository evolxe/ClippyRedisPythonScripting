# Quick Start Guide

## Step 1: Install Memurai Developer

1. Visit: https://www.memurai.com/getting-started
2. Download Memurai Developer for Windows
3. Run the installer
4. Follow the installation wizard
5. Verify installation by opening a new PowerShell window and running:
   ```powershell
   memurai-cli --version
   ```

## Step 2: Create Credentials File

Create a `credentials.json` file with your Redis connection details:

```json
{
  "redis": {
    "host": "your-redis-host",
    "port": 6379,
    "username": "your-username",
    "password": "your-password",
    "database": 0,
    "ssl": true,
    "ssl_cert_reqs": "none"
  }
}
```

**Important**: The `credentials.json` file is in `.gitignore` and will not be tracked by git.

## Step 3: Configure Redis Connection

Run the setup script to configure your Redis connection:

```powershell
.\setup-redis.ps1
```

This will:
- Load credentials from `credentials.json`
- Test connection to your Redis server
- Set maxmemory to 30,000 MB
- Configure eviction policy to `volatile-lru`
- Verify the configuration

## Step 4: Create Indices

Create the vector database indices:

```powershell
.\create-indices.ps1
```

This creates the following indices:
- `vector:embeddings` - Main index for vector embeddings
- `vector:metadata` - Metadata index for vector documents
- `vector:documents` - Document index for vector storage
- `vector:search:index` - Search index for vector queries
- `vector:indices:list` - Registry of all indices

## Step 5: (Optional) Use Python Manager

If you prefer Python for managing indices:

1. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   ```

2. Run the Python manager:
   ```powershell
   python redis_manager.py
   ```

## Manual Connection Test

Test your connection manually (load credentials first):

```powershell
$creds = Get-Content credentials.json | ConvertFrom-Json
memurai-cli -h $creds.redis.host -p $creds.redis.port -a $creds.redis.password
```

Once connected, test with:
```redis
PING
```

Should return: `PONG`

## Verify Configuration

Check your configuration:

```redis
CONFIG GET maxmemory
CONFIG GET maxmemory-policy
```

Expected output:
- maxmemory: `31457280000` (30,000 MB in bytes)
- maxmemory-policy: `volatile-lru`

## Check Memory Usage

```redis
INFO memory
```

## List Created Indices

```redis
SMEMBERS vector:indices:registry
```

## Next Steps

After completing these steps, your Redis instance is ready to be used as a source for your vector database. You can now:

1. Integrate with your vector database application
2. Start storing vector embeddings
3. Implement vector search functionality
4. Monitor performance and memory usage

## Troubleshooting

### Connection Failed
- Verify host and port are correct
- Check network connectivity
- Ensure credentials are correct
- Check if Redis server is running

### CLI Not Found
- Restart PowerShell after installation
- Add Memurai installation directory to PATH
- Verify installation completed successfully

### Permission Errors
- Run PowerShell as Administrator
- Check file permissions
- Verify Redis server permissions

