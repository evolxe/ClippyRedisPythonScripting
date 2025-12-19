"""
Redis Manager for Vector Database Indices
This module provides a Python interface for managing Redis indices for vector database operations.
"""

import json
import os
import redis
from typing import List, Dict, Optional
from datetime import datetime


def load_credentials(credentials_file: str = "credentials.json") -> Dict:
    """
    Load Redis credentials from JSON file.
    
    Args:
        credentials_file: Path to credentials JSON file
    
    Returns:
        Dictionary with Redis connection parameters
    """
    if not os.path.exists(credentials_file):
        raise FileNotFoundError(f"Credentials file not found: {credentials_file}")
    
    with open(credentials_file, 'r') as f:
        credentials = json.load(f)
    
    return credentials.get("redis", {})


class RedisVectorIndexManager:
    """Manages Redis indices for vector database operations."""
    
    def __init__(self, credentials_file: str = "credentials.json", 
                 host: Optional[str] = None, port: Optional[int] = None,
                 username: Optional[str] = None, password: Optional[str] = None,
                 db: Optional[int] = None):
        """
        Initialize Redis connection.
        
        Args:
            credentials_file: Path to credentials JSON file (default: credentials.json)
            host: Redis host (overrides credentials file if provided)
            port: Redis port (overrides credentials file if provided)
            username: Redis username (overrides credentials file if provided)
            password: Redis password (overrides credentials file if provided)
            db: Database number (overrides credentials file if provided)
        """
        # Load credentials from file
        try:
            creds = load_credentials(credentials_file)
            self.host = host or creds.get("host")
            self.port = port or creds.get("port", 6379)
            self.username = username if username is not None else creds.get("username")
            self.password = password or creds.get("password")
            self.db = db if db is not None else creds.get("database", 0)
            self.ssl = creds.get("ssl", True)
            self.ssl_cert_reqs = creds.get("ssl_cert_reqs", "none")
        except FileNotFoundError:
            # Fallback to provided parameters or defaults if credentials file not found
            if not all([host, password]):
                raise FileNotFoundError(
                    f"Credentials file not found: {credentials_file}. "
                    "Please provide credentials or create credentials.json"
                )
            self.host = host
            self.port = port or 6379
            self.username = username
            self.password = password
            self.db = db or 0
            self.ssl = True
            self.ssl_cert_reqs = "none"
        
        try:
            # Try connection with SSL (required for this Redis instance)
            self.client = redis.Redis(
                host=self.host,
                port=self.port,
                username=self.username if self.username else None,
                password=self.password,
                db=self.db,
                ssl=self.ssl,
                ssl_cert_reqs=self.ssl_cert_reqs,
                decode_responses=True,
                socket_connect_timeout=10,
                socket_keepalive=True
            )
            # Test connection
            self.client.ping()
            ssl_status = "with SSL" if self.ssl else "without SSL"
            print(f"[OK] Connected to Redis at {self.host}:{self.port} ({ssl_status})")
        except (redis.ConnectionError, redis.AuthenticationError) as e:
            # Try without SSL as fallback if SSL was enabled
            if self.ssl:
                try:
                    print(f"Retrying connection without SSL...")
                    self.client = redis.Redis(
                        host=self.host,
                        port=self.port,
                        username=self.username if self.username else None,
                        password=self.password,
                        db=self.db,
                        decode_responses=True,
                        socket_connect_timeout=10,
                        socket_keepalive=True
                    )
                    self.client.ping()
                    print(f"[OK] Connected to Redis at {self.host}:{self.port} (without SSL)")
                except Exception as e2:
                    raise ConnectionError(f"Failed to connect to Redis: {e}. Also tried without SSL: {e2}")
            else:
                raise ConnectionError(f"Failed to connect to Redis: {e}")
        except Exception as e:
            raise Exception(f"Unexpected error: {e}")
    
    def configure_memory(self, max_memory_mb: int = 30000, policy: str = "volatile-lru") -> bool:
        """
        Configure Redis memory settings.
        
        Args:
            max_memory_mb: Maximum memory in MB
            policy: Eviction policy (default: volatile-lru)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            max_memory_bytes = max_memory_mb * 1024 * 1024
            self.client.config_set("maxmemory", str(max_memory_bytes))
            self.client.config_set("maxmemory-policy", policy)
            print(f"[OK] Configured maxmemory: {max_memory_mb} MB")
            print(f"[OK] Configured eviction policy: {policy}")
            return True
        except Exception as e:
            print(f"[ERROR] Error configuring memory: {e}")
            return False
    
    def create_index(self, index_name: str, index_type: str = "HASH", 
                     description: str = "", ttl: int = 86400) -> bool:
        """
        Create a new index.
        
        Args:
            index_name: Name of the index
            index_type: Type of index (HASH, SET, LIST, etc.)
            description: Description of the index
            ttl: Time to live in seconds (default: 86400 = 24 hours)
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Register index
            self.client.sadd("vector:indices:registry", index_name)
            
            # Create metadata
            metadata_key = f"{index_name}:meta"
            metadata = {
                "name": index_name,
                "type": index_type,
                "description": description,
                "created": datetime.now().isoformat(),
                "ttl": str(ttl)
            }
            
            self.client.hset(metadata_key, mapping=metadata)
            self.client.expire(metadata_key, ttl)
            
            print(f"[OK] Created index: {index_name} ({index_type})")
            return True
        except Exception as e:
            print(f"[ERROR] Error creating index {index_name}: {e}")
            return False
    
    def list_indices(self) -> List[str]:
        """
        List all registered indices.
        
        Returns:
            List of index names
        """
        try:
            indices = self.client.smembers("vector:indices:registry")
            return list(indices)
        except Exception as e:
            print(f"[ERROR] Error listing indices: {e}")
            return []
    
    def get_index_info(self, index_name: str) -> Optional[Dict]:
        """
        Get information about an index.
        
        Args:
            index_name: Name of the index
        
        Returns:
            Dictionary with index information or None
        """
        try:
            metadata_key = f"{index_name}:meta"
            metadata = self.client.hgetall(metadata_key)
            return metadata if metadata else None
        except Exception as e:
            print(f"[ERROR] Error getting index info: {e}")
            return None
    
    def delete_index(self, index_name: str) -> bool:
        """
        Delete an index and its metadata.
        
        Args:
            index_name: Name of the index to delete
        
        Returns:
            True if successful, False otherwise
        """
        try:
            # Remove from registry
            self.client.srem("vector:indices:registry", index_name)
            
            # Delete metadata
            metadata_key = f"{index_name}:meta"
            self.client.delete(metadata_key)
            
            # Delete the index itself if it exists
            self.client.delete(index_name)
            
            print(f"[OK] Deleted index: {index_name}")
            return True
        except Exception as e:
            print(f"[ERROR] Error deleting index {index_name}: {e}")
            return False
    
    def get_memory_info(self) -> Dict:
        """
        Get memory information from Redis.
        
        Returns:
            Dictionary with memory information
        """
        try:
            info = self.client.info("memory")
            return {
                "used_memory": info.get("used_memory_human", "N/A"),
                "used_memory_peak": info.get("used_memory_peak_human", "N/A"),
                "maxmemory": info.get("maxmemory_human", "N/A"),
                "maxmemory_policy": info.get("maxmemory_policy", "N/A")
            }
        except Exception as e:
            print(f"[ERROR] Error getting memory info: {e}")
            return {}
    
    def store_vector(self, index_name: str, vector_id: str, 
                    embedding: List[float], metadata: Optional[Dict] = None,
                    ttl: Optional[int] = None) -> bool:
        """
        Store a vector embedding in an index.
        
        Args:
            index_name: Name of the index
            vector_id: Unique identifier for the vector
            embedding: Vector embedding as a list of floats
            metadata: Optional metadata dictionary
            ttl: Optional time to live in seconds
        
        Returns:
            True if successful, False otherwise
        """
        try:
            key = f"{index_name}:{vector_id}"
            
            # Store embedding as JSON
            data = {
                "id": vector_id,
                "embedding": json.dumps(embedding),
                "dimension": len(embedding)
            }
            
            if metadata:
                data.update(metadata)
            
            self.client.hset(key, mapping=data)
            
            if ttl:
                self.client.expire(key, ttl)
            
            print(f"[OK] Stored vector {vector_id} in {index_name}")
            return True
        except Exception as e:
            print(f"[ERROR] Error storing vector: {e}")
            return False
    
    def get_vector(self, index_name: str, vector_id: str) -> Optional[Dict]:
        """
        Retrieve a vector from an index.
        
        Args:
            index_name: Name of the index
            vector_id: Unique identifier for the vector
        
        Returns:
            Dictionary with vector data or None
        """
        try:
            key = f"{index_name}:{vector_id}"
            data = self.client.hgetall(key)
            
            if data and "embedding" in data:
                data["embedding"] = json.loads(data["embedding"])
            
            return data if data else None
        except Exception as e:
            print(f"[ERROR] Error getting vector: {e}")
            return None
    
    def close(self):
        """Close the Redis connection."""
        if self.client:
            self.client.close()
            print("[OK] Connection closed")


def main():
    """Example usage of RedisVectorIndexManager."""
    # Initialize manager
    manager = RedisVectorIndexManager()
    
    try:
        # Configure memory
        manager.configure_memory(max_memory_mb=30000, policy="volatile-lru")
        
        # Create default indices
        indices = [
            ("vector:embeddings", "HASH", "Main index for vector embeddings"),
            ("vector:metadata", "HASH", "Metadata index for vector documents"),
            ("vector:documents", "HASH", "Document index for vector storage"),
            ("vector:search:index", "SET", "Search index for vector queries"),
        ]
        
        for name, index_type, description in indices:
            manager.create_index(name, index_type, description)
        
        # List all indices
        print("\nRegistered indices:")
        for index in manager.list_indices():
            info = manager.get_index_info(index)
            print(f"  - {index}: {info}")
        
        # Display memory info
        print("\nMemory Information:")
        memory_info = manager.get_memory_info()
        for key, value in memory_info.items():
            print(f"  {key}: {value}")
    
    finally:
        manager.close()


if __name__ == "__main__":
    main()

