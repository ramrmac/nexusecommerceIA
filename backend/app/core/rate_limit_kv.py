"""Rate limiting basado en Cloudflare KV."""

import time
from typing import Optional, TYPE_CHECKING
from fastapi import Request, HTTPException, status

# Import condicional para cloudflare (solo disponible en Workers)
if TYPE_CHECKING:
    from cloudflare import KVNamespace
else:
    try:
        from cloudflare import KVNamespace
    except ImportError:
        KVNamespace = None  # type: ignore


class KVRateLimiter:
    def __init__(self, kv: "KVNamespace"):
        self.kv = kv
    
    async def check_limit(self, key: str, limit: int, window: int) -> bool:
        """Verificar y consumir rate limit. Retorna True si permitido."""
        now = time.time()
        storage_key = f"ratelimit:{key}"
        
        current = await self.kv.get(storage_key, type="json") or {"count": 0, "reset": now + window}
        
        if now > current["reset"]:
            current = {"count": 0, "reset": now + window}
        
        if current["count"] >= limit:
            return False
        
        current["count"] += 1
        await self.kv.put(storage_key, current, expiration_ttl=window)
        return True
    
    async def get_remaining(self, key: str, limit: int, window: int) -> int:
        current = await self.kv.get(f"ratelimit:{key}", type="json")
        if not current:
            return limit
        if time.time() > current["reset"]:
            return limit
        return max(0, limit - current["count"])


# Dependency para FastAPI
async def rate_limit_dependency(
    request: Request,
    limit: int = 60,
    window: int = 60,
    key_func = None
):
    if key_func is None:
        key_func = lambda r: r.client.host if r.client else "anonymous"
    
    limiter: KVRateLimiter = request.app.state.rate_limiter
    key = key_func(request)
    
    allowed = await limiter.check_limit(key, limit, window)
    if not allowed:
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail=f"Rate limit exceeded. Try again in {window} seconds."
        )
    
    remaining = await limiter.get_remaining(key, limit, window)
    request.headers["X-RateLimit-Remaining"] = str(remaining)