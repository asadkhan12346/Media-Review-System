import redis

try:
    redis_client = redis.Redis(
        host="localhost",
        port=6379,
        decode_responses=True
    )
    redis_client.ping()
except Exception:
    redis_client = None


def get_cache(key):
    """
    Get value from Redis cache.
    Returns None if Redis is not available or key not found.
    """
    if redis_client:
        return redis_client.get(key)
    return None


def set_cache(key, value, ttl=60):
    """
    Set value in Redis cache with TTL (default 60 seconds).
    """
    if redis_client:
        redis_client.setex(key, ttl, value)


def delete_cache(key):
    """
    Delete a key from Redis cache (used for cache invalidation).
    """
    if redis_client:
        redis_client.delete(key)
