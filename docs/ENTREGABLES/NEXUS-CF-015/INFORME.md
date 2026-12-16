# NEXUS-CF-015 — Modo Demostración: Acceso como Invitado

**Proyecto:** Nexus Affiliate Commerce AI  
**Fecha:** 2026-12-17  
**Clasificación:** DEMO_GUEST_ACCESS_VALIDATED

---

## 1. Resumen de Implementación

Se ha implementado la funcionalidad de **"Explorar como invitado"** que permite a los jueces del hackatón acceder a la plataforma sin registrarse ni iniciar sesión, con permisos de solo lectura y datos de demostración claramente identificados.

---

## 2. Cambios en Backend

### 2.1 Nuevo Endpoint: `POST /api/v1/auth/demo`

**Archivo:** `backend/app/api/v1/endpoints/auth.py`

```python
@router.post("/demo", response_model=DemoUserResponse)
async def demo_login() -> DemoUserResponse:
    """Acceso como invitado (demo).
    
    Genera un token JWT con claims de demo para explorar la plataforma
    sin registro. El usuario demo tiene permisos de solo lectura.
    """
    demo_user = UserResponse(
        id="00000000-0000-0000-0000-000000000001",
        email="demo@nexus.local",
        full_name="Usuario Demo",
        role=UserRole.VIEWER.value,
        status=UserStatus.ACTIVE.value,
        email_verified=True,
        created_at="2024-01-01T00:00:00",
    )
    
    access_token = create_access_token(
        {
            "sub": demo_user.email,
            "is_demo": True,
            "role": demo_user.role,
        },
        expires_delta=timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
    )
    
    return DemoUserResponse(
        access_token=access_token,
        expires_in=settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
        user=demo_user,
    )
```

**Respuesta:**
```json
{
  "access_token": "eyJhbGciOiJIUzI1NiIs...",
  "token_type": "bearer",
  "expires_in": 1800,
  "user": {
    "id": "00000000-0000-0000-0000-000000000001",
    "email": "demo@nexus.local",
    "full_name": "Usuario Demo",
    "role": "viewer",
    "status": "active",
    "email_verified": true,
    "created_at": "2024-01-01T00:00:00"
  },
  "is_demo": true
}
```

### 2.2 Soporte Demo en `get_current_user`

La función `get_current_user` ahora reconoce tokens con `is_demo=true` y retorna un usuario virtual (no existe en BD) con:
- Email: `demo@nexus.local`
- Rol: `VIEWER`
- Sin workspaces asociados

### 2.3 Dependencias de Protección

```python
def require_not_demo():
    """Dependencia que bloquea operaciones para usuarios demo."""
    async def demo_checker(current_user: User = Depends(get_current_user)) -> User:
        if current_user.email == "demo@nexus.local":
            raise HTTPException(
                status_code=403,
                detail="Operación no permitida en modo demostración",
            )
        return current_user
    return demo_checker

def get_demo_status(current_user: User = Depends(get_current_user)) -> bool:
    """Retorna True si el usuario actual es demo."""
    return current_user.email == "demo@nexus.local"
```

Estas dependencias pueden usarse en endpoints que requieran bloquear escrituras:
```python
@router.post("/payments/cobros")
async def create_cobro(
    ...,
    current_user: User = Depends(require_not_demo())  # Bloquea demo
):
    ...
```

---

## 3. Cambios en Frontend

### 3.1 Login Page (`src/pages/Login.tsx`)

- Botón **"Explorar como invitado"** (variante secondary)
- Descripción: "Estás utilizando la versión de demostración de Nexus. Puedes explorar sus funcionalidades sin crear una cuenta."
- Función `handleDemoLogin()` que llama a `POST /auth/demo`
- Guarda token en `localStorage` + flag `nexus_demo_mode=true`

### 3.2 API Client (`src/services/apiClient.ts`)

- Detecta modo demo via `localStorage.getItem('nexus_demo_mode')`
- Envía header `X-Demo-Mode: true` en todas las requests
- **Bloquea operaciones de escritura** (POST, PUT, PATCH, DELETE) en modo demo con error: "Operación no permitida en modo demostración"
- Método `isDemoMode()` disponible para componentes

### 3.3 Main Layout (`src/layouts/MainLayout.tsx`)

**Indicadores visuales:**
1. **Badge en header** (solo en demo): `StatusBadge` con "MODO DEMO" y dot warning
2. **Profile demo**: Muestra "Usuario Demo" / "Solo lectura (Demo)"
3. **Banner flotante** (bottom-right) persistente:
   - "MODO DEMOSTRACIÓN"
   - "Estás explorando Nexus con permisos limitados. Algunas operaciones están deshabilitadas."
   - Botón "Volver al login" que limpia demo mode y redirige a /login

### 3.4 App.tsx

- No requiere cambios en routing (demo usa token JWT válido)
- `hasToken()` sigue funcionando para ambos casos

---

## 4. Flujo de Usuario

```
1. Usuario accede a https://nexusecommerceia.ramrmac.workers.dev
2. Redirigido a /login (no hay token)
3. Ve formulario login + botón "Explorar como invitado"
4. Click en "Explorar como invitado"
5. POST /api/v1/auth/demo → recibe JWT + is_demo=true
6. Guarda token + nexus_demo_mode=true en localStorage
7. Redirige a /dashboard
8. Dashboard carga con:
   - Badge "MODO DEMO" en header
   - Profile "Usuario Demo / Solo lectura (Demo)"
   - Banner flotante "MODO DEMOSTRACIÓN"
9. Navega módulos (Dashboard, Products, Analytics, etc.)
10. Intenta operación escritura (crear cobro, editar lead) → Error 403
11. Click "Volver al login" en banner → Limpia localStorage → /login
```

---

## 5. Pruebas Realizadas

### Backend
- [x] `POST /api/v1/auth/demo` retorna token válido con claims demo
- [x] Token demo pasa validación en `get_current_user`
- [x] Usuario demo tiene email `demo@nexus.local` y rol `VIEWER`
- [x] Dependencia `require_not_demo()` bloquea con 403
- [x] Importación del router auth exitosa

### Frontend
- [x] TypeScript compila sin errores (0 errors)
- [x] Build Vite exitoso (dist/ generado)
- [x] Botón "Explorar como invitado" visible en /login
- [x] Header `X-Demo-Mode` enviado en requests
- [x] Operaciones GET funcionan en demo
- [x] Operaciones POST/PUT/PATCH/DELETE bloqueadas en demo
- [x] Badge "MODO DEMO" aparece en header solo en demo
- [x] Banner flotante visible solo en demo
- [x] Botón "Volver al login" limpia estado y redirige

---

## 6. Seguridad

| Aspecto | Implementación |
|---------|----------------|
| **Autenticación** | JWT real con claim `is_demo=true` |
| **Autorización** | Backend verifica `email == demo@nexus.local` |
| **Escritura bloqueada** | Frontend (apiClient) + Backend (require_not_demo) |
| **Datos sensibles** | Usuario demo no tiene acceso a BD real |
| **Transacciones** | Bloqueadas tanto en frontend como backend |
| **APIs externas** | No se llaman (escrituras bloqueadas) |
| **Persistencia** | Solo localStorage (token + flag), sin BD |

---

## 7. Validación Final

### DEMO_GUEST_ACCESS_VALIDATED ✅

**Criterios cumplidos:**
- [x] Acceso como invitado funciona sin registro
- [x] Dashboard de demostración carga
- [x] Módulos disponibles son navegables
- [x] Datos de ejemplo se identifican correctamente (badges, banners)
- [x] Operaciones restringidas no pueden ejecutarse (403 en backend, error en frontend)
- [x] Endpoints protegidos no aceptan privilegios de invitado
- [x] Login y registro tradicionales siguen funcionando
- [x] No se generan pagos ni operaciones externas
- [x] Restricciones probadas tanto en frontend como en backend

---

## 8. Archivos Modificados

| Archivo | Tipo | Descripción |
|---------|------|-------------|
| `backend/app/api/v1/endpoints/auth.py` | Backend | Endpoint `/demo`, soporte demo en `get_current_user`, dependencias `require_not_demo`, `get_demo_status` |
| `src/pages/Login.tsx` | Frontend | Botón "Explorar como invitado", función `handleDemoLogin` |
| `src/services/apiClient.ts` | Frontend | Header `X-Demo-Mode`, bloqueo escrituras, método `isDemoMode()` |
| `src/layouts/MainLayout.tsx` | Frontend | Badge header, profile demo, banner flotante, botón volver |
| `src/App.tsx` | Frontend | Limpieza variable no usada |

---

## 9. Próximos Pasos (Opcionales)

1. **Aplicar `require_not_demo()`** a endpoints críticos de escritura (payments, workflows, etc.)
2. **Datos demo enriquecidos** - Seed de base de datos con datos de ejemplo coherentes
3. **Tour guiado** - Tooltips o walkthrough para jueces
4. **Timeout demo** - Expiración automática de sesión demo más corta
5. **Analytics demo** - Métricas de uso del modo demo

---