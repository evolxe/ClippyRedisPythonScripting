# Redis Indices Documentation

This document describes all the indices created in Redis for the vector database.

## Clippy Indices

The following indices are available for Clippy vector database operations:

### Production Indices

1. **clippy:docs:prod**
   - Type: HASH
   - Description: Clippy documentation index for PROD environment
   - Use case: Store production documentation embeddings

2. **clippy:feedback:prod**
   - Type: HASH
   - Description: Clippy feedback index for PROD environment
   - Use case: Store production feedback embeddings

### Test Indices

3. **clippy:docs:test**
   - Type: HASH
   - Description: Clippy documentation index for TEST environment
   - Use case: Store test documentation embeddings

4. **clippy:feedback:test**
   - Type: HASH
   - Description: Clippy feedback index for TEST environment
   - Use case: Store test feedback embeddings

## General Vector Indices

The following general-purpose indices are also available:

- `vector:embeddings` - Main index for vector embeddings
- `vector:metadata` - Metadata index for vector documents
- `vector:documents` - Document index for vector storage
- `vector:search:index` - Search index for vector queries

## Index Management

### List All Indices

Using Python:
```python
from redis_manager import RedisVectorIndexManager

manager = RedisVectorIndexManager()
indices = manager.list_indices()
print(indices)
manager.close()
```

### Get Index Information

```python
from redis_manager import RedisVectorIndexManager

manager = RedisVectorIndexManager()
info = manager.get_index_info("clippy:docs:prod")
print(info)
manager.close()
```

### Create New Indices

```python
from redis_manager import RedisVectorIndexManager

manager = RedisVectorIndexManager()
manager.create_index(
    index_name="my:new:index",
    index_type="HASH",
    description="My new index",
    ttl=86400  # 24 hours
)
manager.close()
```

## Index Naming Convention

Indices follow this naming pattern:
- `clippy:{category}:{environment}`

Where:
- `category`: `docs` or `feedback`
- `environment`: `prod` or `test`

## TTL (Time To Live)

All indices have a TTL of 86400 seconds (24 hours) to work with the `volatile-lru` eviction policy. Keys must have an expiration set to be eligible for eviction.

## Storage Structure

Each index uses Redis HASH structure:
- Key format: `{index_name}:{vector_id}`
- Fields: `id`, `embedding`, `dimension`, and any additional metadata

Example:
```
Key: clippy:docs:prod:doc123
Fields:
  - id: doc123
  - embedding: [JSON array of floats]
  - dimension: 1536
  - title: "Document Title"
  - content: "Document content..."
```

