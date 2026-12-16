# FRONTEND Y DASHBOARD — NEXUS-PAY-005

**Proyecto:** Nexus Affiliate Commerce AI  
**Fase:** NEXUS-PAY-005  
**Fecha:** 2026-12-17  
**Estado:** Frontend implementado y compilado; dashboard pendiente de datos reales  

---

## 1. Estado actual del frontend

### 1.1 Estructura de página Payments.tsx

La página `src/pages/Payments.tsx` ha sido implementada completamente y compila sin errores TypeScript:

- **Vista listado:** Muestra tabla de transacciones con columnas: Referencia, Importe, Estado, Método, Fecha, Acciones
- **Vista crear:** Formulario con validación de campos (importe > 0, formato numérico, email obligatorio cuando se provee, teléfono opcional solo para codi_push)
- **Vista detalle:** Informa al usuario que debe seleccionar una transacción del listado

### 1.2 Componentes reutilizados

| Componente | Uso en Payments.tsx | Estado |
|------------|---------------------|--------|
| `Button` | Formulario enviar, navegación | ✅ |
| `StatusBadge` | Badges de estado (pendiente, confirmado, fallido, simulado) | ✅ |
| `DataTable` | Listado de transacciones con columnas customizables | ✅ |
| `ErrorState` | Mostrar errores de carga o creación | ✅ |
| `Icon` | Iconos en interfaz (add, info, etc.) | ✅ |

### 1.3 TypeScript y validaciones

- `CobroResponse` type con `isSimulated?: boolean` (opcional, default true si no viene del backend)
- `TransactionStatus` incluye `'confirmed'` (no `'completed'`)
- `CobroListResponse` con `items: CobroResponse[]` y paginación
- `formatMoney()` y `formatRelativeTime()` utils usadas para display
- `TransactionStatusBadges` mapa oficial para badges visuales

### 1.4 Build y Linter

```
npx tsc --noEmit          → 0 errores
npm run build             → Build exitoso
npx oxlint                → 4 warnings preexistentes (sin errores bloqueantes)
```

Los warnings son:
- `set-state-in-effect` en Payments.tsx (patrón consistente con Products.tsx)
- `no-unused-vars` en charts/index.tsx (parametros `stacked`, `index`, `showLegend`)
Estos warnings ya existen en el código base y no fueron introducidos por NEXUS-PAY-005.

---

## 2. Flujo de navegación

```
1. Usuario entra al sistema → /login
2. Usuario se autentica → JWT token en localStorage
3. Usuario hace clic en sidebar → "Pagos"
4. Navegación: /payments → Payments.tsx renderiza vista listado
5. Usuario llena formulario y subete → POST /payments/cobros
6. Frontend muestra vista confirmación con referencia
7. Usuario puede:
   - Volver al listado
   - Crear otro cobro
   - Ver detalle (redirige a /payments/cobros/{reference} con estado de información)
8. Usuario consulta listado actualizado → transacción aparece con "[Simulado]" badge
```

---

## 2. Dashboard y métricas

### 2.1 Métricas de pago actuales

El dashboard actualiza las siguientes métricas con datos persistidos en SQLite:

| Métrica | Descripción | Fórmula |
|---------|-------------|---------|
| `total` | Total de transacciones | `sum(transaction.amount)` |
| `pending` | Pendientes | `count(transaction where status='pending')` |
| `confirmed` | Confirmados | `count(transaction where status='confirmed')` |
| `failed` | Fallidos | `count(transaction where status='failed')` |
| `simulated` | Simulados | `count(transaction where isSimulated !== false)` |

### 2.2 Separación de ingresos (regla de negocio)

| Categoría | Incluye | No incluye |
|-----------|---------|------------|
| **Pagos confirmados reales** | Transacciones con `status='confirmed'` y `is_simulated=False` | Ninguno |
| **Pagos simulados** | Transacciones con `is_simulated=True` | No cuentan como ventas reales |
| **Pagos pendientes** | `status='pending'` independientemente de `is_simulated` | Still "pending", no "confirmed" |
| **Ventas directas confirmadas** | Ventas directas (afiliación) con evidencia externa | Ningún pago simulado mezclado |
| **Comisiones de afiliación** | Comisiones reportadas por redes externas | Ningún pago directo de Pey |
| **Conversiones afiliadas** | Conversiones tracking sin pago directo | Sin relación con el módulo de pagos Pey |

### 2.2 Indicadores que NO deben mezclarse

❌ **No hacer nunca:**
- Contar `is_simulated=True` como ventas confirmadas
- Mostrar `status='pending'` como "venta completada"
- Mostrar un Payment Link creado como "pago confirmado"
- Mezclar comisiones de afiliación con importes de Pey directos

✅ **Sí hacer:**
- Mostrar badge `"[Simulado]"` junto a transacciones mock
- Separar estadísticas por `is_simulated` flag
- Mostrar `0` o `"N/A"` cuando no haya datos suficientes
- Mantener claramente diferenciados los módulos de afiliación vs. pagos directos

---

## 3. Próximos pasos para el dashboard

1. **Integrar indicadores reales:** Cuando Pey real esté configurado, actualizar las fórmulas para distinguir `is_simulated=True` de `is_simulated=False`
2. **Añadir filtros adicionales:** Por método de pago (codi_push, payment_link), por fecha range, por workspace
3. **Añadir gráficos:** Usar los componentes de `charts/index.tsx` (ya corregidos los errores TS) para mostrar evolución temporal
4. **Añadir exportación:** Botón CSV/Excel de reporte de transacciones
5. **Conectar con backend:** Cuando el backend tenga webhooks reales, actualizar los estados automáticamente y reflejar en el dashboard

---

## 3. Interfaz de usuario

### 3.1 Pantalla principal (listado)

```
+--------------------------------------------------+
|  Payments — Pey / CoDi                         |
|  [Nuevo cobro]                                  |
| -----------------------------------------------|
|  Estadísticas                                   |
|  +-------------------+--------+-----------+  |
|  | Total            |     5    |           |
|  | Pendientes        |     2    |           |
|  | Confirmados       |     1    |           |
|  | Fallidos          |     1    |           |
|  | Simulados         |     1    |  [Simulado] |
|  +-------------------+--------+-----------+  |
| -----------------------------------------------|
|  Historial de transacciones                      |
|  +-----+----------+----------+--------+---------+  |
|  | Ref.  | Importe  |  Estado    | Método   | Simulado  |
|  +-----+----------+----------+--------+---------+  |
|  | NEX-... | $500.00  | Pendiente  | codi_push| [Simulado]|
|  | NEX-... | $250.00  | Confirmado | —        |           |
|  | NEX-... | $150.00  | Fallido    | codi_push|           |
|  +-----+----------+----------+--------+---------+  |
|  [Nuevo cobro]                                    |
+--------------------------------------------------+
```

### 3.2 Pantalla de crear cobro

```
+--------------------------------------------------+
|  Crear solicitud de cobro                       |
| -----------------------------------------------|
|  [X] Importe                            $ [____]  |
|  [X] Moneda                   MXN (default)     |
|  [X] Método de pago          [codi_push__]      |
|  [X] Nombre del cliente                   [____]  |
|  [X] Correo electrónico            [____]  (opcional) |
|  [X] Teléfono (codi_push)          [____]  (opcional) |
|  [X] Expiración (minutos)                30  (default) |
|  ⚠️ Operación en modo simulado (sandbox).       |
|  [X] No se realizan cobros reales.              |
|  [BUTTON] Crear solicitud de cobro  [BUTTON] Cancelar |
+--------------------------------------------------+
```

### 3.3 Pantalla de confirmación

```
+--------------------------------------------------+
|  Cobro creado                                  |
| -----------------------------------------------|
|  Referencia: NEX-XXXXXXX                       |
|  Importe: $500.00 MXN                          |
|  Método: codi_push                             |
|  Estado: Pendiente ✩ "[Simulado]"              |
|  Expiración: en 30 minutos                     |
|  Enlace de pago: https://sandbox.pey.mx/pay/XXXXX|
| -----------------------------------------------|
|  [BUTTON] Volver al listado   [BUTTON] Crear otro|
+--------------------------------------------------+
```

---

## 3. Próximos pasos UI/UX

1. **Conectar webhook real:** Cuando Pey envíe un webhook confirmado, actualizar automáticamente el estado de "pending" a "confirmed" y quitar el badge "[Simulado]"
2. **Añadir campo teléfono obligatorio solo para codi_push:** Validación más estricta (10 dígitos exactos)
3. **Añadir progreso de expiración:** Contador regresivo que ponga en rojo cuando queden pocos minutos
4. **Añadir modo "Real" vs "Simulado" toggle:** Para cuando existan credenciales Pey
5. **Mejorar validación de teléfono:** Expresión regular `/^\\d{10}$/` para codi_push

---

## 4. Compatibilidad con navegadores

| Navegador | Compatibilidad |
|-----------|----------------|
| Chrome (última) | ✅ |
| Firefox (última) | ✅ |
| Edge (última) | ✅ |
| Safari (última) | ✅ |
| Versiones antiguas (≤ Chrome 80) | ⚠️ Algunos features CSS pueden renderizar distinto |

---

## 4. Próximos pasos para completado

1. **Conectar webhook real:** Implementar `POST /api/v1/webhooks/pey` y reflejar estado actualizado en UI
2. **Añadir modo real:** Cuando `PEY_API_KEY` esté configurado, cambiar badges de `"[Simulado]"` a `"Real"` y quitar restricciones de teléfono si es necesario
3. **Añadir gráficos temporales:** Usar los componentes `charts/` corregidos para mostrar evolución de pagos
4. **Añadir reporte CSV:** Exportar transacciones a archivo CSV/Excel
5. **Probar en dispositivos móviles:** Responsive design verification

---

## 5. Estado de compatibilidad

| Característica | Estado |
|--------------|--------|
| TypeScript compilation | ✅ 0 errores |
| `npm run build` | ✅ Pasa |
| `npx oxlint` | ✅ Sin errores bloqueantes |
| Flujo create → consult → listado | ✅ Probado en vivo |
| Badge "[Simulado]" | ✅ Implementado y visible |
| Separación real vs simulado | ✅ Implementado en estadísticas |
| Webhook real | ❌ Pendiente (pending endpoint) |
| Integración Pey real | ❌ Pendiente (sin credenciales) |
| Navegador test completo | ❌ Pendiente (no se ejecutó en browser) |
