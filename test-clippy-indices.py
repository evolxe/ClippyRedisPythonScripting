"""
Test script for Clippy indices
Verifies that all Clippy indices exist and can store/retrieve data
"""

import json
from redis_manager import RedisVectorIndexManager

def test_indices():
    """Test all Clippy indices."""
    print("="*70)
    print("Testing Clippy Indices")
    print("="*70)
    
    # Expected indices
    expected_indices = [
        "clippy:docs:prod",
        "clippy:docs:test",
        "clippy:feedback:prod",
        "clippy:feedback:test"
    ]
    
    # Initialize manager
    print("\n[1] Connecting to Redis...")
    try:
        manager = RedisVectorIndexManager()
        print("[OK] Connected successfully")
    except Exception as e:
        print(f"[ERROR] Failed to connect: {e}")
        return False
    
    try:
        # Test 1: Verify all indices exist
        print("\n[2] Verifying indices exist...")
        all_indices = manager.list_indices()
        clippy_indices = [idx for idx in all_indices if idx.startswith("clippy:")]
        
        print(f"Found {len(clippy_indices)} Clippy indices:")
        for idx in sorted(clippy_indices):
            print(f"  - {idx}")
        
        # Check if all expected indices exist
        missing_indices = [idx for idx in expected_indices if idx not in clippy_indices]
        if missing_indices:
            print(f"\n[ERROR] Missing indices: {missing_indices}")
            return False
        else:
            print("[OK] All expected indices found")
        
        # Test 2: Get metadata for each index
        print("\n[3] Retrieving index metadata...")
        index_metadata = {}
        for idx_name in expected_indices:
            info = manager.get_index_info(idx_name)
            if info:
                index_metadata[idx_name] = info
                print(f"  {idx_name}:")
                print(f"    Type: {info.get('type', 'N/A')}")
                print(f"    Description: {info.get('description', 'N/A')}")
                print(f"    Created: {info.get('created', 'N/A')}")
            else:
                print(f"  [ERROR] No metadata found for {idx_name}")
                return False
        
        print("[OK] All indices have metadata")
        
        # Test 3: Store test vectors in each index
        print("\n[4] Testing vector storage...")
        test_vectors = {
            "clippy:docs:prod": {
                "vector_id": "test_doc_prod_001",
                "embedding": [0.1] * 1536,  # Sample 1536-dim vector
                "metadata": {
                    "title": "Test Production Doc",
                    "content": "This is a test document for PROD",
                    "environment": "prod"
                }
            },
            "clippy:docs:test": {
                "vector_id": "test_doc_test_001",
                "embedding": [0.2] * 1536,
                "metadata": {
                    "title": "Test Test Doc",
                    "content": "This is a test document for TEST",
                    "environment": "test"
                }
            },
            "clippy:feedback:prod": {
                "vector_id": "test_feedback_prod_001",
                "embedding": [0.3] * 1536,
                "metadata": {
                    "title": "Test Production Feedback",
                    "content": "This is test feedback for PROD",
                    "environment": "prod"
                }
            },
            "clippy:feedback:test": {
                "vector_id": "test_feedback_test_001",
                "embedding": [0.4] * 1536,
                "metadata": {
                    "title": "Test Test Feedback",
                    "content": "This is test feedback for TEST",
                    "environment": "test"
                }
            }
        }
        
        stored_count = 0
        for index_name, test_data in test_vectors.items():
            try:
                success = manager.store_vector(
                    index_name=index_name,
                    vector_id=test_data["vector_id"],
                    embedding=test_data["embedding"],
                    metadata=test_data["metadata"],
                    ttl=3600  # 1 hour TTL for test data
                )
                if success:
                    stored_count += 1
                    print(f"  [OK] Stored test vector in {index_name}")
                else:
                    print(f"  [ERROR] Failed to store in {index_name}")
            except Exception as e:
                print(f"  [ERROR] Exception storing in {index_name}: {e}")
        
        if stored_count == len(expected_indices):
            print(f"[OK] Successfully stored test vectors in all {stored_count} indices")
        else:
            print(f"[WARNING] Only stored in {stored_count}/{len(expected_indices)} indices")
        
        # Test 4: Retrieve test vectors
        print("\n[5] Testing vector retrieval...")
        retrieved_count = 0
        for index_name, test_data in test_vectors.items():
            try:
                retrieved = manager.get_vector(
                    index_name=index_name,
                    vector_id=test_data["vector_id"]
                )
                if retrieved:
                    retrieved_count += 1
                    print(f"  [OK] Retrieved from {index_name}")
                    print(f"    ID: {retrieved.get('id', 'N/A')}")
                    print(f"    Dimension: {retrieved.get('dimension', 'N/A')}")
                    print(f"    Title: {retrieved.get('title', 'N/A')}")
                else:
                    print(f"  [ERROR] Failed to retrieve from {index_name}")
            except Exception as e:
                print(f"  [ERROR] Exception retrieving from {index_name}: {e}")
        
        if retrieved_count == len(expected_indices):
            print(f"[OK] Successfully retrieved test vectors from all {retrieved_count} indices")
        else:
            print(f"[WARNING] Only retrieved from {retrieved_count}/{len(expected_indices)} indices")
        
        # Test 5: Verify memory usage
        print("\n[6] Checking memory usage...")
        memory_info = manager.get_memory_info()
        print(f"  Used memory: {memory_info.get('used_memory', 'N/A')}")
        print(f"  Max memory: {memory_info.get('maxmemory', 'N/A')}")
        print(f"  Eviction policy: {memory_info.get('maxmemory_policy', 'N/A')}")
        
        # Test 6: List all Clippy indices with counts (if possible)
        print("\n[7] Final verification...")
        final_indices = manager.list_indices()
        final_clippy = [idx for idx in final_indices if idx.startswith("clippy:")]
        
        print(f"Total Clippy indices: {len(final_clippy)}")
        for idx in sorted(final_clippy):
            print(f"  [OK] {idx}")
        
        # Summary
        print("\n" + "="*70)
        print("TEST SUMMARY")
        print("="*70)
        print(f"[OK] Indices verified: {len(final_clippy)}/{len(expected_indices)}")
        print(f"[OK] Test vectors stored: {stored_count}/{len(expected_indices)}")
        print(f"[OK] Test vectors retrieved: {retrieved_count}/{len(expected_indices)}")
        
        if (len(final_clippy) == len(expected_indices) and 
            stored_count == len(expected_indices) and 
            retrieved_count == len(expected_indices)):
            print("\n[OK] All tests passed! Clippy indices are working correctly.")
            return True
        else:
            print("\n[WARNING] Some tests had issues. Check the output above.")
            return False
        
    except Exception as e:
        print(f"\n[ERROR] Test failed with exception: {e}")
        import traceback
        traceback.print_exc()
        return False
    finally:
        manager.close()
        print("\n[OK] Connection closed")


if __name__ == "__main__":
    success = test_indices()
    exit(0 if success else 1)

