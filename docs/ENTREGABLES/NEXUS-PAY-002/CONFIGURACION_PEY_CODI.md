# Configuración Pey/CoDi — NEXUS-PAY-002

**Fecha:** 2026-12-15  
**Fase:** NEXUS-PAY-002  

---

## 1. Variables de Entorno Requeridas

### Archivo `.env` (Raíz del Proyecto)

```bash
# ============================================
# NEXUS AFFILIATE COMMERCE AI - PEY/CODI
# ============================================

# --- Frontend (VITE_*) ---
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_USE_MOCK_DATA=false
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_CHAT=true
VITE_ENABLE_PAYMENTS=true

# --- Backend Pey/CoDi (config.py) ---
# OBLIGATORIOS para integración real (actualmente None)
PEY_API_KEY=
PEY_API_SECRET=
PEY_MERCHANT_ID=
PEY_WEBHOOK_SECRET=

# OPCIONALES (tienen defaults)
PEY_SANDBOX=true
PEY_BASE_URL=https://api.sandbox.pey.mx
```

### Archivo `.env.example` (Para Repositorio)

```bash
# ============================================
# NEXUS AFFILIATE COMMERCE AI - PEY/CODI (EJEMPLO)
# ============================================

# Frontend
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_USE_MOCK_DATA=false
VITE_ENABLE_ANALYTICS=true
VITE_ENABLE_CHAT=true
VITE_ENABLE_PAYMENTS=true

# Backend Pey/CoDi - RELLENAR CON CREDENCIALES REALES
PEY_API_KEY=sk_test_xxxxxxxxxxxxxxxx
PEY_API_SECRET=sk_test_xxxxxxxxxxxxxxxx
PEY_MERCHANT_ID=merchant_xxxxxxxx
PEY_WEBHOOK_SECRET=whsec_xxxxxxxxxxxxxxxx
PEY_SANDBOX=true
PEY_BASE_URL=https://api.sandbox.pey.mx
```

---

## 2. Configuración en Código (`backend/app/core/config.py`)

```python
class Settings(BaseSettings):
    # ... otras configuraciones ...

    # Pey/CoDi
    PEY_API_KEY: Optional[str] = None
    PEY_API_SECRET: Optional[str] = None
    PEY_MERCHANT_ID: Optional[str] = None
    PEY_SANDBOX: bool = True
    PEY_BASE_URL: str = "https://api.sandbox.pey.mx"
    PEY_WEBHOOK_SECRET: Optional[str] = None

    @model_validator(mode="after")
    def _validate_production_secrets(self) -> "Settings":
        if self.ENVIRONMENT == "production":
            default_secret = "dev-secret-key-change-in-production"
            if self.SECRET_KEY == default_secret:
                raise ValueError("SECRET_KEY no puede ser valor por defecto en producción")
            
            # Validar credenciales Pey en producción
            if not self.PEY_API_KEY or not self.PEY_API_SECRET:
                raise ValueError("PEY_API_KEY y PEY_API_SECRET son obligatorios en producción")
            if not self.PEY_WEBHOOK_SECRET:
                raise ValueError("PEY_WEBHOOK_SECRET es obligatorio en producción")
        return self

    model_config = {
        "env_file": ".env",
        "env_file_encoding": "utf-8",
        "case_sensitive": True,
        "extra": "ignore",
    }
```

---

## 3. Uso en Servicios

### Factory de Servicio (`backend/app/api/v1/endpoints/payments.py`)

```python
async def get_pey_service():
    """Get Pey service instance."""
    # TODO: Replace with real Pey client when credentials available
    return MockPeyService()
```

### Migración a Adapter Real (Cuando hay credenciales)

```python
# backend/app/integrations/pey_adapter.py (NUEVO ARCHIVO)
from app.integrations.pey_adapter import PeyAdapter, get_pey_adapter

async def get_pey_service():
    """Get Pey adapter instance."""
    return await get_pey_adapter()
```

### Mock Actual (`MockPeyService` en `payments.py`)

```python
class MockPeyService:
    """Mock Pey service for development without credentials."""

    @staticmethod
    async def create_payment(
        amount: float,
        currency: str,
        reference: str,
        expires_in_minutes: int = 30,
    ) -> dict:
        import uuid
        from datetime import datetime, timedelta, timezone
        return {
            "external_id": f"pey_{uuid.uuid4().hex[:12]}",
            "qr_code_url": f"https://api.sandbox.pey.mx/qr/{reference}",
            "qr_code_data": f"codi://pay?amount={amount}&currency={currency}&reference={reference}",
            "payment_url": f"https://sandbox.pey.mx/pay/{reference}",
            "expires_at": (datetime.now(timezone.utc) + timedelta(minutes=expires_in_minutes)).isoformat(),
        }

    @staticmethod
    async def get_payment_status(external_id: str) -> dict:
        import random
        statuses = ["pending", "confirmed", "failed", "expired"]
        return {
            "status": random.choice(statuses),
            "confirmed_at": None,
            "failure_reason": None,
        }

    @staticmethod
    def verify_webhook_signature(payload: bytes, signature: str, secret: str) -> bool:
        import hmac
        import hashlib
        expected = hmac.new(secret.encode(), payload, hashlib.sha256).hexdigest()
        return hmac.compare_digest(expected, signature)
```

---

## 4. Endpoints de Configuración

### Verificar Configuración (Health Check)

```bash
# Verificar que la app arranca con config
curl http://localhost:8000/health

# Verificar conectividad BD
curl http://localhost:8000/health/db
```

### Verificar Variables Cargadas (Solo Debug)

```python
# En código o endpoint temporal de debug
from app.core.config import get_settings
settings = get_settings()
print(f"PEY_SANDBOX: {settings.PEY_SANDBOX}")
print(f"PEY_BASE_URL: {settings.PEY_BASE_URL}")
print(f"PEY_API_KEY configurada: {bool(settings.PEY_API_KEY)}")
print(f"PEY_WEBHOOK_SECRET configurada: {bool(settings.PEY_WEBHOOK_SECRET)}")
```

---

## 5. Webhook Público (ngrok)

### Configuración Requerida para Recibir Webhooks Reales

```bash
# 1. Instalar ngrok
# https://ngrok.com/download

# 2. Iniciar túnel al backend local (puerto 8000)
ngrok http 8000

# 3. Copiar URL HTTPS generada (ej: https://abcd1234.ngrok-free.app)

# 4. Configurar en Dashboard Pey:
#    Webhook URL: https://abcd1234.ngrok-free.app/api/v1/webhooks/pey
#    Eventos: payment.confirmed, payment.failed, payment.expired, payment.refunded, payment.cancelled

# 5. Verificar en logs de ngrok que llegan requests POST
```

### Variables para Webhook Público (Opcional)

```bash
# En .env si se quiere configurar URL base pública
PEY_WEBHOOK_PUBLIC_URL=https://abcd1234.ngrok-free.app
```

---

## 6. Formato QR CoDi (Estándar)

### Generado por MockPeyService
```
codi://pay?amount=100.0&currency=MXN&reference=NEX-ABC123DEF
```

### Parámetros Estándar CoDi (Banxico)
| Parámetro | Descripción | Ejemplo |
|-----------|-------------|---------|
| `amount` | Importe en centavos o pesos según especificación | `100.0` |
| `currency` | Código ISO 4217 | `MXN` |
| `reference` | Referencia única del comercio | `NEX-ABC123DEF` |
| `concept` | Concepto de pago (opcional) | `Pago pedido #123` |

> **Nota:** El formato exacto debe confirmarse con documentación oficial Pey/CoDi. El mock usa formato inferido.

---

## 6. Checklist de Configuración para Producción

| Ítem | Desarrollo | Producción | Estado Actual |
|------|------------|------------|---------------|
| `PEY_API_KEY` | Opcional (mock) | **Obligatorio** | ❌ No configurada |
| `PEY_API_SECRET` | Opcional (mock) | **Obligatorio** | ❌ No configurada |
| `PEY_MERCHANT_ID` | Opcional (mock) | **Obligatorio** | ❌ No configurada |
| `PEY_WEBHOOK_SECRET` | Opcional (mock) | **Obligatorio** | ❌ No configurada |
| `PEY_SANDBOX` | `true` | `false` | ✅ `true` |
| `PEY_BASE_URL` | `https://api.sandbox.pey.mx` | `https://api.pey.mx` | ✅ Sandbox |
| `PEY_WEBHOOK_SECRET` (validación HMAC) | Opcional | **Obligatorio** | ❌ No configurada |
| URL Webhook pública (ngrok) | Requerida para testing | Configurada en dashboard Pey | ❌ No configurada |

---

## 6. Comandos de Verificación

```bash
# 1. Verificar que la app arranca sin errores de config
cd I:/PROYECTOS/nexuscommerceIA/backend
python -c "from app.core.config import get_settings; s = get_settings(); print('OK:', s.PEY_BASE_URL)"

# 2. Verificar conectividad BD
PYTHONPATH=backend python -c "
import asyncio
from app.core.database import get_db
from sqlalchemy.ext.asyncio import create_async_engine
engine = create_async_engine('sqlite+aiosqlite:///./nexus.db')
async def test():
    async with engine.connect() as conn:
        result = await conn.execute('SELECT 1')
        print('DB OK:', result.scalar())
asyncio.run(test())
"

# 3. Verificar endpoints montados
curl http://localhost:8000/docs | grep -E "payments|webhooks"

# 4. Test crear cobro (requiere auth)
# Ver INFORME_FINAL.md sección 3
```

---

## 7. Estructura de Directorios Relacionada

```
backend/
├── app/
│   ├── core/
│   │   └── config.py              # Config Pey/CoDi
│   ├── api/v1/endpoints/
│   │   ├── payments.py            # Endpoints cobros + MockPeyService
│   │   └── webhooks.py            # Webhook Pey (HMAC, idempotencia)
│   ├── models/
│   │   └── payment.py             # Transaction, WebhookEvent, Reconciliation
│   └── integrations/              # NUEVO - Para adapter real
│       ├── __init__.py
│       └── pey_adapter.py         # Adapter real (cuando haya credenciales)
├── tests/
│   └── test_webhooks.py           # Tests webhook (2 passing)
└── .env                           # Variables de entorno
```

---

**Nota:** Esta configuración permite operar en modo **mock** (sin credenciales) para desarrollo y testing. Para integración real, reemplazar `MockPeyService` por `PeyAdapter` real cuando estén disponibles las credenciales oficiales de Pey/CoDi.