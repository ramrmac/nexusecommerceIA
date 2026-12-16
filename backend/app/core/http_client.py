"""HTTP Client compatible con Cloudflare Workers (pyfetch nativo).

En Workers: usa pyfetch (built-in)
En desarrollo local: fallback a httpx si pyfetch no disponible
"""

import json
from typing import Any, Dict, Optional
from urllib.parse import urlencode

try:
    from pyfetch import pyfetch
    HAS_PYFETCH = True
except ImportError:
    HAS_PYFETCH = False


class FetchClient:
    """Wrapper sobre pyfetch para Workers."""
    
    async def request(
        self,
        method: str,
        url: str,
        *,
        headers: Optional[Dict[str, str]] = None,
        json_data: Optional[Dict] = None,
        data: Optional[str] = None,
        params: Optional[Dict] = None,
        timeout: float = 30.0
    ) -> Dict[str, Any]:
        
        # Construir URL con query params
        if params:
            url = f"{url}?{urlencode(params)}"
        
        # Preparar headers
        request_headers = {"Content-Type": "application/json"}
        if headers:
            request_headers.update(headers)
        
        # Preparar body
        body = None
        if json_data is not None:
            body = json.dumps(json_data)
        elif data is not None:
            body = data
        
        if HAS_PYFETCH:
            response = await pyfetch(
                url,
                method=method,
                headers=request_headers,
                body=body,
            )
            content_type = response.headers.get("content-type", "")
            return {
                "status": response.status,
                "data": await response.json() if content_type.startswith("application/json") else await response.text(),
                "headers": dict(response.headers),
            }
        else:
            # Fallback SOLO para desarrollo local
            import httpx
            async with httpx.AsyncClient(timeout=timeout) as client:
                response = await client.request(method, url, headers=request_headers, json=json_data, data=data, params=params)
                content_type = response.headers.get("content-type", "")
                return {
                    "status": response.status_code,
                    "data": response.json() if content_type.startswith("application/json") else response.text,
                    "headers": dict(response.headers),
                }
    
    async def get(self, url: str, **kwargs) -> Dict[str, Any]:
        return await self.request("GET", url, **kwargs)
    
    async def post(self, url: str, **kwargs) -> Dict[str, Any]:
        return await self.request("POST", url, **kwargs)
    
    async def put(self, url: str, **kwargs) -> Dict[str, Any]:
        return await self.request("PUT", url, **kwargs)
    
    async def patch(self, url: str, **kwargs) -> Dict[str, Any]:
        return await self.request("PATCH", url, **kwargs)
    
    async def delete(self, url: str, **kwargs) -> Dict[str, Any]:
        return await self.request("DELETE", url, **kwargs)


# Instancia global
fetch_client = FetchClient()