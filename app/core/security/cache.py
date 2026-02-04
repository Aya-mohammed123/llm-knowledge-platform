# app/core/security/cache.py
from __future__ import annotations
import time
import hashlib
import json
from dataclasses import dataclass
from typing import Any, Dict, Optional, Tuple

@dataclass
class CacheConfig:
    ttl_seconds: int = 60
    max_items: int = 500


class TTLCache:
    def __init__(self, cfg: CacheConfig) -> None:
        self.cfg = cfg
        # key -> (expires_at, value)
        self._store: Dict[str, Tuple[float, Any]] = {}

    def get(self, key: str) -> Optional[Any]:
        item = self._store.get(key)
        if not item:
            return None
        expires_at, value = item
        if time.time() >= expires_at:
            self._store.pop(key, None)
            return None
        return value

    def set(self, key: str, value: Any) -> None:
        # basic eviction
        if len(self._store) >= self.cfg.max_items:
            # remove oldest-expiring item (simple)
            oldest_key = min(self._store, key=lambda k: self._store[k][0])
            self._store.pop(oldest_key, None)

        expires_at = time.time() + self.cfg.ttl_seconds
        self._store[key] = (expires_at, value)


def make_cache_key(prefix: str, payload: dict) -> str:
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, default=str).encode("utf-8")
    h = hashlib.sha256(raw).hexdigest()
    return f"{prefix}:{h}"
# Example usage:
# cache_cfg = CacheConfig(ttl_seconds=120, max_items=1000)
# cache = TTLCache(cache_cfg)
# key = make_cache_key("my_prefix", {"param1": "value1", "param2": 42})
# cache.set(key, "cached_value")
# value = cache.get(key)
# print(value)  # should print "cached_value" if within TTL
