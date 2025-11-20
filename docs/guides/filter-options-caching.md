# Filter Options Caching Strategy

## Overview

Filter options (years, brands, products, sets, checklist IDs, players) don't change frequently, making them ideal candidates for caching. This document outlines both client-side and server-side caching strategies.

## Client-Side Caching (Implemented)

### Implementation

Client-side caching is implemented using `localStorage` with expiration times:

- **Location**: `frontend/lib/filterOptionsCache.ts`
- **Cache Duration**:
  - Years: 24 hours
  - Brands: 24 hours (per year)
  - Products: 24 hours (per year/brand)
  - Sets: 24 hours (per product)
  - Checklist IDs: 12 hours (per set)
  - Players: 7 days

### Benefits

- **Reduced API calls**: Filter options are cached locally, reducing server load
- **Faster response times**: No network latency for cached data
- **Offline capability**: Works even when API is temporarily unavailable
- **No infrastructure changes**: Works immediately without backend changes

### Cache Invalidation

- Automatic expiration based on timestamps
- Version-based invalidation (cache version can be bumped to clear all caches)
- Manual clearing via `clearFilterOptionsCache()` function

### Usage

The cache wrapper is automatically used by all `fetchAvailable*` functions in `cardsApi.ts`. No changes needed in components - caching is transparent.

## Server-Side Caching Options

### Option 1: API Gateway Caching (Recommended)

API Gateway provides built-in caching that can cache responses for filter options endpoints.

#### Implementation

1. Enable caching in `template.yaml`:

```yaml
Resources:
  PublicApi:
    Type: AWS::Serverless::HttpApi
    Properties:
      # ... existing config ...
      CacheConfiguration:
        Ttl: 86400  # 24 hours in seconds
        CacheKeyParameters:
          - Method.request.querystring.year
          - Method.request.querystring.brand
          - Method.request.querystring.product
          - Method.request.querystring.set
```

2. Create a separate cache stage for filter-options endpoints:

```yaml
FilterOptionsCacheStage:
  Type: AWS::Serverless::HttpApi
  Properties:
    StageName: cache
    CacheConfiguration:
      Ttl: 86400
      CacheKeyParameters:
        - Method.request.querystring.year
        - Method.request.querystring.brand
        - Method.request.querystring.product
        - Method.request.querystring.set
```

#### Benefits

- Reduces Lambda invocations and DynamoDB queries
- Lower costs (fewer Lambda executions)
- Faster response times (cached responses)
- Automatic cache invalidation via TTL

#### Considerations

- Cache size limits (depends on API Gateway plan)
- Cache invalidation requires manual clearing or waiting for TTL
- Additional configuration needed

### Option 2: Lambda Layer with In-Memory Cache

Use a Lambda layer with a simple in-memory cache (e.g., Python's `functools.lru_cache` or a custom cache).

#### Implementation

```python
from functools import lru_cache
from datetime import datetime, timedelta

_cache = {}
_cache_timestamps = {}

def get_cached_or_fetch(cache_key: str, fetch_fn, ttl_seconds: int = 86400):
    now = datetime.now()
    
    # Check cache
    if cache_key in _cache:
        timestamp = _cache_timestamps.get(cache_key)
        if timestamp and (now - timestamp).total_seconds() < ttl_seconds:
            return _cache[cache_key]
    
    # Cache miss or expired, fetch and cache
    result = fetch_fn()
    _cache[cache_key] = result
    _cache_timestamps[cache_key] = now
    return result
```

#### Benefits

- Simple implementation
- No external dependencies
- Works across Lambda invocations (within same instance)

#### Considerations

- Cache is lost on Lambda cold starts
- Cache is per-instance (not shared across Lambda instances)
- Memory usage grows with cache size

### Option 3: DynamoDB Cache Table

Store cached filter options in a separate DynamoDB table with TTL attributes.

#### Implementation

1. Create a cache table:

```yaml
FilterOptionsCacheTable:
  Type: AWS::DynamoDB::Table
  Properties:
    TableName: filter-options-cache
    BillingMode: PAY_PER_REQUEST
    TimeToLiveSpecification:
      Enabled: true
      AttributeName: ttl
    AttributeDefinitions:
      - AttributeName: cacheKey
        AttributeType: S
    KeySchema:
      - AttributeName: cacheKey
        KeyType: HASH
```

2. Update handlers to check cache table first:

```python
def get_cached_filter_options(cache_key: str):
    try:
        response = cache_table.get_item(Key={'cacheKey': cache_key})
        if 'Item' in response:
            return response['Item']['data']
    except Exception:
        pass
    return None

def set_cached_filter_options(cache_key: str, data: list, ttl_seconds: int = 86400):
    ttl = int(time.time()) + ttl_seconds
    cache_table.put_item(
        Item={
            'cacheKey': cache_key,
            'data': data,
            'ttl': ttl
        }
    )
```

#### Benefits

- Persistent cache across Lambda invocations
- Automatic expiration via TTL
- Shared across all Lambda instances
- Can handle large cache sizes

#### Considerations

- Additional DynamoDB costs (minimal with PAY_PER_REQUEST)
- Additional latency for cache reads
- More complex implementation

### Option 4: AWS ElastiCache (Redis)

Use Redis for distributed caching across all Lambda instances.

#### Benefits

- Very fast (in-memory)
- Distributed (shared across all instances)
- Advanced features (pub/sub, complex queries)

#### Considerations

- Higher cost (ElastiCache instance)
- More complex setup
- Overkill for this use case (filter options don't need Redis complexity)

## Recommendation

**For this use case, client-side caching (already implemented) is sufficient:**

1. Filter options are relatively small (few KB each)
2. They don't change frequently
3. Client-side caching reduces both API calls and server load
4. No infrastructure changes needed
5. Works immediately

**If you need server-side caching later:**

1. **Start with API Gateway caching** (Option 1) - simplest, most cost-effective
2. **Consider DynamoDB cache table** (Option 3) if you need more control or larger cache sizes
3. **Avoid Lambda in-memory cache** (Option 2) - too limited for production
4. **Avoid ElastiCache** (Option 4) - overkill for this use case

## Cache Invalidation Strategy

### Client-Side

- Automatic: Based on TTL expiration
- Manual: Call `clearFilterOptionsCache()` when needed
- Version-based: Bump cache version to clear all caches

### Server-Side (if implemented)

- **API Gateway**: Automatic TTL expiration
- **DynamoDB**: Automatic TTL expiration
- **Manual**: Clear cache table or invalidate API Gateway cache

## Monitoring

Monitor cache hit rates:

- **Client-side**: Check browser dev tools -> Application -> Local Storage
- **Server-side**: Use CloudWatch metrics for API Gateway cache hits/misses

## Future Enhancements

1. **Cache warming**: Preload common filter options on app startup
2. **Background refresh**: Refresh cache before expiration
3. **Cache compression**: Compress large cache entries (e.g., players list)
4. **Cache analytics**: Track cache hit rates and optimize expiration times











