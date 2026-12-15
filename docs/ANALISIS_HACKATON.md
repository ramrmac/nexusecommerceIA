# ANÁLISIS DE REQUISITOS HACKATÓN MÉXICO 2026

**Fecha:** 2024-12-14  
**Estado:** PRELIMINAR - Requiere verificación contra bases oficiales  
**Fuentes:** Reglas oficiales Hackatón México 2026 (pendiente consulta), bases de hackatones 2024 como referencia

---

## 1. REQUISITOS OFICIALES - VERIFICACIÓN PENDIENTE

> **ACCIÓN REQUERIDA**: Consultar sitio oficial hackatonmexico.mx o repositorio oficial para bases 2026.

### 1.1 Requisitos Obligatorios (Probables basados en 2024)

| Requisito | Descripción | Verificación | Estado Nexus |
|-----------|-------------|--------------|--------------|
| **Integración Pey/CoDi funcional** | Transacción real demostrable en demo | 🔴 PENDIENTE | ❌ NO |
| **Webhook de confirmación** | Endpoint recibiendo notificaciones reales | 🔴 PENDIENTE | ❌ NO |
| **No concentración indebida fondos** | Flujo afiliado = redirección; comercio = cuenta destino directa | 🔴 PENDIENTE | 🟡 Parcial (solo tipos) |
| **Demo en vivo** | No video pregrabado; ejecución real ante jueces | 🔴 PENDIENTE | 🟡 Solo frontend |
| **Código fuente público** | Repo GitHub/GitLab accesible | 🔴 PENDIENTE | ❌ Sin git |
| **Documentación técnica** | README, arquitectura, API docs | 🔴 PENDIENTE | 🟡 En progreso |
| **Equipo registrado** | Mínimo 2, máximo 5 integrantes | 🔴 PENDIENTE | 🔴 Desconocido |

### 1.2 Requisitos Técnicos Específicos Pey/CoDi

| Requisito | Detalle Técnico | Implementación Requerida |
|-----------|-----------------|--------------------------|
| **Sandbox Pey** | Credenciales de prueba Pey (merchant_id, api_key, secret) | Backend: configurar cliente Pey sandbox |
| **Generar QR CoDi** | Endpoint POST `/cobros` → retorna `qr_code`, `reference`, `expires_at` | Backend: integración API Banxico/Pey |
| **Webhook Pey** | POST `/webhooks/pey` con firma HMAC-SHA256, idempotencia | Backend: receiver + validación + procesamiento |
| **Estados transacción** | `pending` → `confirmed` / `failed` / `expired` / `refunded` | Backend: máquina de estados + DB |
| **Conciliación** | Match interno (orden/lead) ↔ externo (transaction_id Pey) | Backend: tabla reconciliation + UI |

### 1.3 Restricciones Financieras Críticas

| Restricción | Implicación para Nexus | Arquitectura Requerida |
|-------------|------------------------|------------------------|
| **No custodiar fondos** | Nexus nunca recibe dinero del cliente final | ❌ Nada de wallets, escrow, holding |
| **Circuito afiliado** | Cliente → Nexus (tracking) → Merchant/Red → Confirmación → Comisión | Redirect tracking link, NO payment processing |
| **Circuito comercio** | Cliente → Nexus (genera cobro) → Cuenta comercio (Pey) → Webhook → Nexus confirma | Nexus genera QR, comercio recibe directo |
| **KYC/AML** | Responsabilidad del comercio/merchant of record | Nexus no hace KYC |

---

## 2. MODELOS COMERCIALES - ARQUITECTURA DUAL

### 2.1 Circuito Afiliado (Modelo Principal Nexus)

```
┌─────────┐     ┌──────────────┐     ┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│ CLIENTE │────▶│ NEXUS (WEB)  │────▶│ ENLACE AFIL │────▶│ MERCHANT/    │────▶│ CONFIRMACIÓN│
│         │     │ Tracking ID  │     │ (Awin/Amaz) │     │ RED AFILIADA │     │ POSTBACK    │
└─────────┘     └──────────────┘     └─────────────┘     └──────────────┘     └──────┬──────┘
                                                                                       │
                                                                                       ▼
                                                                              ┌────────────────┐
                                                                              │ NEXUS REGISTRA │
                                                                              │ COMISIÓN       │
                                                                              │ (estimated)    │
                                                                              └────────────────┘
```

**Características:**
- Nexus **NO toca el dinero**
- Tracking via `subid` / `clickid` en URL afiliado
- Comisión = `estimated` hasta confirmación red (30-90 días)
- Redes: Awin, Amazon Associates, CJ, ShareASale, etc.
- **Requisito hackatón**: Demostrar tracking link generado + click simulado + postback mock

### 2.2 Circuito Comercio con Pey/CoDi (Modelo Secundario)

```
┌─────────┐     ┌──────────────┐     ┌─────────────┐     ┌──────────────┐     ┌─────────────┐
│ CLIENTE │────▶│ NEXUS (WEB)  │────▶│ GENERA QR   │────▶│ CLIENTE      │────▶│ BANCO/      │
│         │     │ Crea Orden   │     │ CODI (PEY)  │     │ ESCANEA +    │     │ APP BANCARIA│
└─────────┘     └──────────────┘     └─────────────┘     └──────────────┘     └──────┬──────┘
                                                                                       │
                                                    ┌──────────────┐                   │
                                                    │ WEBHOOK PEY  │◀──────────────────┘
                                                    │ (NEXUS BACK) │
                                                    └──────┬───────┘
                                                           │
                                                           ▼
                                                  ┌────────────────┐
                                                  │ NEXUS ACTUALIZA│
                                                  │ ORDEN: PAID    │
                                                  │ COMISIÓN: N/A  │
                                                  │ (es venta      │
                                                  │  directa)      │
                                                  └────────────────┘
```

**Características:**
- Nexus **genera cobro** pero **NO recibe fondos** (van a cuenta comercio)
- Requiere comercio con cuenta Pey/CoDi habilitada
- Comisión = margin negociado o fee plataforma
- **Requisito hackatón**: Demo real QR → Pago sandbox → Webhook → Confirmación UI

---

## 3. GAP ANALYSIS - NEXUS VS REQUISITOS HACKATÓN

| Requisito Hackatón | Estado Nexus | Gap | Esfuerzo Estimado | Prioridad |
|-------------------|--------------|-----|-------------------|-----------|
| **Repo Git público** | ❌ No git | Crear repo, commits, push | 30 min | 🔴 CRÍTICO |
| **Backend API** | ❌ No existe | FastAPI + endpoints Pey + webhook | 3-5 días | 🔴 CRÍTICO |
| **Pey Sandbox Credenciales** | ❌ No tiene | Solicitar/registrar en portal Pey | 1-2 días | 🔴 CRÍTICO |
| **Generar QR CoDi real** | ❌ Solo tipos | Backend: POST /payments/cobros | 1 día | 🔴 CRÍTICO |
| **Webhook Pey funcional** | ❌ Solo tipos | Backend: POST /webhooks/pey + HMAC | 1 día | 🔴 CRÍTICO |
| **Frontend conectado a backend** | 🟡 Mock mode | Vite proxy + apiClient real mode | 2 horas | 🔴 CRÍTICO |
| **Demo fluido end-to-end** | 🟡 Solo UI | Integrar todo + script demo | 2 días | 🔴 CRÍTICO |
| **Circuito afiliado demo** | 🟡 Mock data | Tracking link real (Awin sandbox) | 1 día | 🟡 ALTO |
| **Documentación técnica** | 🟡 En progreso | README, API docs, arquitectura | 1 día | 🟡 ALTO |
| **Seguridad (HMAC, idempotencia)** | ❌ No | Implementar en webhook receiver | 4 horas | 🔴 CRÍTICO |
| **Manejo errores/reintentos** | ❌ No | Backend: retry logic, dead letter | 4 horas | 🟡 ALTO |
| **Tests básicos** | ❌ No | Vitest + integration tests | 2 días | 🟢 MEDIO |

---

## 4. REQUISITOS DE DEMOSTRACIÓN - ESCENARIOS

### 4.1 Escenario Mínimo Viable (Debe funcionar EN VIVO)

**Opción A: Circuito Afiliado (Más fácil para demo)**
```
1. Judge ve Dashboard Nexus → "Oportunidad: Suplementos Gamers"
2. Click "Generar Campaña" → Landing page generada en segundos
3. Judge escanea QR en landing → Redirige a Amazon/Awin (sandbox)
4. Simula click → Nexus registra lead + tracking
5. Mock postback → Comisión "estimated" aparece en dashboard
6. Judge ve atribución: Campaña X → Lead Y → Comisión Z
```

**Opción B: Circuito Pey/CoDi (Más impactante técnicamente)**
```
1. Judge ve Producto en catálogo Nexus → "Auriculares Gaming $1,299 MXN"
2. Click "Comprar" → Nexus genera QR CoDi real (Pey sandbox)
3. Judge escanea QR con app bancaria sandbox → Paga
4. Webhook Pey llega a backend Nexus → Valida firma + idempotencia
5. UI se actualiza en tiempo real: "PAGADO ✅"
6. Judge ve transacción en /payments + conciliación automática
```

**Recomendación: HACER AMBOS. Opción B = requisito obligatorio. Opción A = diferenciador.**

### 4.2 Evidencias Requeridas para Jueces

| Evidencia | Formato | Verificación |
|-----------|---------|--------------|
| **Código fuente** | GitHub repo público | Clone + build + run |
| **Backend logs** | Terminal en vivo | `tail -f logs/api.log` |
| **Webhook recibido** | Postman/curl + UI | Show JSON payload + signature validation |
| **QR CoDi generado** | Imagen en pantalla | Scan con app sandbox |
| **Base de datos** | Adminer/pgAdmin | Show tables: transactions, webhooks, orders |
| **Arquitectura** | Diagrama + explicación 2 min | Whiteboard o slides |
| **Diferenciador IA** | Market Agent output real | Show niche analysis generado por IA |

---

## 5. CRONOGRAMA CRÍTICO HACKATÓN

> Asumiendo hackatón en **Enero 2026** (confirmar fecha exacta)

| Semana | Hitos | Entregables |
|--------|-------|-------------|
| **Semana 0 (AHORA)** | Git init, Backend skeleton, Pey sandbox credenciales | Repo + FastAPI running + .env configured |
| **Semana 1** | Endpoints Pey: crear cobro, webhook, consultar estado | API funcional + tests Postman |
| **Semana 2** | Frontend conectado (proxy), QR display, polling/webhook UI | Flujo CoDi completo funcionando |
| **Semana 3** | Circuito afiliado: tracking links, mock postbacks | Dual demo ready |
| **Semana 4** | Polish: Dashboard real, analytics, demo script, docs | **DEMO READY** |
| **Semana 5** | Buffer: bugs, edge cases, ensayo demo, video backup | **COMPETITION READY** |

---

## 6. CHECKLIST PRE-HACKATÓN (Definition of Done)

### Infraestructura
- [ ] Repo GitHub público con commits históricos
- [ ] Backend deployed (Railway/Render/Fly.io) o local con ngrok
- [ ] Frontend deployed (Vercel/Netlify) o local con proxy
- [ ] Base de datos (PostgreSQL/SQLite) con migraciones
- [ ] Variables de entorno seguras (no en repo)

### Pey/CoDi Integration
- [ ] Credenciales Pey sandbox obtenidas
- [ ] POST `/api/v1/payments/cobros` → retorna QR + reference
- [ ] GET `/api/v1/payments/cobros/{ref}` → estado actual
- [ ] POST `/api/v1/webhooks/pey` → valida HMAC + idempotencia
- [ ] Webhook procesa: `confirmed` → actualiza orden + notifica
- [ ] Conciliación automática: transaction_id ↔ order_id

### Frontend
- [ ] `VITE_USE_MOCK_DATA=false` funcional
- [ ] Vite proxy `/api` → backend configurado
- [ ] Página `/payments` muestra QR real + polling estado
- [ ] Dashboard muestra transacciones reales (no mock)
- [ ] Manejo errores: QR expirado, pago fallado, webhook duplicado

### Demo
- [ ] Script ensayado de 3-5 minutos
- [ ] Datos de prueba realistas (productos, nichos, campañas)
- [ ] Plan B: video grabado si falla demo en vivo
- [ ] Pitch deck: problema, solución, arquitectura, tracción, ask

### Documentación
- [ ] README con: install, run, deploy, architecture
- [ ] API docs (OpenAPI/Swagger auto-generado)
- [ ] Diagrama arquitectura (Mermaid/draw.io)
- [ ] Decisiones técnicas documentadas (ADR)

---

## 7. PREGUNTAS PARA ACLARAR CON ORGANIZADORES

1. **Fecha exacta** del hackatón 2026 y deadlines de entrega
2. **Credenciales Pey sandbox**: ¿Proporcionan cuentas de prueba o cada equipo registra la suya?
3. **Redes afiliadas permitidas**: ¿Awin/Amazon sandbox disponibles? ¿Requieren aprobación previa?
4. **Demo en vivo**: ¿Infraestructura proporcionada (red, proyector) o traer propia?
5. **Evaluación**: ¿Peso de cada criterio? (Innovación % vs Técnico % vs Negocio % vs Impacto %)
6. **Equipo**: ¿Límite de integrantes? ¿Roles requeridos?
7. **IP**: ¿Quién own el código? ¿Licencia requerida?
8. **Premios**: ¿Categorías? ¿Pey/CoDi track separado?

---

## 8. CONCLUSIONES Y ACCIONES INMEDIATAS

### VERDAD INCÓMODA
**Nexus hoy tiene 0% de los requisitos técnicos obligatorios del hackatón.** El frontend es bonito pero inútil sin backend + Pey real.

### ACCIONES ESTA SEMANA (Autorización Requerida)
1. **APROBAR**: `git init` + GitHub repo + primer commit (30 min)
2. **APROBAR**: Crear backend FastAPI mínimo en `/backend` o repo separado (1 día)
3. **APROBAR**: Registrar cuenta Pey sandbox + obtener credenciales (1-2 días)
4. **APROBAR**: Implementar endpoints Pey críticos: crear cobro + webhook (2 días)
5. **APROBAR**: Conectar frontend a backend (Vite proxy + apagar mock mode) (4 horas)

### DECISIÓN ARQUITECTÓNICA CLAVE
**¿Un repo (monorepo) o dos repos (frontend/backend separados)?**
- Monorepo: Más simple deploy, shared types, atomic commits
- Separados: Despliegue independiente, equipos separados, escalabilidad
- **Recomendación**: Monorepo para hackatón (velocidad), migrar después si escala.

---

**Próximo paso**: Esperar autorización para NEXUS-001 (Implementación Backend Mínimo + Pey Sandbox).