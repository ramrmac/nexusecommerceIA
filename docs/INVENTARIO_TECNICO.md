# INVENTARIO TÉCNICO - STACK Y CONFIGURACIONES

**Fecha:** 2024-12-14  
**Versión:** 1.0  
**Fuente:** Inspección directa de archivos de configuración y package.json

---

## 1. STACK TECNOLÓGICO CONFIRMADO

### 1.1 Frontend (Verificado en package.json y código)

| Tecnología | Versión | Uso Real | Archivos Clave |
|------------|---------|----------|----------------|
| **React** | 19.3.1 | ✅ Core framework | `main.tsx`, `App.tsx`, all pages |
| **TypeScript** | ~7.0.2 (beta) | ✅ Tipado estricto | `tsconfig*.json`, all `.ts/.tsx` |
| **Vite** | 8.4.3 | ✅ Build/dev server | `vite.config.ts`, `index.html` |
| **Tailwind CSS** | 4.3.5 | ✅ Design system completo | `src/index.css` (@import tailwindcss) |
| **React Router** | 7.18.7 | ✅ SPA routing | `App.tsx`, `MainLayout.tsx` |
| **Zustand** | 5.1.0 | ⚠️ Instalado, **no usado** | `package.json` only |
| **Recharts** | 3.11.3 | ✅ Gráficas dashboard/market | `src/components/charts/index.tsx` |
| **Axios** | 1.22.0 | ✅ HTTP client | `src/services/apiClient.ts` |
| **date-fns** | 4.4.0 | ✅ Manipulación fechas | `mockData.ts`, `formatters.ts` |
| **clsx** | 2.1.1 | ✅ Classnames condicionales | Extensivo en componentes |
| **tailwind-merge** | 3.7.3 | ✅ Merge clases Tailwind | Componentes UI |
| **lucide-react** | 1.91.0 | ❌ Instalado, **no usado** | `package.json` only |
| **Material Symbols** | CDN | ✅ Iconografía | `index.html` (500+ iconos preload) |

### 1.2 Backend (Planificado, NO Implementado)

| Tecnología | Estado | Evidencia |
|------------|--------|-----------|
| **FastAPI** | 📋 Planificado | `.env.example`: `VITE_API_BASE_URL=http://localhost:8000/api/v1` |
| **Python** | 📋 Planificado | No hay archivos `.py` |
| **PostgreSQL/SQLite** | 📋 Planificado | No hay schema, migrations, ORM |
| **Alembic** | 📋 Planificado | No configurado |
| **Pydantic** | 📋 Planificado | Tipos en `src/types/index.ts` compatibles |

### 1.3 Infraestructura (Ausente)

| Componente | Estado |
|------------|--------|
| Git | ❌ No inicializado |
| GitHub/GitLab | ❌ No configurado |
| CI/CD (GitHub Actions, GitLab CI) | ❌ No configurado |
| Docker | ❌ Sin Dockerfile, docker-compose |
| Kubernetes/Helm | ❌ No |
| Terraform | ❌ No |
| Monitoring (Prometheus, Grafana, Sentry) | ❌ No |
| Logging estructurado | ❌ No |

---

## 2. CONFIGURACIONES DETALLADAS

### 2.1 TypeScript (`tsconfig.app.json`)

```json
{
  "compilerOptions": {
    "target": "ES2022",
    "useDefineForClassFields": true,
    "lib": ["ES2022", "DOM", "DOM.Iterable"],
    "module": "ESNext",
    "skipLibCheck": true,
    "moduleResolution": "bundler",
    "allowImportingTsExtensions": true,
    "resolveJsonModule": true,
    "isolatedModules": true,
    "noEmit": true,
    "jsx": "react-jsx",
    "strict": true,
    "noUnusedLocals": true,
    "noUnusedParameters": true,
    "noFallthroughCasesInSwitch": true,
    "noUncheckedSideEffectImports": true,
    "baseUrl": ".",
    "paths": { "@/*": ["src/*"] }
  },
  "include": ["src"],
  "references": [{ "path": "./tsconfig.node.json" }]
}
```

**Observaciones:**
- `strict: true` ✅
- `noUnusedLocals/Parameters: true` ✅ (estricto)
- Path aliases `@/*` → `src/*` ✅
- TypeScript 7 beta (~7.0.2) - puede romper builds

### 2.2 Vite (`vite.config.ts`)

```typescript
import react from '@vitejs/plugin-react'
import { defineConfig } from 'vite'

export default defineConfig({
  plugins: [react()],
})
```

**FALTANTE CRÍTICO:**
- ❌ Proxy `/api` → `http://localhost:8000` para desarrollo
- ❌ Configuración de build optimizada (chunk splitting, minify)
- ❌ Variables de entorno tipadas
- ❌ Plugin para tailwindcss v4 (aunque funciona con @import)

### 2.3 Tailwind CSS v4 (`src/index.css`)

**Design System Completo (350+ líneas):**

```css
@import "tailwindcss";

@theme {
  /* Colores semánticos dark-mode-only */
  --color-background: #0F131B;
  --color-surface: #0F131B;
  --color-primary: #D2BBFF;      /* Purple */
  --color-secondary: #4CD7F6;    /* Cyan */
  --color-success: #34D399;      /* Green */
  --color-warning: #FBBF24;      /* Amber */
  --color-error: #FFB4AB;        /* Red */

  /* Tipografía */
  --font-headline: "Afacad Flux";
  --font-body: "Instrument Sans";
  --font-mono: "Source Code Pro";

  /* Escalas tipográficas completas (display → label) */
  /* Espaciado (gutter-xs → page-margin) */
  /* Border radius, sombras, duraciones, easings */
}

@layer base { /* Reset, scrollbars, focus-visible */ }
@layer components { /* Surfaces, cards, buttons, badges, inputs, tables, skeletons */ }
@layer utilities { /* Animations, scrollbar-hide */ }
```

**Cobertura:** 100% de componentes usan tokens del design system. **Cero valores hardcodeados** en componentes.

### 2.4 Oxlint (`.oxlintrc.json`)

```json
{
  "$schema": "./node_modules/oxlint/configuration_schema.json",
  "rules": {}
}
```

**Estado:** Configuración vacía. **Recomendado:** Habilitar `react`, `typescript`, `oxc` plugins con type-aware.

### 2.5 Variables de Entorno

| Variable | Valor Actual | Descripción | Requerida Backend |
|----------|--------------|-------------|-------------------|
| `VITE_API_BASE_URL` | `http://localhost:8000/api/v1` | Base URL API | Sí |
| `VITE_USE_MOCK_DATA` | `true` | **Modo mock ACTIVO** | No (dev only) |
| `VITE_ENABLE_ANALYTICS` | `true` | Feature flag | No |
| `VITE_ENABLE_CHAT` | `true` | Feature flag | No |
| `VITE_ENABLE_PAYMENTS` | `true` | Feature flag | No |

**Credenciales (solo backend, .env.example):**
- `PEY_API_KEY`, `CODI_API_KEY`, `WHATSAPP_API_TOKEN`
- `AWIN_API_TOKEN`, `AMAZON_ASSOCIATES_TAG`, `OPENAI_API_KEY`

---

## 3. ARQUITECTURA DE CÓDIGO

### 3.1 Patrones Implementados

| Patrón | Implementación | Archivos |
|--------|----------------|----------|
| **Feature-based routing** | Rutas agrupadas por dominio en App.tsx | `App.tsx` |
| **Layout wrapper** | MainLayout con Outlet para páginas | `MainLayout.tsx` |
| **Barrel exports** | index.ts en cada carpeta | `services/`, `hooks/`, `components/ui/`, `components/charts/` |
| **Type-first development** | Types exhaustivos antes que implementación | `types/index.ts` |
| **Mock-driven development** | mockData.ts completo para UI development | `mockData.ts`, `apiClient.ts` |
| **Compound components** | DataTable, DetailDrawer, StatusBadge variants | `components/ui/` |
| **Custom hooks** | 10 hooks reutilizables | `hooks/index.ts` |
| **Design tokens** | CSS variables @theme Tailwind v4 | `index.css` |

### 3.2 Flujo de Datos (Actual - Mock)

```
User Interaction
      ↓
React Component (Page)
      ↓
Custom Hook (useAsync, useDebounce, etc.)
      ↓
mockData.ts (sync functions returning typed data)
      ↓
Component State → Re-render
```

### 3.3 Flujo de Datos (Objetivo - Real)

```
User Interaction
      ↓
React Component
      ↓
Custom Hook (useAsync → apiClient)
      ↓
apiClient (Axios + interceptors)
      ↓
HTTP Request → FastAPI Backend
      ↓
Backend: Service → Repository → Database
      ↓
Response → apiClient → Hook → Component State
```

---

## 4. DEPENDENCIAS - ANÁLISIS DE NECESIDAD

### 4.1 Imprescindibles (Confirmado uso)
| Paquete | Uso | Reemplazable? |
|---------|-----|---------------|
| react/react-dom | Core | No |
| react-router-dom | Routing | No (wouter, tanstack router alternativas) |
| typescript | Types | No |
| vite | Build | No |
| tailwindcss | Styling | No |
| axios | HTTP | Sí (fetch nativo + wrapper) |
| recharts | Charts | Sí (chart.js, visx, uPlot) |
| date-fns | Dates | Sí (dayjs, temporal API) |
| clsx + tailwind-merge | Classes | Sí (cn helper nativo) |

### 4.2 Eliminables / Sustituibles
| Paquete | Razón | Acción |
|---------|-------|--------|
| lucide-react | No usado (Material Symbols CDN) | **Eliminar** |
| zustand | No usado (ningún store) | **Eliminar** o implementar |
| autoprefixer | Tailwind v4 no lo necesita | **Eliminar** |
| postcss | Tailwind v4 no lo necesita | **Eliminar" |
| @types/react-router-dom | Incluido en react-router-dom v7 | **Eliminar** |

### 4.3 Faltantes para MVP
| Paquete | Propósito | Prioridad |
|---------|-----------|-----------|
| `@tanstack/react-query` | Server state, caching, mutations | **CRÍTICO** |
| `react-hook-form` + `@hookform/resolvers` | Formularios validados | **ALTA** |
| `zod` | Validación esquemas (compatible tipos TS) | **ALTA** |
| `sonner` o `react-hot-toast` | Notificaciones toast | **MEDIA** |
| `msw` (Mock Service Worker) | Mocking API realista para tests | **MEDIA** |
| `vitest` + `@testing-library/react` | Unit/integration tests | **ALTA** |
| `playwright` | E2E tests | **MEDIA** |

---

## 5. COMPATIBILIDAD Y REQUISITOS DE ENTORNO

### 5.1 Navegadores Objetivo
- Chrome/Edge 120+ (ES2022, CSS variables, :has())
- Firefox 120+
- Safari 17+
- **No IE11** (React 19 lo requiere)

### 5.2 Node.js
- **Requerido:** Node 20+ (Vite 8, TypeScript 7)
- **Actual:** Verificar con `node --version`

### 5.3 Hardware Mínimo Desarrollo
- RAM: 8 GB (16 GB recomendado para Ollama paralelo)
- CPU: 4 cores (i5-12400F OK)
- GPU: RTX 3050 8GB (para modelos locales)
- Disco: 5 GB libre

---

## 6. SCRIPTS DISPONIBLES (package.json)

```json
{
  "dev": "vite",                    // Dev server HMR
  "build": "tsc -b && vite build",  // Type-check + production build
  "lint": "oxlint",                 // Linting (config vacío)
  "preview": "vite preview"         // Preview build local
}
```

**Faltantes:**
- `test`, `test:watch`, `test:coverage`
- `typecheck` (separado de build)
- `format` (prettier)
- `db:migrate`, `db:seed` (cuando haya backend)

---

## 7. CONCLUSIÓN TÉCNICA

| Aspecto | Puntuación | Comentario |
|---------|------------|------------|
| **Arquitectura Frontend** | 9/10 | Limpia, tipada, escalable, design system completo |
| **Type Safety** | 10/10 | Types exhaustivos, strict mode, sin any |
| **Component Library** | 8/10 | 12 componentes base + 3 charts, bien diseñados |
| **Mock Data Strategy** | 9/10 | Realista, tipada, cubre 3 dominios principales |
| **API Client** | 7/10 | Bien estructurado pero bloqueado en mock mode |
| **Build Config** | 4/10 | Vite config mínima, falta proxy, optimizaciones |
| **Lint/Format** | 3/10 | Oxlint vacío, sin prettier, sin type-aware |
| **Testing** | 0/10 | Ausente completamente |
| **Backend Readiness** | 2/10 | Solo types y api client preparados, 0 implementación |
| **DevOps** | 0/10 | Sin git, CI/CD, Docker, monitoring |

**Veredicto:** **Frontend production-ready en arquitectura y código. Backend e infraestructura en 0%.**