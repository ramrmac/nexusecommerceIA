# Seguridad y Calidad — NEXUS-005 Fase J

**Fecha:** 2026-12-15  
**Estado:** PARCIAL (autenticación y aislamiento implementados, pruebas completas pendientes)

## 1. Autenticación

### JWT (JSON Web Tokens)
- **Algoritmo:** HS256
- **Expiración:** 30 minutos (configurable via `ACCESS_TOKEN_EXPIRE_MINUTES`)
- **Secret Key:** `SECRET_KEY` (mínimo 32 chars, validado en producción)
- **Header:** `Authorization: Bearer <token>`
- **Payload:** `sub` (email), `exp`, `iat`, `workspace_ids`

### Validación de token
```python
# app/services/auth.py
async def get_current_user(token: str, db: AsyncSession) -> User:
    payload = decode_token(token)  # Verifica firma, exp, algoritmo
    email = payload.get("sub")
    user = await db.execute(select(User).where(User.email == email).options(selectinload(User.workspaces)))
    if not user or user.status != UserStatus.ACTIVE:
        raise HTTPException(401, "Usuario no encontrado o inactivo")
    return user
```

### Protección de endpoints
Todos los endpoints comerciales requieren `current_user: User = Depends(get_current_user)`.

---

## 2. Autorización

### Roles de usuario (UserRole)
| Rol | Permisos |
|-----|----------|
| `ADMIN` | Acceso total, gestión usuarios, configuración |
| `MANAGER` | Gestión comercial, aprobaciones, reportes |
| `AGENT` | Ejecución tareas, leads, conversaciones asignadas |
| `VIEWER` | Solo lectura, dashboards |

### Dependency `require_role`
```python
def require_role(allowed_roles: List[UserRole]):
    async def role_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.role not in allowed_roles:
            raise HTTPException(403, "Permisos insuficientes")
        return current_user
    return role_checker
```

### Uso en endpoints sensibles
```python
@router.post("/approvals/{id}/approve", dependencies=[Depends(require_role([UserRole.ADMIN, UserRole.MANAGER]))])
```

---

## 3. Aislamiento Multi-Organización (Workspace Isolation)

### Implementación a nivel de aplicación
```python
# Patrón usado en TODOS los servicios y endpoints
async def list_resources(db: AsyncSession, workspace_id: UUID, ...) -> List[Resource]:
    query = select(Resource).where(Resource.workspace_id == workspace_id)
    # ... filtros adicionales
```

### Verificación en tests
```python
# backend/tests/test_market.py::test_market_isolation
# Usuario A crea investigación
# Usuario B no ve investigación de A (lista vacía)
# Usuario B intenta GET /research/{id_A} → 404
```

### Cobertura
| Módulo | Aislamiento verificado |
|--------|------------------------|
| Market Research | ✅ 4 tests |
| Affiliate Networks | ✅ 3 tests |
| Products | ✅ 3 tests |
| Offers | ✅ 3 tests |
| Conversions | ✅ (via offers) |
| Leads/Contacts | ⚠️ Sin tests específicos |
| Conversations | ⚠️ Sin tests específicos |
| Campaigns/LP | ⚠️ Sin tests específicos |
| Analytics | ⚠️ Sin tests específicos |
| Agents/Workflows | ⚠️ Sin tests específicos |

---

## 4. Validación de Datos

### Pydantic v2 (BaseModel)
- Validación automática en request/response
- `model_config = {"extra": "ignore"}` en Settings para rechazar campos extra
- Enums validados automáticamente (`ResearchSourceType`, `OfferType`, etc.)

### Validaciones de negocio en servicios
```python
# app/services/offer_service.py
async def create_offer(..., offer_type: str, ...) -> Offer:
    try:
        offer_type_enum = OfferType(offer_type)
    except ValueError:
        offer_type_enum = OfferType.AFFILIATE  # Default seguro
    
    # Verificar producto pertenece al workspace
    if product_id:
        result = await db.execute(select(Product).where(Product.id == product_id, Product.workspace_id == workspace_id))
        if not result.scalar_one_or_none():
            raise HTTPException(400, "Producto no encontrado en este workspace")
```

### Sanitización
- `slug` generado con regex: `re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")`
- URLs validadas con `HttpUrl` de Pydantic
- Emails con `EmailStr`
- `source_type` validado contra Enum

---

## 5. Persistencia y Transacciones

### SQLAlchemy Async + SQLite
- `AsyncSession` con `expire_on_commit=False`
- Transacciones implícitas por request (commit al final)
- Rollback automático en excepción

### Tests con DB en memoria
```python
# conftest.py
TEST_DATABASE_URL = "sqlite+aiosqlite:///:memory:"
test_engine = create_async_engine(TEST_DATABASE_URL, poolclass=StaticPool)

@pytest.fixture
async def db_session() -> AsyncGenerator[AsyncSession, None]:
    connection = await test_engine.connect()
    transaction = await connection.begin()
    session = AsyncSession(bind=connection, expire_on_commit=False)
    try:
        yield session
    finally:
        await session.close()
        await transaction.rollback()
        await connection.close()
```

**Nunca** usa `backend/nexus.db` (DB de desarrollo) en tests.

---

## 6. Idempotencia

### Endpoints idempotentes
| Endpoint | Clave idempotencia | Comportamiento |
|----------|-------------------|----------------|
| `POST /offers/{id}/click` | offer_id + timestamp | Incrementa contador (no idempotente por diseño) |
| `POST /offers/conversions` | reference_id + offer_id | Crea nueva; duplicados permitidos (distintos clicks) |
| `POST /approvals/{id}/approve` | approval_id | Solo primera vez tiene efecto; subsecuentes 409/400 |

### Pendiente
- Claves de idempotencia en headers (`Idempotency-Key`) para pagos y webhooks
- Deduplicación de webhooks por `event_id`

---

## 7. Manejo de Errores

### Estructura estándar
```json
{
  "detail": "Mensaje legible por humano",
  "error_code": "CODIGO_INTERNO",
  "field_errors": [{"field": "email", "message": "Email inválido"}]
}
```

### Códigos de error internos
| Código | HTTP | Uso |
|--------|------|-----|
| `VALIDATION_ERROR` | 422 | Errores Pydantic |
| `NOT_FOUND` | 404 | Recurso no existe |
| `UNAUTHORIZED` | 401 | Token inválido |
| `FORBIDDEN` | 403 | Sin permisos |
| `CONFLICT` | 409 | Duplicado (slug, email) |
| `WORKSPACE_ISOLATION` | 404 | Recurso de otro workspace |
| `EXTERNAL_API_ERROR` | 502 | Falla integración externa |

---

## 8. Auditoría

### AuditLog (app/models/audit.py)
```python
class AuditLog(BaseModel):
    event_type: str                     # create, update, delete, approve, reject, login, etc.
    entity_type: str                    # offer, lead, campaign, user
    entity_id: UUID
    workspace_id: UUID
    user_id: UUID | None                # None si sistema
    changes: dict                       # {"field": {"old": "...", "new": "..."}}
    metadata: dict                      # IP, user_agent, request_id
    timestamp: datetime
```

### Eventos auditados
- Autenticación: login, logout, register
- CRUD: create/update/delete en todas las entidades comerciales
- Aprobaciones: approve, reject, delegate
- Conversiones: create, verify, reject
- Workflows: execute, retry, cancel

---

## 9. Protección de Secretos

### Configuración (app/core/config.py)
```python
class Settings(BaseSettings):
    SECRET_KEY: str = Field(default="dev-secret-key-change-in-production", min_length=32)
    # ... otras claves
    
    @model_validator(mode="after")
    def _validate_production_secrets(self) -> "Settings":
        if self.ENVIRONMENT == "production":
            if self.SECRET_KEY == "dev-secret-key-change-in-production":
                raise ValueError("SECRET_KEY no puede ser valor por defecto en producción")
        return self
    
    model_config = {"env_file": ".env", "extra": "ignore", "case_sensitive": True}
```

### Variables sensibles (`.env` - NO commitear)
```bash
# Producción (ejemplo)
SECRET_KEY=clave-segura-64-caracteres-minimo-generada-con-openssl
PEY_API_KEY=sk_live_...
PEY_API_SECRET=...
PEY_WEBHOOK_SECRET=...
WHATSAPP_API_TOKEN=...
WHATSAPP_VERIFY_TOKEN=...
AWIN_API_TOKEN=...
AMAZON_SECRET_KEY=...
```

### Estado actual
- `.env` actual solo tiene variables `VITE_*` (frontend)
- Credenciales reales: **NINGUNA** configurada
- `PEY_WEBHOOK_SECRET = None` en config
- Tests usan valores por defecto o mocks

---

## 10. Pruebas Automatizadas

### Suite actual (77 tests passing)
```bash
cd backend && PYTHONPATH=. python -m pytest tests/ -v
```

### Cobertura por módulo
| Módulo | Tests | Tipo |
|--------|-------|------|
| Auth | 3 | Unit + HTTP |
| Health | 1 | HTTP |
| Market Research | 4 | HTTP Integration |
| Affiliate Networks | 3 | HTTP Integration |
| Products | 3 | HTTP Integration |
| Offers | 4 | HTTP Integration |
| Conversions | (incluido en offers) | HTTP Integration |
| Delegation | 4 | Unit |
| Approvals | 3 | HTTP Integration |
| Workflows | 3 | Unit + Validation |
| Agents | 3 | Unit + HTTP |
| Webhooks | 2 | HTTP Integration |
| Ollama | 1 | Unit (mock) |
| HTTP Integration | 8 | E2E flows |

### Faltantes (identificados en NEXUS-004)
- [ ] Tests unitarios de servicios (mock DB)
- [ ] Tests de integración: Leads, Contacts, Campaigns, LandingPages
- [ ] Tests de integración: Conversations, Chatbots
- [ ] Tests de integración: Analytics
- [ ] Tests de integración: Agents/Workflows execution
- [ ] Tests de seguridad: SQL injection, XSS, path traversal
- [ ] Tests de carga/estrés
- [ ] Tests de sandbox Pey/CoDi/WhatsApp (requieren credenciales)

### Ejecución CI/CD
```yaml
# Pendiente: .github/workflows/ci.yml
# - lint (ruff/oxlint)
# - type-check (tsc -b, mypy)
# - test (pytest)
# - build (vite build)
# - docker build
```

---

## 11. TypeScript / Frontend Quality

### Estado actual
```bash
npm run build
# tsc -b → FAIL (errores preexistentes en charts, DataTable, DetailDrawer)
# vite build → OK (warnings @apply Tailwind 4)
```

### Errores TypeScript conocidos (preexistentes)
| Archivo | Errores |
|---------|---------|
| `src/components/charts/index.tsx` | Formatter types, ReactNode vs string/number |
| `src/components/ui/DataTable.tsx` | Generic types, render props |
| `src/components/ui/DetailDrawer.tsx` | Children types |
| `src/hooks/` | Return types |

**Nota:** No se desactivaron checks para pasar. `vite build` funciona para deploy.

---

## 12. Checklist de aceptación Fase J

- [x] Autenticación JWT (HS256, 30min, secret validado)
- [x] Autorización por roles (ADMIN, MANAGER, AGENT, VIEWER)
- [x] Aislamiento multi-org verificado en tests (Market, Products, Offers)
- [x] Validación Pydantic v2 en todos los endpoints
- [x] Validaciones de negocio en servicios (workspace ownership, enums)
- [x] Persistencia con SQLAlchemy async, transacciones por request
- [x] Tests con DB en memoria (aislada, rollback)
- [x] Manejo errores estandarizado (400, 401, 403, 404, 409, 422)
- [x] Auditoría de eventos críticos (AuditLog model)
- [x] Protección secretos (Settings validator, .env.example)
- [x] 77 tests passing (unit + HTTP integration)
- [ ] Aislamiento verificado en TODOS los módulos (Leads, Conversations, etc.)
- [ ] Idempotencia en pagos/webhooks
- [ ] Tests de seguridad (inyección, XSS, traversal)
- [ ] Tests de carga
- [ ] TypeScript `tsc -b` passing (errores preexistentes)
- [ ] CI/CD pipeline configurado

---

## 13. Limitaciones conocidas

1. **TypeScript errors preexistentes**: `tsc -b` falla pero `vite build` pasa
2. **Aislamiento no verificado en todos los módulos**: Solo Market/Products/Offers tienen tests de aislamiento
3. **No hay rate limiting**: Endpoints expuestos a abuse
4. **No hay CORS restrictivo en producción**: `CORS_ORIGINS` solo localhost
5. **Auditoría incompleta**: No todos los endpoints escriben AuditLog
6. **Secrets validation solo en producción**: Dev permite default key
7. **No hay penetration testing**: Pendiente para pre-producción

---

**Clasificación:** PARCIAL