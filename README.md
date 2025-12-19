# Redis CLI Setup for Vector Database

This project sets up Redis (via Memurai Developer) as a source for your vector database with proper indices and configuration.

## Prerequisites

- Windows 10/11
- PowerShell 5.1 or later
- Administrator privileges (for installation)

## Installation Steps

### 1. Install Memurai Developer

Memurai Developer is a Redis-compatible server for Windows that includes CLI tools.

**Option A: Automated Installation**
```powershell
.\install-memurai.ps1
```

**Option B: Manual Installation**
1. Visit [Memurai Getting Started](https://www.memurai.com/getting-started)
2. Download Memurai Developer
3. Run the installer and follow the on-screen instructions
4. The installation will add `memurai-cli` to your PATH

### 2. Configure Redis Connection

After installing Memurai, configure the connection to your Redis server:

```powershell
.\setup-redis.ps1
```

This script will:
- Test the connection to `redis.msfleetlink.de:6379`
- Configure maxmemory to 30,000 MB
- Set eviction policy to `volatile-lru`
- Verify the configuration

### 3. Create Indices

Create the necessary indices for your vector database:

```powershell
.\create-indices.ps1
```

This script creates:
- `vector:embeddings` - Main index for vector embeddings
- `vector:metadata` - Metadata index for vector documents
- `vector:indices:list` - List of all vector indices
- `vector:search:index` - Search index for vector queries
- `vector:documents` - Document index for vector storage

## Configuration

### Connection Details

Credentials are stored in `credentials.json` (not tracked in git). The file should contain:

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

**Note**: SSL/TLS is required for the connection.

### Memory Settings

- **Max Memory**: 30,000 MB
- **Eviction Policy**: volatile-lru

The `volatile-lru` policy evicts the least recently used keys that have an expiration (TTL) set. Ensure that keys you want to be eligible for eviction have a TTL configured.

## Manual Redis Commands

### Connect to Redis

Load credentials from `credentials.json` first, then connect:

```powershell
$creds = Get-Content credentials.json | ConvertFrom-Json
memurai-cli -h $creds.redis.host -p $creds.redis.port -a $creds.redis.password
```

Or using redis-cli:
```powershell
$creds = Get-Content credentials.json | ConvertFrom-Json
redis-cli -h $creds.redis.host -p $creds.redis.port -a $creds.redis.password
```

### Verify Configuration

```redis
CONFIG GET maxmemory
CONFIG GET maxmemory-policy
```

### Check Memory Usage

```redis
INFO memory
```

### List All Indices

```redis
SMEMBERS vector:indices:registry
```

### Get Index Metadata

```redis
HGETALL vector:embeddings:meta
```

## Important Notes

1. **TTL (Time To Live)**: Since we're using `volatile-lru` eviction policy, keys must have an expiration set to be eligible for eviction. Use `EXPIRE key_name seconds` to set TTL.

2. **Memory Management**: Monitor memory usage regularly using `INFO memory` to ensure it stays within the 30,000 MB limit.

3. **Security**: The password is stored in plain text in the scripts. For production use, consider using environment variables or secure credential storage.

## Troubleshooting

### Connection Issues

If you encounter connection issues:
1. Verify the host and port are correct
2. Check your network connection
3. Ensure the Redis server is accessible
4. Verify credentials are correct

### CLI Not Found

If `memurai-cli` or `redis-cli` is not found:
1. Ensure Memurai Developer is installed
2. Add the installation directory to your PATH
3. Restart your PowerShell session

### Permission Errors

If you get permission errors:
1. Run PowerShell as Administrator
2. Check file permissions
3. Verify Redis server permissions

## Next Steps

After setting up the indices, you can:
1. Integrate with your vector database application
2. Start storing vector embeddings
3. Implement vector search functionality
4. Monitor performance and memory usage

## Files

- `install-memurai.ps1` - Installation script for Memurai Developer
- `setup-redis.ps1` - Redis configuration script
- `create-indices.ps1` - Script to create vector database indices
- `redis-config.json` - Configuration file with connection details
- `README.md` - This file

