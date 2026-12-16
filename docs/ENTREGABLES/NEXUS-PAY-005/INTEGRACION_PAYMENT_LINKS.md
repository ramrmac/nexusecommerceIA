# INTEGRACIÓN PAYMENT LINKS — NEXUS-PAY-005

**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** NEXUS-PAY-005  
**Fecha:** 2026-12-17  
**Estado:** Implementación simulada (mock) — integración real pendiente de credenciales  

---

## 1. Referencia oficial

- **Documentación:** https://docs.pey.mx/docs/api/create-payment-link/
- **Endpoint:** `POST https://api.pey.mx/payment-link/create`
- **Método:** `POST`
- **Autenticación:** `Bearer <PEY_API_KEY>`

---

## 2. Contrato de Payment Links

### 5.1 Solicitud (PaymentLinkRequest)

| Campo | Tipo | Obligatorio | Descripción |
|-------|------|-------------|-------------|
| `amount` | `float` | **Sí** | Importe en MXN. debe ser > 0 |
| `successUrl` | `string` | **Sí** | URL HTTPS de retorno tras pago exitoso |
| `backUrl` | `string` | **Sí** | URL HTTPS de retorno al cancelar/regresar |
| `hasTip` | `bool` | No (default: `false`) | Permitir propina |
| `clientReferenceId` | `string` | **Sí** | Referencia personalizada del pedido |
| `metadata` | `dict[str, str]` | No | Pares clave/valor escalares |
| `isMultiplePayments` | `bool` | No (default: `false`) | Permitir múltiplos pagos en el mismo link |

**Validaciones obligatorias:**
- `successUrl` y `backUrl` deben comenzar con `https://` (validado por `field_validator`)
- `amount` debe ser > 0
- `clientReferenceId` máx. 255 caracteres

### 5.2 Respuesta (PaymentLinkResponse)

| Campo | Tipo | Descripción |
|-------|------|-------------|
| `id` | `string` | Identificador del Payment Link creado |
| `url` | `string` | URL del Payment Link para abrir o copiar |

### 5.2 Flujo esperado

```
1. Frontend recolecta datos del usuario:
   - amount (importe)
   - successUrl (URL de éxito, debe ser HTTPS)
   - backUrl (URL de regreso, debe ser HTTPS)
   - clientReferenceId (referencia del pedido)
   - Opcionales: hasTip, metadata, isMultiplePayments

2. Frontend llama a api.payments.createCobro({
       amount,
       currency: "MXN",
       payment_method: "payment_link",
       customer_name: name,
       customer_email: email,
       expires_in_minutes: minutes
   )

3. Backend valida permisos y datos

4. Backend crea Transaction con is_simulated=True

5. Backend llama MockPeyService.create_payment_link() o PeyAdapter.create_payment_link()
   - Este último envaría POST /payment-link/create con el payload oficial

6. Backend registra el PaymentLinkResponse(id, url)

7. Frontend muestra:
   - El enlace generado: https://sandbox.pey.mx/pay/{payment_link_id}
   - Botón "Copiar enlace"
   - Botón "Abrir enlace"
   - Estado: Pendiente

8. Frontend: api.payments.getCobro(reference)
   → Retorna TransactionResponse con is_simulado=True, status="pending"

9. El cliente abre el enlace y realiza el pago en el entorno de Pey.
10. Nexus recibe notificación (webhook) o consulta por método oficial.
11. Nexus actualiza transacción y pedido.
```

### 5.2 Modelo Pydantic en backend (PaymentLinkRequest)

```python
class PaymentLinkRequest(BaseModel):
    amount: float = Field(..., gt=0, description="Importe MXN")
    successUrl: str = Field(..., description="URL HTTPS de retorno tras pago exitoso")
    backUrl: str = Field(..., description="URL HTTPS de retorno al cancelar/regresar")
    hasTip: bool = Field(default=False, description="Permitir propina")
    clientReferenceId: str = Field(..., max_length=255, description="Referencia personalizada del pedido")
    metadata: Optional[dict[str, str]] = Field(default=None, description="Pares clave/valor escalares")
    is_multiple_payments: bool = Field(default=False, description="Permitir múltiplos pagos en el mismo link")

    @field_validator("successUrl", "backUrl")
    @classmethod
    def validate_https_url(cls, v: str) -> str:
        if not v.startswith("https://"):
            raise ValueError("URL must be HTTPS")
        return v
```

### 5.2 Respuesta esperada (PaymentLinkResponse)

```python
class PaymentLinkResponse(BaseModel):
    id: str
    url: str
```

---

## 6. Flujo completado en pruebas E2E

```
1. Usuario llena formulario en /payments para Payment Link:
   - amount: 250
   - successUrl: "https://localhost:5173/payment/success"
   - backUrl: "https://localhost:5173/payment/cancel"
   - clientReferenceId: "ORD-2024-00123"
   - hasTip: false

2. Frontend llama a api.payments.createCobro({
       amount: 250,
       currency: "MXN",
       payment_method: "payment_link",
       customer_name: "Test User",
       customer_email: "test@test.com",
       expires_in_minutes: 30
   })

3. Backend create_cobro():
   - Valida JWT + workspace_id
   - Crea Transaction con is_simulated=True
   - MockPeyService.create_payment_link() → {"id": "mock_link_XXXXXXX", "url": "https://sandbox.pey.mx/pay/mock_link_XXXXXXX"}
   - Retorna PaymentRequestResponse con is_simulated=True y payment_url

4. Frontend muestra:
   - Enlace generado: https://sandbox.pey.mx/pay/mock_link_XXXXXXX
   - Botón "Copiar enlace"
   - Botón "Abrir enlace"
   - Estado: Pendiente
   - "[Simulado]" badge

5. Frontend: api.payments.getCobro(reference)
   → Retorna TransactionResponse con status="pending", is_simulado=True
```

---

## 6. Integración real (pendiente)

Igual que CoDi Push, cuando existan credenciales `PEY_API_KEY`:

1. Reemplazar `get_pey_service()` para retornar `PeyAdapter`
2. `PeyAdapter.create_payment_link()` enviará POST /payment-link/create
3. La respuesta contendrá `id` y `url` reales
4. `is_simulated` se pondrá en `False`
5. El frontend mostrará `"Real"` en lugar de `"[Simulado]"`

---

## 6. Validaciones críticas

| Campo | Validación |
|-------|------------|
| `successUrl` | Debe comenzar con `https://` |
| `backUrl` | Debe comenzar con `https://` |
| `amount` | Debe ser > 0 |
| `clientReferenceId` | Máx. 255 caracteres |
| `hasTip` | Booleano (default: `false`) |
| `is_multiple_payments` | Booleano (default: `false`) |

---

## 7. Próximos pasos para integración real

1. Configurar `PEY_API_KEY` en `backend/.env`
2. Verificar `PEY_BASE_URL` (sandbox/production)
3. Configurar `PEY_WEBHOOK_SECRET`
4. Reemplazar `get_pey_service()` para usar `PeyAdapter`
5. Probar `create_payment_link` con credenciales reales
6. Implementar receptor de webhooks `POST /api/v1/webhooks/pey`
7. Probar flujo E2E con credenciales reales
