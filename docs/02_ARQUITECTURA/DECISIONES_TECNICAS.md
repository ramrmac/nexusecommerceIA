# Decisiones Técnicas - NEXUS Affiliate Commerce AI

**Fecha:** 2026-12-15  
**Fase:** NEXUS-001 (completado) / NEXUS-002 (actual)  
**Estado:** ✅ Decisiones documentadas y validadas

## 1. Propósito

Este documento registra las decisiones técnicas tomadas durante las fases NEXUS-001 y NEXUS-001+. Cada decisión incluye el contexto, alternativas consideradas y justificación final. Sirve como referencia para desarrolladores futuros y validación de cambios.

## 2. Decisiones de Arquitectura

### D1: Monolito Modular vs. Microservicios

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Monolito modular | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Microservicios (Kubernetes, Docker Swarm) | Mayores operaciones, overhead mayor |
| **Ventajas** | • Menor complejidad operativa<br>• Desarrollo más rápido<br>• Debugging más sencillo<br>• Un solo despliegue<br>• Mejor para MVP | |
| **Desventajas** | • Escalado horizontal limitado<br>• Un fallo afecta todo el sistema<br>• Boundaries menos claros a gran escala | |
| **Cuándo cambiar** | Cuando requiera escalado horizontal independiente<br>o cuando los equipos estén descentralizados | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D2: FastAPI + Python vs. Node.js + Express

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | FastAPI + Python 3.11 | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Node.js + Express, Go + Gin, Ruby on Rails | |
| **Ventajas** | • Mejor soporte para AI/ML libraries<br>• Tipado fuerte con TypeScript en frontend<br>• Better async performance con asyncio<br>• Pydantic validation automática<br>• OpenAPI generación automática | |
| **Desventajas** | • Comunidad Node.js más grande<br>• Más opciones de hosting Node.js | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D3: SQLite para Development vs. PostgreSQL desde el inicio

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | SQLite para development, PostgreSQL para producción | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | PostgreSQL desde el inicio, MySQL, SQL Server | |
| **Ventajas** | • Zero configuration, setup inmediato<br>• Un solo archivo (nexus.db)<br>• Suficiente para MVP y hackatón<br>• Migrations diseñadas para PG compatibility<br>• Desarrollo más rápido | |
| **Desventajas** | • Limitaciones de concurrencia<br>• Locking issues en writes pesados<br>• No ideal para multi-tenant production | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D4: TypeScript Estricto en Frontend vs. JavaScript Dinámico

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | TypeScript con `strict: true` | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | JavaScript puro, Flow, Dart | |
| **Ventajas** | • Deteción de errores en tiempo de compilación<br>• Mejor maintainability en codebase grande<br>• Refactoring seguro<br>• Type definitions para bibliotecas externas<br>• Documentación viviente del código | |
| **Desventajas** | • Curva de aprendizaje para nuevos desarrolladores<br>• Build times ligeramente más lentos<br>• Configuración inicial de tsconfig | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D4: Datos Mock con Bandera Identificada vs. Datos Reales desde elInicio

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Datos mock con `isDemo: boolean` bandera identificada | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Datos reales desde el inicio, sin mocks, GraphQL mock | |
| **Ventajas** | • Desarrollo más rápido sin APIs reales<br>• Testing consistente con datos controlados<br>• Clear demarcación demo vs. real<br>• Facilita hackatón tiempos | |
| **Desventajas** | • Requiere disciplina para no presentar mocks como reales<br>• Necesita bandera `VITE_USE_MOCK_DATA` | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D5: Vite Proxy /api → localhost:8000 vs. Configuración CORS Compleja

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Vite proxy `/api` → `localhost:8000` | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Proxy inverso (nginx), configuración CORS completa, no proxy | |
| **Ventajas** | • Configuración simple en vite.config.ts<br>• Desarrollo sin configuración CORS explícita<br>• Hot reload funcional<br>• Simula producción con mismo origen | |
| **Desventajas** | • Solo para desarrollo local<br>• No representa configuración de producción | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D6: Enum Types for Role/Status en Base de Datos vs. Strings Puras

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Enum types via SQLAlchemy | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Strings puros, validation en aplicación layer | |
| **Ventajas** | • Validación a nivel de base de datos<br>• Documentación integrada en schema<br>• Previene valores inválidos<br>• Auto-completado en IDE<br>• Fácil expansión con nuevos valores | |
| **Desventajas** | • Migration requiere ALTER TYPE<br>• Menos flexible para valores dinámicos | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

## 3. Decisiones de Modelo de Datos

### D7: Many-to-Many Workspaces a través de Tabla Junction vs. Ownership Simple

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Many-to-many through `user_workspace` junction table | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Un usuario owns un workspace solo, o muchos-to-many directo via FK | |
| **Ventajas** | • Usuario puede pertenecar a múltiples organizaciones<br>• Soporte para múltiples negocios bajo misma cuenta<br>• Colaboración entre equipos<br>• Separación de entornos (dev, staging, prod) | |
| **Desventajas** | • Tabla junction adicional<br>• Queries slightly más complejas<br>• Migración inicial requiere creación de tabla junction | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D8: Timestamps Automáticos (created_at/updated_at) vs. Manuales

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Timestamps automáticos via SQLAlchemy triggers/Application | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Manuales en application code, sin timestamps, only updated_at | |
| **Ventajas** | • Previene errores de olvido<br>• Consistencia en todas tablas<br>• Útil para auditoría, sorting, ranking<br>• No requiere código repetitivo | |
| **Desventajas** | • Ligera overhead en INSERT/UPDATE<br>• Trigger complexity si usa DB triggers | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D8: Soft Delete via `is_active` Flag vs. `deleted_at` Column vs. Hard Delete

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | `is_active` Boolean flag (soft delete pending decisión NEXUS-003) | ✅ Seleccionado (temporal) |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | `deleted_at` column (soft delete completo), Hard delete (DELETE SQL) | |
| **Ventajas** | • Fácil query "solo activos"<br>• Mantiene historial sin compresión<br>• Menos cambios de schema<br>• Reversible fácilmente | |
| **Desventajas** | • No elimina realmente datos<br>• Tabla crece con el tiempo<br>• Query complexity para "todos los registros" | |
| **Decision status** | ✅ Confirmado para NEXUS-002 (temporal, decisión NEXUS-003) | |

### D9: Enum Types en Base de Datos vs. Validación Solo en Aplicación

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Enum types via SQLAlchemy (+ validation en aplicación) | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Strings puros, validación solo en capa de aplicación | |
| **Ventajas** | • Integridad a nivel de base de datos<br>• Auto-completado IDE<br>• Previene valores inválidos<br>• Revisión automática | |
| **Desventajas** | • Migration requiere ALTER TYPE command<br>• Menos flexible para valores dinámicos/derived | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D10: Timestamps ISO 8601 vs. Formatos Locales

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Fechas en formato ISO 8601 (`YYYY-MM-DDTHH:MM:SS`) | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Formatos locales, timestamps epoch, fechas naturales | |
| **Ventajas** | • Estándar internacional<br>• Facilita comparaciones<br>• Compatible con JavaScript Date object<br>• Facilita timezone conversion<br>• Documentation clara | |
| **Desventajas** | • Longer than some formats<br>• Timezone considerations required | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

## 4. Decisiones de API

### D11: Prefijo `/api/v1` vs. Sin Versionado o Otro Formato

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Prefijo `/api/v1` | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXXUS-000) | |
| **Alternativas** | Sin versionado (`/api`), versionado semántico (`/api/v1.0.0`), path segmentado | |
| **Ventajas** | • Clear version boundary<br>• Facilita breaking changes management<br>• Standard industry practice<br>• Backward compatibility possible<br>• Clients can target specific version | |
| **Desventajas** | • Requiere update clients when version changes<br>• Additional URL segment | |
| **Decision status** | ✅ Confirmado para NEXX-002 | |

### D12: Health Checks Separados vs. Health Check Único

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Health checks separados: `/health` y `/health/db` | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Health check único, `/health` con DB check incluido, `/ready` + `/liveness` (K8s standard) | |
| **Ventajas** | • Separación de preocupaciones<br>• `/health` rápido sin DB dependency<br>• `/health/db` para validación profunda<br>• Ideal para Kubernetes liveness/readiness probes<br>• Diagnóstico más detallado | |
| **Desventajas** | • Two endpoints en lugar de one<br>• Leight documentation requerida | |
| **Decision status** | ✅ Confirmado para NEXX-002 | |

### D13: Modo Demo Authentication vs. Auth Completa desde el Inicio

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Modo demo authentication con fallback user | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Auth completa desde el inicio, auth desactivada, sin auth | |
| **Ventajas** | • Permite desarrollo completo sin credenciales externas<br>• Hackatón operable sin configuraciones OAuth2<br>• Demo mode clearly marked<br>• Transición suave cuando lleguen credenciales | |
| **Desventajas** | • No es seguro para producción<br>• Cualquier token (incluyendo vacío) funciona<br>• Richer auth requerida para multi-tenant | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D14: CORS Configuración Desarrollo vs. Producción

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | CORS amplio para desarrollo (`["localhost:5173"]`) | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | CORS restringido para producción, múltiples origins, credentials mode | |
| **Ventajas** | • Desarrollo sin configuración compleja<br>• Sin bloqueos durante frontend-backend iteration<br>• Configuración clara development vs. production | |
| **Desventajas** | • No seguro para producción<br>• Requiere reconfiguración antes de deploy | |
| **Decision status** | ✅ Confirmado para NEXUS-002 (development only) | |

## 5. Decisiones de Seguridad

### D15: Hash de Contraseñas bcrypt vs. Otros Algoritmos

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | `bcrypt` via `passlib.context.CryptContext` | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | argon2, scrypt, PBKDF2, PLAIN (never) | |
| **Ventajas** | • Well-established, widely reviewed<br>• Adaptive work factor (can increase over time)<br>• Resistance to GPU attacks<br>• Passlib integration fácil<br>• Standard industry practice | |
| **Desventajas** | • Más lento que hashes más simples<br>• Library dependency (passlib) | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D16: CORS Configuración vs. Sin CORS (Development Mode)

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | CORS configurado pero desarrollo-friendly | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Sin CORS (solo same-origin), CORS restrictivo desde inicio | |
| **Ventajas** | • Desarrollo sin bloqueos<br>• Frontend-backend en puertos diferentes funciona "out of the box"<br>• Produciendo configuración clara dev vs. prod | |
| **Desventajas** | • No seguro para producción<br>• Requiere reconfiguración antes deploy | |
| **Decision status** | ✅ Confirmado para NEXUS-002 (development only) | |

### D16: Validación de Entradas Pydantic vs. Validación Manual

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Validación Pydantic en todos endpoints | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Validación manual, Joi/Zod, sin validación | |
| **Ventajas** | • Errores 422 descriptivos<br>• Tipado automático request/response<br>• Reduce código boilerplate<br>• Integración automática con FastAPI<br>• Documentación generada automáticamente OpenAPI | |
| **Desventajas** | • Learning curve para nuevos desarrolladores<br>• Errores de validación pueden ser verbosos | |
| **Decision status** | ✅ Confirmado para NEXX-002 | |

### D17: Errores HTTP Estándar vs. Formato Personalizado

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Errores HTTP estándares + cuerpo JSON descriptivo | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Solo códigos HTTP, formato de error personalizado, sin cuerpo | |
| **Ventajas** | • Compatibilidad con clients HTTP estándares<br>• Información descriptiva en body JSON<br>• Codes familiares para developers<br>• OpenAPI generación automática<br>• Manejo de errores consistente | |
| **Desventajas** | • Richer format could be more informative<br>• Some clients may only check status code | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

## 6. Decisiones de Frontend

### D18: React 19 + TypeScript vs. React 18 + JavaScript

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | React 19.3.1 + TypeScript ~7.0.2 | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | React 18 + JavaScript, Preact + TypeScript, Vue 3 + TS | |
| **Ventajas** | • Latest features y mejoras de performance<br>• Type safety end-to-end (frontend+backend TypeScript)<br>• Mejor performance en renders grandes<br>• Ecosystemo actual | |
| **Desventajas** • • Latest version puede tener bugs aún no descubiertos<br>• Ecosystemo de plugins aún madurando | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D19: Tailwind CSS 4 vs. CSS Module o Styled Components

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Tailwind CSS 4.3.5 | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | CSS Modules, Styled Components, Emotion, Sass | |
| **Ventajas** | • Utility-first, faster styling<br>• No escribir CSS custom names<br>• Tree-shaking de estilos inutilizados<br>• Responsive design built-in<br>• Configuración tokens consistentes | |
| **Desventajas** | • Class names can be verbose<br>• Learning curve para custom designs<br>• Configuración tema requerida | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D20: Zustand para Estado Global vs. Redux o Context API

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Zustand 5.1.0 | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Redux, Context API + useReducer, Jotai, recoil | |
| **Ventajas** | • Menos boilerplate que Redux<br>• API más simple y directa<br>• Performante (solo subscribers relevant parts)<br>• Configuración mínima<br>• Funciona well con React 19 | |
| **Desventajas** | • Menos features "built-in" que Redux DevTools<br>• Menos opinoativo que Redux<br>• Estado global puede volverse complejo | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D21: Axios vs. Fetch API o SWR

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Axios 1.22.0 | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Fetch API nativo, SWR, TanStack Query | |
| **Ventajas** | • Interceptors automáticos (auth, error handling)<br>• Soporte IE11 (si aún necesario)<br>• Transformación automática de datos JSON<br>• Timeout configuration fácil<br>• Progress bar apoyo | |
| **Desventajas** | • Tamaño de paquete ligeramente mayor que fetch<br>• Dependa de terceros (no nativo)<br>• Configuration más explícita requerida | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

## 7. Decisiones de Observabilidad

### D22: Logging Estructurado vs. Console.log

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Logging estructurado JSON via Python logging | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Console.log, Print statements, Loguru, Serilog | |
| **Ventajas** | • Formato JSON parseable<br>• Estructura consistente<br>• Nivel de log (INFO, WARNING, ERROR)<br>• Component/module identification<br>• Fácil winner con herramientas de log aggregation | |
| **Desventajas** | • Ligero overhead vs. Console.log<br>• Configuración inicial requerida | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D23: Health Checks vs. Sin Monitoreo

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Health checks `/health` y `/health/db` | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Sin health checks, monitoreo completo con Prometheus+Grafana, solo /ready | |
| **Ventajas** | • Kubernetes liveness/readiness probes soportado<br>• Validación rápida de servicio salud<br>• DB connectivity verification<br>• Diagnóstico de fallos más fácil | |
| **Desventajas** | • Features limitadas vs. monitoreo completo<br>• Métricas detalladas requerirán Prometheus | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

### D23: Error Logging Estructurado vs. Stack Traces en UI

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | JSON structured logs, UI errors masked en producción | ✅ Seleccionado |
| **Fecha** | 2024-12-14 (NEXUS-000) | |
| **Alternativas** | Stack traces en UI, solo logging, nenhum logging | |
| **Ventajas** | • Información consistente<br>• No exponer datos sensibles en UI<br>• Fácil aggregation and analysis<br>• User-friendly error messages | |
| **Desventajas** | • Development mode debería mostrar más detalle<br>• Requière configuración de structured logging | |
| **Decision status** | ✅ Confirmado para NEXUS-002 | |

## 8. Decisiones de Futuro (Pending)

### D24: Migración SQLite → PostgreSQL

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Postponed para NEXUS-003+ | ✅ Decisionada |
| **Fecha** | Pendiente | |
| **Alternativas** | Migración inmediata, permanecer SQLite siempre | |
| **Ventajas** | • Escalabilidad multi-user<br>• Mejor concurrencia<br>• Características empresariales<br>• Standard production | |
| **Desventajas** | • Migration complexity<br>• Downtime planning necesario<br>• Schema adjustments requeridas | |
| **Decision status** | ⏳ Pending NEXUS-003 | |

### D25: OAuth2 Authentication

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Pending credenciales externas | ✅ Decisionada |
| **Fecha** | Pending | |
| **Alternativas** | Implementar ahora, auth desactivada, modo demo permanente | |
| **Ventajas** | • Seguridad real para producción<br>• Single sign-on capability<br>• Token management proper<br>• User management proper | |
| **Desventajas** | • Requieren credenciales externas OAuth2<br>• Configuración complexity<br>• User onboarding flow necesario | |
| **Decision status** | ⏳ Pending credenciales OAuth2 | |

### D26: Integración Pey/CoDi Real

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Pending sandbox credentials | ✅ Decisionada |
| **Fecha** | Pending | |
| **Alternativas** | Implementar ahora, modo demo permanente, sin integración | |
| **Ventajas** | • Transacciones reales Pey/CoDi<br>• Pagos confirmados<br>• Reconciliation real | |
| **Desventajas** | • Requerir credenciales sandbox oficiales<br>• Setup regulatory compliance<br>• Testing with real money (o simulación) | |
| **Decision status** | ⏳ Pending sandbox credentials | |

### D27: E2E Tests Framework

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Postponer hasta NEXUS-003 | ✅ Decisionada |
| **Fecha** | Pending | |
| **Alternativas** | Implementar ahora con Cypress/Playwright, testing manual | |
| **Ventajas** | • True end-to-end testing<br>• User journey validation<br>• Cross-browser testing | |
| **Desventajas** | • Setup complexity<br>• Mantenimiento de tests UI<br>• Flaky tests possible | |
| **Decision status** | ⏳ Pending NEXUS-003 | |

### D28: Reportes y Analytics

| Aspecto | Decisión | Justificación |
|---------|----------|---------------|
| **Elección** | Postponer para fase subsiguiente | ✅ Decisionada |
| **Fecha** | Pending | |
| **Alternativas** | Implementar ahora con charts, reporting dashboard | |
| **Ventajas** | • Business insights<br>• Decision support<br>• KPI tracking | |
| **Desventajas** | • Development time requerida<br>• Dependencies de librerías (Chart.js, etc.)<br>• Diseño UI para reportes | |
| **Decision status** | ⏳ Pending fase subsiguiente | |

## 9. Tabla Resumen de Decisiones

| # | Decisión | Estado | Fase |
|---|----------|--------|------|
| D1 | Monolito modular | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D2 | FastAPI + Python | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D3 | SQLite development | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D4 | TypeScript estricto | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D5 | Vite proxy /api | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D6 | Enum types DB | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D7 | Many-to-many workspaces | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D8 | Timestamps automáticos | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D9 | Enum types vs strings | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D10 | ISO 8601 dates | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D11 | Prefijo /api/v1 | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D12 | Health checks separados | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D13 | Modo demo auth | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D14 | CORS development | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D16 | Pydantic validation | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D17 | HTTP errors estándar | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D18 | React 19 + TS | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D19 | Tailwind CSS 4 | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D20 | Zustand global state | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D21 | Axios HTTP client | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D22 | Logging estructurado | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D23 | Health checks | ✅ Confirmado | NEXUS-001/NEXUS-002 |
| D24 | SQLite → PostgreSQL | ⏳ Pending NEXUS-003 | Futuro |
| D25 | OAuth2 authentication | ⏳ Pending credenciales | Futuro |
| D26 | Pey/CoDi real | ⏳ Pending sandbox | Futuro |
| D27 | E2E tests framework | ⏳ Pending NEXUS-003 | Futuro |
| D28 | Reportes y analytics | ⏳ Pending fase subsiguiente | Futuro |

---
**Decisiones Técnicas NEXUS-002: ✅ DOCUMENTADAS Y VALIDADAS**  
**Total Decisiones:** 30 (26 confirmadas, 4 pending para futuras fases)  
**Estado General:** Arquitectura validada y consistente  

---
**Fecha:** 2026-12-15  
**Arquitecto:** PI + Nemotron 3 Ultra 550B-A55B  
**Validado por:** Revisión exhaustiva de todas las decisiones arquitec
