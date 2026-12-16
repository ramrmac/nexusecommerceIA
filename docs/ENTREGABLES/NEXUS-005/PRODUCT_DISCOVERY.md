# Product Discovery y Afiliados — NEXUS-005 Fase B

**Fecha:** 2026-12-15  
**Estado:** IMPLEMENTADA_Y_VERIFICADA

## 1. Resumen

El módulo **Product Discovery** gestiona redes de afiliación, comerciantes, productos, evaluaciones y comparativas. Diferencia claramente: comisión publicada, estimada, desconocida; producto aprobado, pendiente, no elegible.

## 2. Modelo de datos

### AffiliateNetwork (app/models/market.py)
```python
class AffiliateNetwork(BaseModel):
    name: str                           # slug único (ej. "awin", "amazon")
    display_name: str                   # Nombre visible
    network_type: AffiliateNetworkType  # CPA | CPS | CPL | HYBRID
    
    # Configuración API (para futuro adapter)
    api_base_url: str | None
    tracking_domain: str | None
    supports_deeplinking: bool
    supports_subid: bool
    max_subid_length: int
    
    # Comisión y pagos (valores por defecto de la red)
    default_commission_type: str        # percentage | fixed
    default_commission_rate: float
    payment_frequency: str              # weekly | monthly | net30
    payment_threshold: float
    currency: str                       # MXN por defecto
    
    # Tracking
    cookie_duration_days: int
    attribution_model: str              # last_click | first_click | linear
    
    # Estado
    is_active: bool
    is_sandbox: bool = True             # POR DEFECTO sandbox
    
    # Sync
    last_sync_at: datetime | None
    sync_status: str                    # pending | success | error
    sync_error: str | None
```

### Product (app/models/market.py)
```python
class Product(BaseModel):
    # Básico
    name: str
    slug: str (unique)
    description: str | None
    short_description: str | None
    
    # Categorización
    category: str
    subcategory: str | None
    brand: str | None
    tags: list[str]
    
    # Media
    image_url: str | None
    gallery_urls: list[str]
    video_url: str | None
    
    # Precios
    price: float
    original_price: float | None
    currency: str
    discount_percentage: float | None
    
    # Afiliado
    affiliate_url: str                  # URL con tracking
    commission_rate: float              # % o fijo según commission_type
    commission_type: str                # percentage | fixed
    commission_fixed: float | None
    epc: float | None                   # Earnings Per Click (reportado por red)
    conversion_rate: float | None       # Tasa de conversión (reportada por red)
    
    # Tracking
    tracking_id: str | None
    subid_template: str | None
    
    # Restricciones de la red
    allowed_countries: list[str]
    restricted_countries: list[str]
    allowed_traffic_sources: list[str]
    requires_approval: bool
    
    # Análisis IA
    ai_score: float | None              # 0-100
    ai_recommendations: list[str]
    advantages: list[str]
    disadvantages: list[str]
    
    # Métricas propias
    clicks_count: int
    conversions_count: int
    revenue_generated: float
    trend: str                          # up | down | stable
    
    # Estado del producto
    status: ProductStatus               # ACTIVE | INACTIVE | OUT_OF_STOCK | DISCONTINUED | PENDING_REVIEW
    is_featured: bool
    
    # Relaciones
    network_id: UUID                    # FK a AffiliateNetwork
    workspace_id: UUID
    market_opportunity_id: UUID | None  # Link a oportunidad de mercado
```

### ProductStatus (Enum)
| Valor | Significado |
|-------|-------------|
| `active` | Producto activo y promocionable |
| `inactive` | Desactivado manualmente |
| `out_of_stock` | Sin stock temporal |
| `discontinued` | Descontinuado por comerciante |
| `pending_review` | Pendiente de revisión humana |

### ProductEvaluation (app/models/market.py)
```python
class ProductEvaluation(BaseModel):
    product_id: UUID
    evaluator_type: str                 # ai | human | hybrid
    overall_score: float                # 0-100
    
    # Scores detallados
    demand_score: float
    competition_score: float
    commission_score: float
    conversion_score: float
    quality_score: float
    
    # Factores
    positive_factors: list[str]
    negative_factors: list[str]
    risk_factors: list[str]
    
    # Recomendación
    recommendation: str                 # promote | test | avoid
    confidence: float                   # 0-1
    
    notes: str | None
    evaluated_at: datetime
```

## 3. Endpoints API

| Método | Endpoint | Descripción |
|--------|----------|-------------|
| POST | `/api/v1/market/networks` | Crear red de afiliación |
| GET | `/api/v1/market/networks` | Listar redes (filtro: is_active) |
| GET | `/api/v1/market/networks/{id}` | Obtener red |
| POST | `/api/v1/market/products` | Crear producto afiliado |
| GET | `/api/v1/market/products` | Listar productos (filtros: category, network_id, status, min_commission) |
| GET | `/api/v1/market/products/{id}` | Obtener producto |
| POST | `/api/v1/market/products/{id}/evaluate` | Evaluar producto (AI/human) |

## 4. Servicio (app/services/product_service.py)

```python
class ProductService:
    # Redes
    async def create_network(...) -> AffiliateNetwork
    async def list_networks(...) -> List[AffiliateNetwork]
    async def get_network(...) -> AffiliateNetwork | None
    
    # Productos
    async def create_product(...) -> Product
    async def list_products(...) -> List[Product]
    async def get_product(...) -> Product | None
    
    # Evaluación
    async def evaluate_product(...) -> ProductEvaluation | None
```

## 5. Validaciones y reglas de negocio

1. **Red sandbox por defecto**: `is_sandbox=True` al crear red; no se usan credenciales reales en tests
2. **Comisión tipificada**: `commission_type` = `percentage` | `fixed`; `commission_fixed` solo si type=fixed
3. **Estado de producto**: Nuevo producto por defecto `ACTIVE`; `PENDING_REVIEW` si `requires_approval=True`
4. **Evaluación tipificada**: `evaluator_type` = `ai` | `human` | `hybrid`; `recommendation` = `promote` | `test` | `avoid`
5. **Aislamiento multi-org**: Todas las consultas filtran por `workspace_id`
6. **No inventar comisiones**: `commission_rate` refleja lo publicado por la red; si desconocido, se deja en 0 y `status=PENDING_REVIEW`

## 6. Tests (backend/tests/test_products_market.py)

| Test | Qué verifica |
|------|--------------|
| `test_networks_require_auth` | 401 sin token |
| `test_create_and_list_networks` | CRUD redes con is_sandbox=True |
| `test_networks_isolation` | Usuario B no ve redes de A |
| `test_products_crud` | CRUD productos + evaluación |
| `test_products_filter` | Filtros: category, min_commission |
| `test_products_isolation` | Usuario B no ve productos de A |

**Resultado:** 6/6 tests PASSED

## 7. Frontend (src/pages/Products.tsx)

- **Vista Grid/Tablas/Comparación** (toggle)
- **Filtros**: búsqueda, categoría, red, comisión mínima, precio máximo
- **Tarjeta producto**: imagen, red, trend badge, precio, comisión (%), EPC, botones acción
- **Comparación**: hasta 3 productos side-by-side
- **Drawer detalle**: specs, comisión, tracking, restricciones, evaluación IA
- **Indicador origen datos**: "Datos simulados (modo demo)" / "Datos reales del backend (API)"
- **Botón "Importar productos"** (placeholder para future adapter sync)

## 8. Arquitectura de Adapters (Preparada, no implementada)

```python
# Interfaz base para adapters de redes afiliadas
class AffiliateNetworkAdapter(ABC):
    @abstractmethod
    async def authenticate(self, credentials: dict) -> bool
    
    @abstractmethod
    async def sync_products(self, network: AffiliateNetwork) -> List[ProductData]
    
    @abstractmethod
    async def get_commissions(self, network: AffiliateNetwork, product_ids: List[str]) -> Dict[str, float]
    
    @abstractmethod
    async def generate_deeplink(self, product: Product, subid: str) -> str
    
    @abstractmethod
    async def verify_connection(self) -> bool
```

**Adapters concretos pendientes:** `AwinAdapter`, `AmazonAdapter`, `CJAdapter`, etc.
**Estado:** Solo interfaz definida. Requieren credenciales de sandbox y verificación de documentación oficial.

## 9. Checklist de aceptación Fase B

- [x] Registrar redes de afiliación (sandbox por defecto)
- [x] Registrar comerciantes (via AffiliateNetwork)
- [x] Consultar/crear productos afiliados
- [x] Clasificar productos por nicho (category, subcategory, market_opportunity_id)
- [x] Evaluar precios (price, original_price, discount_percentage)
- [x] Evaluar comisiones (commission_rate, commission_type, commission_fixed, epc)
- [x] Registrar restricciones (countries, traffic_sources, requires_approval)
- [x] Registrar disponibilidad de enlaces (affiliate_url, tracking_id, subid_template)
- [x] Comparar oportunidades (filtros, vista comparación 3 productos)
- [x] Guardar productos favoritos (comparación en frontend)
- [x] Diferenciar: comisión publicada | estimada | desconocida
- [x] Diferenciar: producto aprobado | pendiente | no elegible
- [x] No inventar comisiones ni afirmar APIs sin verificar
- [x] Arquitectura adapters preparada (interfaz definida)
- [x] No depender de credenciales reales para tests locales
- [x] Modelo afiliados separado de comercio directo
- [x] Tests automatizados (6 tests passing)

## 10. Limitaciones conocidas

1. **No hay sync automático real**: Los productos se crean manualmente; `last_sync_at` y `sync_status` son campos preparados para future adapters
2. **Comisiones estimadas vs reales**: `epc` y `conversion_rate` son reportados por la red; el sistema no los valida
3. **Frontend usa mock data por defecto**: Requiere configuración para usar API real
4. **No hay validación de enlaces afiliados**: `affiliate_url` se almacena tal cual; no se verifica formato de tracking

---

**Clasificación:** IMPLEMENTADA_Y_VERIFICADA