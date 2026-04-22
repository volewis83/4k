"""Simple in-memory cache for reducing duplicate provider lookups."""
import time
from typing import Any, Optional
import logging

logger = logging.getLogger(__name__)


class MemoryCache:
    """Basic TTL-based in-memory cache."""
    
    def __init__(self, default_ttl: int = 300):
        """Initialize cache.
        
        Args:
            default_ttl: Default time-to-live in seconds (5 minutes)
        """
        self._store = {}
        self._default_ttl = default_ttl
    
    def get(self, key: str) -> Optional[Any]:
        """Get a value from cache if it exists and hasn't expired."""
        if key in self._store:
            entry = self._store[key]
            if time.time() < entry['expires']:
                logger.debug(f'Cache hit: {key}')
                return entry['value']
            else:
                # Expired, remove it
                del self._store[key]
                logger.debug(f'Cache expired: {key}')
        return None
    
    def set(self, key: str, value: Any, ttl: int = None) -> None:
        """Store a value in cache with TTL."""
        ttl = ttl or self._default_ttl
        self._store[key] = {
            'value': value,
            'expires': time.time() + ttl,
        }
        logger.debug(f'Cache set: {key} (TTL: {ttl}s)')
    
    def delete(self, key: str) -> None:
        """Remove a key from cache."""
        self._store.pop(key, None)
    
    def clear(self) -> None:
        """Clear all cached entries."""
        self._store.clear()
    
    def cleanup(self) -> int:
        """Remove expired entries. Returns number of entries removed."""
        now = time.time()
        expired = [k for k, v in self._store.items() if now >= v['expires']]
        for k in expired:
            del self._store[k]
        return len(expired)
    
    @property
    def size(self) -> int:
        """Return number of entries in cache."""
        return len(self._store)


# Global cache instance
stream_cache = MemoryCache(default_ttl=300)  # 5 minute TTL
