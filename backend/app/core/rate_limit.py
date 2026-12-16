"""Rate limiting configuration - Compatible with Cloudflare Workers (KV-based)."""

from functools import wraps
from typing import Callable, Optional
from fastapi import Request, HTTPException, status

# Import the KV-based rate limiter
from app.core.rate_limit_kv import KVRateLimiter, rate_limit_dependency


def get_limiter(request: Request) -> KVRateLimiter:
    """Get rate limiter from app state."""
    return request.app.state.rate_limiter


async def rate_limit(
    limit: int = 60,
    window: int = 60,
    key_func: Optional[Callable[[Request], str]] = None
):
    """Dependency for rate limiting endpoints.
    
    Usage:
        @router.get("/endpoint")
        @rate_limit(limit=10, window=60)
        async def endpoint(request: Request):
            ...
    """
    if key_func is None:
        key_func = lambda r: r.client.host if r.client else "anonymous"
    
    async def limiter_dependency(request: Request):
        limiter = get_limiter(request)
        key = key_func(request)
        
        allowed = await limiter.check_limit(key, limit, window)
        if not allowed:
            raise HTTPException(
                status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                detail=f"Rate limit exceeded. Try again in {window} seconds."
            )
        
        remaining = await limiter.get_remaining(key, limit, window)
        request.headers.__dict__["_list"].append(
            ("x-ratelimit-remaining", str(remaining))
        )
    
    return limiter_dependency


# Backward compatibility: limiter instance (for code that uses limiter.limit())
class CompatLimiter:
    """Compatibility wrapper for slowapi-style limiter."""
    
    def __init__(self):
        self._limiter = None
    
    def _get_limiter(self, request: Request) -> KVRateLimiter:
        if self._limiter is None:
            self._limiter = request.app.state.rate_limiter
        return self._limiter
    
    def limit(self, limit: str):
        """Decorator compatible with @limiter.limit('5/minute')."""
        # Parse limit string like "5/minute"
        parts = limit.split("/")
        if len(parts) == 2:
            count = int(parts[0])
            window_str = parts[1]
            if window_str.startswith("minute"):
                window = 60
            elif window_str.startswith("second"):
                window = 1
            elif window_str.startswith("hour"):
                window = 3600
            elif window_str.startswith("day"):
                window = 86400
            else:
                window = 60
        else:
            count = 60
            window = 60
        
        def decorator(func):
            @wraps(func)
            async def wrapper(*args, **kwargs):
                # Find request in args/kwargs
                request = None
                for arg in args:
                    if isinstance(arg, Request):
                        request = arg
                        break
                if request is None:
                    request = kwargs.get("request")
                
                if request:
                    limiter = self._get_limiter(request)
                    key = request.client.host if request.client else "anonymous"
                    allowed = await limiter.check_limit(key, count, window)
                    if not allowed:
                        raise HTTPException(
                            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
                            detail=f"Rate limit exceeded"
                        )
                return await func(*args, **kwargs)
            return wrapper
        return decorator


# Global instance for backward compatibility
limiter = CompatLimiter()