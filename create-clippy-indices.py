"""
Create Clippy-specific indices for vector database
Creates indices for Clippy docs and feedback in both PROD and TEST environments
"""

from redis_manager import RedisVectorIndexManager

def main():
    """Create Clippy indices."""
    print("Creating Clippy indices for vector database...\n")
    
    # Initialize manager
    manager = RedisVectorIndexManager()
    
    try:
        # Define Clippy indices
        clippy_indices = [
            {
                "name": "clippy:docs:prod",
                "type": "HASH",
                "description": "Clippy documentation index for PROD environment"
            },
            {
                "name": "clippy:docs:test",
                "type": "HASH",
                "description": "Clippy documentation index for TEST environment"
            },
            {
                "name": "clippy:feedback:prod",
                "type": "HASH",
                "description": "Clippy feedback index for PROD environment"
            },
            {
                "name": "clippy:feedback:test",
                "type": "HASH",
                "description": "Clippy feedback index for TEST environment"
            }
        ]
        
        # Create each index
        created_indices = []
        for index in clippy_indices:
            print(f"Creating index: {index['name']}...")
            success = manager.create_index(
                index_name=index["name"],
                index_type=index["type"],
                description=index["description"],
                ttl=86400  # 24 hours
            )
            if success:
                created_indices.append(index["name"])
        
        # List all Clippy indices
        print("\n" + "="*60)
        print("Clippy Indices Summary:")
        print("="*60)
        
        all_indices = manager.list_indices()
        clippy_indices_found = [idx for idx in all_indices if idx.startswith("clippy:")]
        
        if clippy_indices_found:
            print(f"\nFound {len(clippy_indices_found)} Clippy indices:")
            for idx_name in sorted(clippy_indices_found):
                info = manager.get_index_info(idx_name)
                if info:
                    print(f"\n  {idx_name}:")
                    print(f"    Type: {info.get('type', 'N/A')}")
                    print(f"    Description: {info.get('description', 'N/A')}")
                    print(f"    Created: {info.get('created', 'N/A')}")
                    print(f"    TTL: {info.get('ttl', 'N/A')} seconds")
        else:
            print("\nNo Clippy indices found.")
        
        # Display memory info
        print("\n" + "="*60)
        print("Memory Information:")
        print("="*60)
        memory_info = manager.get_memory_info()
        for key, value in memory_info.items():
            print(f"  {key}: {value}")
        
        print("\n" + "="*60)
        print(f"[OK] Successfully created {len(created_indices)} Clippy indices!")
        print("="*60)
        
    except Exception as e:
        print(f"\n[ERROR] Failed to create indices: {e}")
        raise
    finally:
        manager.close()


if __name__ == "__main__":
    main()

