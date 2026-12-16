# Motor de Ofertas y Ventas — NEXUS-005 Fase C

**Fecha:** 2026-12-15  
**Estado:** IMPLEMENTADA_Y_VERIFICADA

## 1. Resumen

El **Motor de Ofertas** implementa el circuito comercial dual: ofertas de afiliación (dirigen a comerciante externo) y ofertas de comercio directo (productos propios con cobro via Pey/CoDi). Registra clics, conversiones verificadas y calcula comisiones confirmadas.

## 2. Modelo de datos

### Offer (app/models/offer.py)
```python
class Offer(BaseModel):
    name: str
    slug: str (unique)
    description: str | None
    
    # TIPO DE OFERTA - Diferencia circuitos
    offer_type: OfferType               # AFFILIATE | DIRECT
    status: OfferStatus                 # DRAFT | ACTIVE | PAUSED | COMPLETED | ARCHIVED
    
    # Producto asociado
    product_id: UUID | None             # FK a Product (opcional para ofertas custom)
    
    # Enlaces de destino
    destination_url: str | None         # URL final (landing, PDP, checkout)
    affiliate_link: str | None          # Link de tracking afiliado (solo AFFILIATE)
    
    # Comisión
    commission_rate: float              # %
    commission_type: str                # percentage | fixed
    commission_fixed: float | None
    
    # Restricciones
    allowed_countries: list[str]
    restricted_countries: list[str]
    start_date: datetime | None
    end_date: datetime | None
    
    # Métricas (solo lectura, actualizadas por servicio)
    clicks_count: int                   # Clics registrados (NO son ventas)
    conversions_count: int              # Conversiones VERIFICADAS
    revenue_generated: float            # Ingreso bruto reportado
    commissions_verified: float         # Comisión CONFIRMADA por red
    
    # Relaciones
    workspace_id: UUID
    created_by_id: UUID
    campaign_id: UUID | None            # Campaña asociada (opcional)
```

### OfferType (Enum) — Regla de oro
```python
class OfferType(str, Enum):
    AFFILIATE = "affiliate"   # Circuito 1: Nexus → comerciante externo
                              # La red gestiona cobro
                              # Nexus registra clics + conversiones CON EVIDENCIA
                              # Comisión reconocida según condiciones de la red
    
    DIRECT = "direct"         # Circuito 2: Nexus gestiona pedido + cobro (Pey/CoDi)
                              # Productos propios o comercios participantes
                              # Cobro real via Pey/CoDi (sandbox)
                              # NUNCA mezclar ingresos afiliación con fondos cobrados por Nexus
```

### OfferStatus (Enum)
| Valor | Significado |
|-------|-------------|
| `draft` | Borrador, no visible públicamente |
| `active` | Activa, recibiendo tráfico |
| `paused` | Pausada manualmente |
| `completed` | Finalizada (fecha fin o objetivo alcanzado) |
| `archived` | Archivada, solo lectura |

### Conversion (app/models/offer.py)
```python
class Conversion(BaseModel):
    offer_id: UUID                      # FK a Offer
    
    # Identificación externa
    reference_id: str | None            # ID de clic referencia (subid, click_id)
    external_transaction_id: str | None # ID transacción de la red/Pey
    
    # Monto y comisión
    amount: float                       # Monto de la venta
    currency: str                       # MXN
    commission_amount: float            # Comisión calculada
    commission_verified: bool           # SOLO true si red/Pey confirma
    
    # Estado de verificación (OBLIGATORIO)
    status: ConversionStatus            # PENDING | VERIFIED | REJECTED | EXPIRED
    verification_source: str | None     # awin | amazon | pey_webhook | manual
    verification_evidence: dict         # Prueba: transaction_id, screenshot, webhook_payload
    verified_at: datetime | None
    
    # Link a lead (opcional)
    lead_id: UUID | None
    
    workspace_id: UUID
    created_at: datetime
```

### ConversionStatus (Enum)
| Valor | Significado | Cuándo usar |
|-------|-------------|-------------|
| `pending` | Pendiente de verificación | Recibida notificación, sin evidencia |
| `verified` | Verificada con evidencia | Red/Pey confirmó + evidence guardada |
| `rejected` | Rechazada (sin evidencia) | Tiempo excedido o evidencia inválida |
| `expired` | Expirada sin conversión | Clic sin conversión en ventana de cookie |

## 3. Endpoints API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/v1/offers` | Crear oferta (AFFILIATE o DIRECT) |
| GET | `/api/v1/offers` | Listar ofertas (filtros: status, offer_type, campaign_id) |
| GET | `/api/v1/offers/{id}` | Obtener oferta con producto |
| PATCH | `/api/v1/offers/{id}` | Actualizar oferta (estado, urls, comisión) |
| POST | `/api/v1/offers/{id}/click` | Registrar clic (incrementa clicks_count) |
| POST | `/api/v1/offers/conversions` | Registrar conversión (PENDING por defecto) |
| GET | `/api/v1/offers/conversions` | Listar conversiones del workspace |
| POST | `/api/v1/offers/conversions/{id}/verify` | Verificar conversión (PENDING → VERIFIED) |

## 4. Servicio (app/services/offer_service.py)

```python
class OfferService:
    # Ofertas
    async def create_offer(...) -> Offer
    async def list_offers(...) -> List[Offer]
    async def get_offer(...) -> Offer | None
    async def update_offer(...) -> Offer | None
    async def record_click(offer_id, workspace_id) -> Offer | None
    
    # Conversiones
    async def create_conversion(
        offer_id, workspace_id, amount, currency,
        commission_amount, reference_id, external_transaction_id,
        verification_source, verification_evidence, status, lead_id
    ) -> Conversion
    
    async def verify_conversion(
        conversion_id, workspace_id, verified,
        verification_source, evidence
    ) -> Conversion | None
    
    async def list_conversions(workspace_id) -> List[Conversion]
```

## 5. Reglas de negocio críticas

### 5.1 Clics ≠ Ventas
```python
# POST /offers/{id}/click solo incrementa clicks_count
# NO crea conversión, NO calcula comisión, NO afecta revenue
```

### 5.2 Conversiones requieren evidencia
```python
# Al crear conversión: status=PENDING, commission_verified=False
# Al verificar: 
#   - Si verified=True: status=VERIFIED, commission_verified=True, verified_at=now
#   - Actualiza métricas de la oferta: conversions_count++, revenue_generated+=amount, commissions_verified+=commission_amount
#   - Si verified=False: status=REJECTED
```

### 5.3 Separación de circuitos en métricas
| Métrica | AFFILIATE | DIRECT |
|---------|-----------|--------|
| `clicks_count` | ✅ | ✅ |
| `conversions_count` | Solo VERIFIED por red | Solo VERIFIED por Pey |
| `revenue_generated` | Bruto reportado por red | Bruto confirmado por Pey |
| `commissions_verified` | ✅ (neto confirmado red) | N/A (usar payments) |

### 5.4 Verificación obligatoria
- **NUNCA** inferir conversión por visita o clic
- **SIEMPRE** requerir `verification_source` y `verification_evidence` para `VERIFIED`
- **SOLO** comisiones `verified=True` cuentan en reportes de ingresos

## 6. Tests (backend/tests/test_offers.py)

| Test | Qué verifica |
|------|--------------|
| `test_offers_require_auth` | 401 sin token |
| `test_create_and_list_offers` | CRUD ofertas AFFILIATE/DIRECT, estados, link a producto |
| `test_create_and_verify_conversion` | Conversión PENDING → VERIFIED, métricas actualizadas, evidencia |
| `test_offers_isolation` | Usuario B no ve ofertas de A |

**Resultado:** 4/4 tests PASSED

## 7. Frontend

- **Ofertas**: Integrado en `Products.tsx` (crear oferta desde producto)
- **Conversiones**: Pendiente página dedicada (ver `Sales Pipeline`)
- **Indicadores visuales**: 
  - Badge `offer_type`: "Afiliado" / "Directo"
  - Badge `status`: draft/active/paused/completed/archived
  - Métricas separadas: Clics | Conversiones verificadas | Comisión verificada

## 8. Checklist de aceptación Fase C

- [x] Crear ofertas (AFFILIATE | DIRECT)
- [x] Asociar productos (FK opcional)
- [x] Crear propuestas comerciales (descripción, comisión, restricciones)
- [x] Registrar enlaces de destino (destination_url, affiliate_link)
- [x] Crear campañas (link campaign_id opcional)
- [x] Definir estados (DRAFT → ACTIVE → PAUSED → COMPLETED → ARCHIVED)
- [x] Relacionar campañas con nichos (via Campaign.target_products)
- [x] Registrar clics (endpoint dedicado, NO son ventas)
- [x] Registrar conversiones (PENDING por defecto, requiere evidencia)
- [x] Calcular comisiones verificadas (solo VERIFIED actualiza métricas)
- [x] Clics no confundidos con ventas
- [x] Conversiones no inferidas por visitas/clics
- [x] Cada conversión con fuente y estado de verificación
- [x] Tests automatizados (4 tests passing)

## 9. Limitaciones conocidas

1. **No hay webhook receiver real para redes afiliadas**: `verification_source` y `verification_evidence` se llenan manualmente; future adapters automatizarán
2. **No hay conciliación automática**: `reconciliations` tabla existe pero sin proceso automático
3. **Ventana de cookie no enforceada**: `cookie_duration_days` en AffiliateNetwork es informativo
4. **Atribución last-click por defecto**: No hay modelo de atribución multi-touch implementado
5. **Frontend de conversiones pendiente**: Página `Sales Pipeline` enrutada pero sin UI completa

---

**Clasificación:** IMPLEMENTADA_Y_VERIFICADA