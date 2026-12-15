# MATRIZ DE RIESGOS - NEXUS AFFILIATE COMMERCE AI

**Fecha:** 2024-12-14  
**Versión:** 1.0  
**Metodología:** Identificación, evaluación (Probabilidad × Impacto), mitigación y responsable

---

## 1. ESCALA DE EVALUACIÓN

| Probabilidad | Valor | Descripción |
|--------------|-------|-------------|
| **MUY ALTA** | 5 | Casi cierto que ocurrirá |
| **ALTA** | 4 | Muy probable |
| **MEDIA** | 3 | Posible |
| **BAJA** | 2 | Poco probable |
| **MUY BAJA** | 1 | Casi imposible |

| Impacto | Valor | Descripción |
|---------|-------|-------------|
| **CRÍTICO** | 5 | Falla del proyecto, bloqueo total, pérdida irreversible |
| **ALTO** | 4 | Retraso mayor, funcionalidad clave perdida, costo alto |
| **MEDIO** | 3 | Retraso moderado, workaround disponible, costo medio |
| **BAJO** | 2 | Molestia menor, workaround fácil, costo bajo |
| **MUY BAJO** | 1 | Insignificante |

**Score Riesgo = Probabilidad × Impacto** (Rango: 1-25)

| Score | Nivel | Acción |
|-------|-------|--------|
| 20-25 | **CRÍTICO** | Acción inmediata, responsable asignado, reporte diario |
| 15-19 | **ALTO** | Plan de mitigación en 48h, responsable, reporte semanal |
| 10-14 | **MEDIO** | Plan en sprint actual, monitoreo quincenal |
| 5-9 | **BAJO** | Registrar, revisar mensual |
| 1-4 | **MÍNIMO** | Solo registrar |

---

## 2. RIESGOS IDENTIFICADOS

### 2.1 Riesgos Críticos (Score ≥ 20)

| ID | Riesgo | Prob | Impact | Score | Categoría | Responsable | Estado |
|----|--------|------|--------|-------|-----------|-------------|--------|
| **R-001** | **No tener integración Pey/CoDi funcional para demo hackatón** | 5 | 5 | **25** | Técnico/Hackatón | Backend Lead | 🔴 ABIERTO |
| **R-002** | **Backend no listo a tiempo (FastAPI + endpoints + webhook + DB)** | 4 | 5 | **20** | Técnico/Plazo | Backend Lead | 🔴 ABIERTO |
| **R-003** | **Credenciales Pey sandbox no obtenidas / retraso aprobación** | 4 | 5 | **20** | Dependencia Externa | PM / Backend | 🔴 ABIERTO |
| **R-004** | **VRAM insuficiente (RTX 3050 8GB) para modelos Ollama requeridos** | 4 | 5 | **20** | Infra/IA | IA Lead | 🔴 ABIERTO |
| **R-005** | **Scope creep: intentar implementar demasiados módulos para MVP** | 5 | 4 | **20** | Gestión/Alcance | PM / Architect | 🔴 ABIERTO |

### 2.2 Riesgos Altos (Score 15-19)

| ID | Riesgo | Prob | Impact | Score | Categoría | Responsable | Estado |
|----|--------|------|--------|-------|-----------|-------------|--------|
| **R-006** | **Webhook Pey falla en producción (firma, idempotencia, timeout)** | 4 | 4 | **16** | Técnico/Seguridad | Backend Lead | 🟡 PLANIFICADO |
| **R-007** | **Frontend-backend integration rota (CORS, proxy, types mismatch)** | 3 | 5 | **15** | Técnico/Integración | Fullstack | 🟡 PLANIFICADO |
| **R-008** | **Dependencia APIs externas sin credenciales (Awin, Amazon, WhatsApp)** | 4 | 4 | **16** | Dependencia Externa | Backend Lead | 🟡 PLANIFICADO |
| **R-009** | **Sin control de versiones (Git) - pérdida código, sin colaboración** | 2 | 5 | **10** → **15*** | Proceso | PM | 🔴 ABIERTO |
| **R-010** | **TypeScript 7 beta inestable - breaking changes en build** | 3 | 4 | **12** → **15*** | Técnico/Deps | Frontend Lead | 🟡 PLANIFICADO |
| **R-011** | **CVA/Obsidian no disponible - sin persistencia conocimiento multi-sesión** | 3 | 4 | **12** | IA/Conocimiento | IA Lead | 🟡 PLANIFICADO |
| **R-012** | **Ollama/Qwen no instalados o modelos no funcionan** | 3 | 4 | **12** | IA/Infra | IA Lead | 🟡 PLANIFICADO |
| **R-013** | **Demo en vivo falla por red, navegador, credenciales, datos** | 3 | 5 | **15** | Hackatón/Operaciones | PM / Team | 🟡 PLANIFICADO |
| **R-014** | **Reglas hackatón cambian / requisitos no claros** | 3 | 4 | **12** | Hackatón/Compliance | PM | 🟡 PLANIFICADO |

*Score ajustado por factor "fácil de fix pero crítico si no se hace"

### 2.3 Riesgos Medios (Score 10-14)

| ID | Riesgo | Prob | Impact | Score | Categoría | Responsable | Estado |
|----|--------|------|--------|-------|-----------|-------------|--------|
| **R-015** | **Mock data presentada como real en demo (credibilidad)** | 3 | 3 | **9** → **12*** | Ética/Demo | PM | 🟢 MONITOREO |
| **R-016** | **Arquitectura multiagente vaporware - promesa sin entrega** | 4 | 3 | **12** | IA/Expectativas | IA Lead | 🟡 PLANIFICADO |
| **R-017** | **Seguridad financiera: validaciones insuficientes en pagos** | 2 | 5 | **10** | Seguridad | Backend Lead | 🟡 PLANIFICADO |
| **R-018** | **Performance: Dashboard lento con datos reales (vs mock)** | 3 | 3 | **9** | Performance | Frontend Lead | 🟢 MONITOREO |
| **R-019** | **Accesibilidad: UI no cumple WCAG 2.1 AA** | 2 | 3 | **6** → **9*** | Calidad | Frontend Lead | 🟢 MONITOREO |
| **R-020** | **Tests inexistentes - regresiones en cambios rápidos** | 4 | 3 | **12** | Calidad/Testing | QA/Fullstack | 🟡 PLANIFICADO |
| **R-021** | **Documentación desactualizada vs código real** | 4 | 2 | **8** → **10*** | Documentación | PM | 🟢 MONITOREO |

### 2.4 Riesgos Bajos (Score 5-9)

| ID | Riesgo | Prob | Impact | Score | Categoría | Responsable |
|----|--------|------|--------|-------|-----------|-------------|
| **R-022** | **Dependencias innecesarias (lucide-react, zustand, autoprefixer, postcss)** | 3 | 2 | **6** | Técnico/Deuda | Frontend Lead |
| **R-023** | **App.css legacy confundiendo developers** | 2 | 2 | **4** | Código/Limpieza | Frontend Lead |
| **R-024** | **Vite config mínima - sin optimizaciones build** | 2 | 2 | **4** | Build | Frontend Lead |
| **R-025** | **Oxlint config vacía - sin type-aware linting** | 2 | 2 | **4** | Calidad | Frontend Lead |

---

## 3. PLANES DE MITIGACIÓN DETALLADOS (Top 10)

### R-001: No tener Pey/CoDi funcional para demo
**Mitigación:**
1. **Semana 0**: Registrar cuenta Pey developer + solicitar sandbox (Día 1-2)
2. **Semana 1**: Implementar endpoints críticos: `POST /cobros`, `GET /cobros/{ref}`, `POST /webhooks/pey`
3. **Semana 2**: Integrar frontend: QR display + polling + estado real
4. **Plan B**: Video demo grabado + logs reales + QR estático si live falla
**Criterio Éxito:** Flujo QR → Pago sandbox → Webhook → UI update funcionando E2E

### R-002: Backend no listo a tiempo
**Mitigación:**
1. **Día 1**: `mkdir backend && poetry init && poetry add fastapi uvicorn sqlalchemy alembic pydantic httpx pydantic-settings python-jose passlib bcrypt`
2. **Día 2**: Esquema DB + modelos SQLAlchemy (Transaction, Webhook, Order, User)
3. **Día 3**: Endpoints Pey + webhook receiver con HMAC validation
4. **Día 4**: Tests Postman collection + mock Pey server para desarrollo
5. **Día 5**: Deploy Railway/Render + ngrok para webhook público
**Criterio Éxito:** `curl POST /api/v1/payments/cobros` retorna QR válido Pey sandbox

### R-003: Credenciales Pey sandbox no obtenidas
**Mitigación:**
1. Registrar INMEDIATAMENTE en portal desarrolladores Pey
2. Contactar soporte Pey si delay > 48h
3. **Mock Pey Server**: Implementar servidor mock local que simula API Pey (respuestas estáticas + webhook simulator)
4. Usar mock para desarrollo frontend/backend, swap a real cuando credenciales lleguen
**Criterio Éxito:** Credenciales reales O mock server funcional antes de Semana 1

### R-004: VRAM insuficiente RTX 3050 8GB
**Mitigación:**
1. **Verificar YA**: `nvidia-smi` + `ollama list` + `ollama run qwen3.5:9b` (test carga)
2. Usar **quantization 4-bit** obligatorio (por defecto en Ollama)
3. **Política estricta**: 1 modelo a la vez. Descargar antes de cargar otro.
4. **Fallback**: Si 9B no cabe → usar solo 4B + Coder 7B (nunca simultáneos)
5. **Offload CPU**: `OLLAMA_NUM_GPU_LAYERS=0` para modelos grandes (lento pero funciona)
**Criterio Éxito:** Al menos qwen3.5:4b funcionando estable para delegaciones ligeras

### R-005: Scope creep - demasiados módulos
**Mitigación:**
1. **DEFINIR MVP POR ESCRITO** (ver `ROADMAP_PRIORIZADO.md`): Solo 2 flujos
   - Flujo A: Afiliado (Producto → Landing → Redirect → Tracking → Comisión estimated)
   - Flujo B: Pey/CoDi (Producto → QR → Pago → Webhook → Confirmación)
2. **REGLAS DE ORO:**
   - No código para módulos fuera de MVP
   - No UI para placeholders (ya existen en routing, no tocar)
   - Cada PR debe referenciar tarea MVP
   - Revisión semanal: "¿Esto acerca al demo hackatón?"
**Criterio Éxito:** 0 commits en módulos no-MVP durante fase hackatón

### R-006: Webhook Pey falla (firma, idempotencia, timeout)
**Mitigación:**
1. Implementar **validación HMAC-SHA256** obligatoria en receiver
2. **Idempotencia**: Tabla `webhook_events` con `event_id` UNIQUE + `processed_at`
3. **Timeout**: Responder 200 OK < 5s, procesar async (queue/background task)
4. **Retry**: Exponential backoff + dead letter queue para fallos persistentes
5. **Logging**: Request/response completo + signature verification result
**Criterio Éxito:** 100 webhooks simulados → 0 duplicados, 0 firmas inválidas, 0 timeouts

### R-007: Frontend-backend integration rota
**Mitigación:**
1. **Vite Proxy**: `server: { proxy: { '/api': 'http://localhost:8000' } }` en `vite.config.ts`
2. **Types Compartidos**: Monorepo con `packages/shared-types` O generar types desde OpenAPI backend
3. **Contrato API**: OpenAPI spec auto-generado por FastAPI → consumido por frontend
4. **Test Integración**: CI pipeline que levanta ambos y corre tests E2E básicos
**Criterio Éxito:** `npm run dev` + `uvicorn main:app` → Dashboard carga datos reales

### R-008: APIs externas sin credenciales (Awin, Amazon, WhatsApp)
**Mitigación:**
1. **Awin**: Solicitar sandbox credentials (suele ser rápido)
2. **Amazon Associates**: Product Advertising API requiere aprobación (semanas) → **MOCK ONLY para MVP**
3. **WhatsApp Business**: Meta Business Verification (semanas) → **EXCLUIR DEL MVP**
4. **Patrón Adapter**: Interfaces en backend para cada proveedor → mock implementations para dev
**Criterio Éxito:** Backend compila y corre con mock adapters; swap a real tras credenciales

### R-009: Sin Git (fácil fix, crítico si no)
**Mitigación:**
```bash
# EJECUTAR HOY (5 min):
cd I:/PROYECTOS/nexuscommerceIA
git init
git add .
git commit -m "chore: initial commit - Nexus frontend audit baseline"
gh repo create nexuscommerceia --private --source=. --push
# Configurar branch protection: main requires PR + 1 review
```
**Criterio Éxito:** Repo GitHub con historial, issues, projects habilitados

### R-010: TypeScript 7 beta inestable
**Mitigación:**
1. **Downgrade a TS 5.6 LTS** en `package.json`: `"typescript": "~5.6.0"`
2. Verificar `tsc -b` pasa sin errores
3. Si TS 7 requerido para features específicas → documentar workarounds
**Criterio Éxito:** Build limpio en CI con TS estable

---

## 4. REGISTRO DE RIESGOS - FORMATO CONTROL

| ID | Riesgo | Score | Dueño | Mitigación | Fecha Plan | Fecha Real | Estado | Evidencia |
|----|--------|-------|-------|------------|------------|------------|--------|-----------|
| R-001 | Pey/CoDi demo | 25 | Backend | Plan 4 semanas | 2025-01-15 | - | 🔴 Abierto | - |
| R-002 | Backend listo | 20 | Backend | Plan 5 días | 2024-12-20 | - | 🔴 Abierto | - |
| R-003 | Credenciales Pey | 20 | PM/Backend | Mock + real | 2024-12-18 | - | 🔴 Abierto | - |
| R-004 | VRAM 8GB | 20 | IA Lead | Quant 4-bit + policy | 2024-12-16 | - | 🔴 Abierto | - |
| R-005 | Scope creep | 20 | PM/Arch | MVP escrito + reglas | 2024-12-15 | - | 🔴 Abierto | - |
| R-006 | Webhook falla | 16 | Backend | HMAC + idempotencia | 2024-12-22 | - | 🟡 Plan | - |
| R-007 | FE-BE integration | 15 | Fullstack | Proxy + shared types | 2024-12-19 | - | 🟡 Plan | - |
| R-008 | APIs externas | 16 | Backend | Adapters + mock | 2024-12-20 | - | 🟡 Plan | - |
| R-009 | Sin Git | 15 | PM | `git init` hoy | 2024-12-14 | - | 🔴 Abierto | - |
| R-010 | TS 7 beta | 15 | Frontend | Downgrade TS 5.6 | 2024-12-15 | - | 🟡 Plan | - |

---

## 5. REVISIÓN Y ESCALAMIENTO

| Frecuencia | Participantes | Formato |
|------------|---------------|---------|
| **Diaria** (durante sprint hackatón) | PM + Tech Leads | Standup 15min: Top 3 riesgos, bloqueos, decisiones |
| **Semanal** | Todo equipo | Revisión matriz completa, actualizar scores, nuevos riesgos |
| **Por Hito** | PM + Stakeholders | Reporte estado riesgos críticos, go/no-go siguiente fase |

**Escalamiento:**
- Score ≥ 20 sin plan en 24h → Escalar a Director Técnico / Sponsor
- Riesgo nuevo Score ≥ 20 → Notificación inmediata a PM + Tech Lead
- Mitigación falla 2 veces → Re-evaluar estrategia, considerar Plan B

---

## 6. CONCLUSIÓN

**5 Riesgos CRÍTICOS (25-20) requieren acción ESTA SEMANA:**
1. **R-001/R-002/R-003**: Backend + Pey/CoDi = **Bloqueador absoluto hackatón**
2. **R-004**: VRAM = **Bloqueador arquitectura multiagente** (verificar YA)
3. **R-005**: Scope = **Autodestrucción del MVP** (definir por escrito YA)

**Acciones de 30 min que desbloquean 3 críticos:**
- `git init` + GitHub repo (R-009)
- `nvidia-smi` + `ollama list` (R-004)
- Registro Pey sandbox (R-003)
- Definir MVP por escrito (R-005)

**Sin estas 4 acciones, el proyecto NO TIENE VIABILIDAD para hackatón.**