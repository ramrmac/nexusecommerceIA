# SEGURIDAD Y SIMULADOR — NEXUS-PAY-004

**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** NEXUS-PAY-004  
**Fecha:** 2026-12-16  

---

## 1. Problema identificado (auditoría NEXUS-PAY-DIAG-001)

`MockPeyService.get_payment_status()` devolveba `random.choice(["pending", "confirmed", "failed", "expired"])`. Esto significaba que:

1. Una consulta GET a `/payments/cobros/{reference}` podía cambiar un pago pendiente a confirmado sin una transacción real de Pey.
2. El estado no era estable entre consultas.
3. Una simulación podía presentarse como confirmación real de Pey.

---

## 2. Correcciones aplicadas

### 2.1 Estado estable en MockPeyService

**Archivo:** `backend/app/api/v1/endpoints/payments.py`

```python
@staticmethod
async def get_payment_status(external_id: str) -> dict:
    """Mock get payment status.

    Devuelve un estado estable ("pending") para evitar que una consulta
    GET confirme aleatoriamente un pago sin una transacción real de Pey.
    """
    return {
        "status": "pending",
        "confirmed_at": None,
        "failure_reason": None,
    }
```

Antes: `random.choice(["pending", "confirmed", "failed", "expired"])`  
Después: `"pending"` siempre (estado estable)

### 2.2 Indicador de simulación persistido

**Archivo:** `backend/app/api/v1/endpoints/payments.py`

Al crear una transacción vía `create_cobro()`:
```python
transaction = Transaction(
    ...
    is_simulated=True,  # NUEVO
    ...
)
```

El campo `is_simulated` se añade a los esquemas de respuesta:
- `PaymentRequestResponse.is_simulated: bool = False`
- `TransactionResponse.is_simulated: bool = False`

Y se incluye en los retornos de:
- `create_cobro` → `is_simulated=transaction.is_simulated`
- `get_cobro_status` → `is_simulated=transaction.is_simulated`
- `list_transactions` → `is_simulated=t.is_simulated`

### 2.3 Frontend identifica simulaciones

**Archivo:** `src/pages/Payments.tsx`

- Badge "[Simulado]" junto al estado de cada transacción simulada
- Badge "Simulado (sandbox)" en la pantalla de confirmación de cobro creado
- Mensaje explícito en el formulario: "⚠️ Operación en modo simulado (sandbox). No se realizan cobros reales."
- Estadísticas separan "Simulados" del resto
- Tipo `CobroResponse.isSimulated?: boolean` (opcional, default `true` si no viene del backend)

### 2.4 Aislamiento por organización

Todos los endpoints filtran por `workspace_id` del usuario autenticado:

```python
workspace_id = current_user.workspaces[0].id if current_user.workspaces else None
query = select(Model).where(Model.workspace_id == workspace_id)
```

Esto garantiza que un usuario no puede consultar cobros de otra organización.

### 2.5 Autenticación

- Todos los endpoints de pago requieren JWT Bearer token
- Sin token: `401 Unauthorized`
- El interceptor de axios limpia el token y redirige a `/login` en 401

---

## 3. Reglas de seguridad cumplidas

| Regla | Estado | Implementación |
|-------|--------|----------------|
| Una consulta GET no debe confirmar aleatoriamente un pago | ✅ | `get_payment_status()` devuelve `"pending"` estable |
| Una operación simulada debe persistir `is_simulated = true` | ✅ | `Transaction.is_simulated=True` al crear vía mock |
| El modo mock debe identificarse claramente en backend y frontend | ✅ | Campo `is_simulated` en API; badge "[Simulado]" en UI |
| El estado de una simulación debe permanecer estable | ✅ | Sin cambios aleatorios en GET |
| Ninguna simulación debe contabilizarse como ingreso real | ✅ | `is_simulated` permite filtrar; frontend muestra estadísticas separadas |
| Una solicitud simulada no debe presentarse como confirmación real de Pey | ✅ | Badge "[Simulado]"; mensaje "No se realizan cobros reales" |
| Transacciones de prueba identificadas y aisladas | ✅ | `is_simulated=True` + filtrado por `workspace_id` |
| No permitir consultar cobros de otra organización | ✅ | Filtro por `workspace_id` en todos los endpoints |

---

## 4. Limitaciones del simulador

- `MockPeyService` no llama a la API real de Pey
- Los datos generados (`external_id`, `qr_code_url`, `payment_url`) son simulados y apuntan a `sandbox.pey.mx`
- El estado de un cobro simulado permanece en `"pending"` hasta que se integre Pey real
- No se puede confirmar, fallar o expirar un cobro simulado desde la interfaz (acción de simulación controlada pendiente para fase futura)
- `PEY_API_KEY` no configurada en el backend — integración real bloqueada hasta que haya credenciales válidas

---

## 5. Próximos pasos para integración real Pey

1. Configurar `PEY_API_KEY` en `backend/.env` (sandbox para desarrollo)
2. Reemplazar `MockPeyService` por `PeyAdapter` en `get_pey_service()`
3. Implementar endpoint receptor de webhooks de Pey (`POST /webhooks/pey`)
4. Acción de simulación controlada para pruebas (desarrollo únicamente)
5. Verificación de credenciales live antes de producción
