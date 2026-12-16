"""Criptografía compatible con Cloudflare Workers (Web Crypto API)."""

import base64
import hashlib
import hmac
import json
import time
import os
from typing import Optional, Dict, Any

# Detectar si estamos en Workers (Pyodide) o entorno local
try:
    from js import crypto, TextEncoder, Uint8Array
    HAS_WEB_CRYPTO = True
except ImportError:
    HAS_WEB_CRYPTO = False
    import secrets

class WebCryptoJWT:
    """JWT HS256 usando Web Crypto API."""
    
    def __init__(self, secret_key: str):
        self.secret_key = secret_key
        self._key = None
    
    async def _get_key(self):
        if self._key is not None:
            return self._key
        
        if HAS_WEB_CRYPTO:
            encoder = TextEncoder.new()
            key_data = encoder.encode(self.secret_key)
            self._key = await crypto.subtle.importKey(
                "raw", key_data, 
                {"name": "HMAC", "hash": "SHA-256"}, 
                False, ["sign", "verify"]
            )
        else:
            self._key = self.secret_key.encode()
        return self._key
    
    def _base64url_encode(self, data: bytes) -> str:
        return base64.urlsafe_b64encode(data).decode().rstrip("=")
    
    def _base64url_decode(self, data: str) -> bytes:
        padding = '=' * (-len(data) % 4)
        return base64.urlsafe_b64decode(data + padding)
    
    async def create_token(self, payload: Dict[str, Any], expires_delta: int = 1800) -> str:
        header = {"alg": "HS256", "typ": "JWT"}
        now = int(time.time())
        payload = {**payload, "iat": now, "exp": now + expires_delta}
        
        header_b64 = self._base64url_encode(json.dumps(header, separators=(",", ":")).encode())
        payload_b64 = self._base64url_encode(json.dumps(payload, separators=(",", ":")).encode())
        signing_input = f"{header_b64}.{payload_b64}"
        
        if HAS_WEB_CRYPTO:
            key = await self._get_key()
            encoder = TextEncoder.new()
            sig_bytes = await crypto.subtle.sign("HMAC", key, encoder.encode(signing_input))
            signature = self._base64url_encode(Uint8Array.new(sig_bytes))
        else:
            signature = self._base64url_encode(
                hmac.new(self.secret_key.encode(), signing_input.encode(), hashlib.sha256).digest()
            )
        
        return f"{signing_input}.{signature}"
    
    async def verify_token(self, token: str) -> Optional[Dict[str, Any]]:
        try:
            parts = token.split(".")
            if len(parts) != 3:
                return None
            
            header_b64, payload_b64, signature_b64 = parts
            signing_input = f"{header_b64}.{payload_b64}"
            
            # Verificar firma
            if HAS_WEB_CRYPTO:
                key = await self._get_key()
                encoder = TextEncoder.new()
                sig_bytes = self._base64url_decode(signature_b64)
                valid = await crypto.subtle.verify(
                    "HMAC", key, Uint8Array.new(sig_bytes), encoder.encode(signing_input)
                )
                if not valid:
                    return None
            else:
                expected_sig = self._base64url_encode(
                    hmac.new(self.secret_key.encode(), signing_input.encode(), hashlib.sha256).digest()
                )
                if not hmac.compare_digest(signature_b64, expected_sig):
                    return None
            
            # Decodificar payload
            payload = json.loads(self._base64url_decode(payload_b64).decode())
            
            # Verificar expiración
            if payload.get("exp", 0) < int(time.time()):
                return None
            
            return payload
        except Exception:
            return None


class WebCryptoHash:
    """Hash de contraseñas compatible con Workers (PBKDF2 via Web Crypto)."""
    
    def __init__(self, iterations: int = 100000):
        self.iterations = iterations
    
    async def hash_password(self, password: str) -> str:
        if HAS_WEB_CRYPTO:
            encoder = TextEncoder.new()
            salt = crypto.getRandomValues(Uint8Array.new(16))
            password_key = await crypto.subtle.importKey(
                "raw", encoder.encode(password), "PBKDF2", False, ["deriveBits"]
            )
            derived = await crypto.subtle.deriveBits(
                {"name": "PBKDF2", "hash": "SHA-256", "salt": salt, "iterations": self.iterations},
                password_key, 256
            )
            hash_bytes = Uint8Array.new(derived)
            return f"pbkdf2_sha256${self.iterations}${base64.b64encode(salt).decode()}${base64.b64encode(hash_bytes).decode()}"
        else:
            # Fallback local: usar passlib si está disponible, sino PBKDF2 manual
            try:
                from passlib.context import CryptContext
                pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
                return pwd_context.hash(password)
            except ImportError:
                # PBKDF2 manual fallback
                salt = os.urandom(16)
                derived = hashlib.pbkdf2_hmac('sha256', password.encode(), salt, self.iterations)
                return f"pbkdf2_sha256${self.iterations}${base64.b64encode(salt).decode()}${base64.b64encode(derived).decode()}"
    
    async def verify_password(self, plain: str, hashed: str) -> bool:
        if not hashed.startswith("pbkdf2_sha256$"):
            # Fallback bcrypt
            try:
                from passlib.context import CryptContext
                pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
                return pwd_context.verify(plain, hashed)
            except ImportError:
                return False
        
        _, iterations_str, salt_b64, hash_b64 = hashed.split("$")
        iterations = int(iterations_str)
        salt = base64.b64decode(salt_b64)
        expected_hash = base64.b64decode(hash_b64)
        
        if HAS_WEB_CRYPTO:
            encoder = TextEncoder.new()
            password_key = await crypto.subtle.importKey(
                "raw", encoder.encode(plain), "PBKDF2", False, ["deriveBits"]
            )
            derived = await crypto.subtle.deriveBits(
                {"name": "PBKDF2", "hash": "SHA-256", "salt": salt, "iterations": iterations},
                password_key, 256
            )
            return hmac.compare_digest(Uint8Array.new(derived), expected_hash)
        else:
            derived = hashlib.pbkdf2_hmac('sha256', plain.encode(), salt, iterations)
            return hmac.compare_digest(derived, expected_hash)


# Instancias globales (se inicializan en lifespan)
jwt_handler: Optional[WebCryptoJWT] = None
hash_handler: Optional[WebCryptoHash] = None

def init_crypto(secret_key: str, iterations: int = 100000):
    global jwt_handler, hash_handler
    jwt_handler = WebCryptoJWT(secret_key)
    hash_handler = WebCryptoHash(iterations)