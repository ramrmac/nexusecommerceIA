# NEXUS-CF-014 — Arquitectura de Destino: Cloudflare Workers TypeScript + Hono

**Fecha:** 2025-01-16  
**Versión:** 1.0

---

## 1. Visión General

### Objetivo
Eliminar la dependencia de `workers.asgi` y FastAPI, implementando un backend **100% nativo Cloudflare Workers** en TypeScript con Hono, manteniendo:
- Contratos de API idénticos (`/api/v1/*`)
- Frontend React + Vite sin cambios funcionales
- URL de producción: `https://nexusecommerceia.ramrmac.workers.dev`
- Datos en D1, rate limiting en KV, IA en Workers AI

### Arquitectura Target

```
┌─────────────────────────────────────────────────────────────────┐
│                    Cloudflare Edge Network                      │
│  https://nexusecommerceia.ramrmac.workers.dev                   │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│                  Cloudflare Worker (TypeScript)                 │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │  Hono App                                               │   │
│  │  ├── /api/v1/auth      → AuthModule                     │   │
│  │  ├── /api/v1/users     → UsersModule                    │   │
│  │  ├── /api/v1/workspaces→ WorkspacesModule               │   │
│  │  ├── /api/v1/products  → ProductsModule                 │   │
│  │  ├── /api/v1/market    → MarketModule                   │   │
│  │  ├── /api/v1/offers    → OffersModule                   │   │
│  │  ├── /api/v1/sales     → SalesModule                    │   │
│  │  ├── /api/v1/payments  → PaymentsModule                 │   │
│  │  ├── /api/v1/analytics → AnalyticsModule                │   │
│  │  ├── /api/v1/agents    → AgentsModule                   │   │
│  │  ├── /api/v1/conversations → ConversationsModule        │   │
│  │  ├── /api/v1/workflows → WorkflowsModule                │   │
│  │  ├── /api/v1/approvals → ApprovalsModule                │   │
│  │  ├── /api/v1/webhooks  → WebhooksModule                 │   │
│  │  ├── /api/v1/health    → HealthModule                   │   │
│  │  └── /api/v1/admin     → AdminModule                    │   │
│  └─────────────────────────────────────────────────────────┘   │
│                              │                                  │
│         ┌──────────────────┼──────────────────┐                │
│         ▼                  ▼                  ▼                │
│    ┌─────────┐       ┌───────────┐      ┌─────────┐           │
│    │   D1    │       │    KV     │      │   AI    │           │
│    │(SQLite) │       │(Rate Limit)│     │(Workers)│           │
│    └─────────┘       └───────────┘      └─────────┘           │
└─────────────────────────────────────────────────────────────────┘
                              │
                              ▼
┌─────────────────────────────────────────────────────────────────┐
│              Workers Static Assets (React/Vite)                 │
│  • SPA fallback para rutas no-API                               │
│  • Assets servidos desde edge                                   │
└─────────────────────────────────────────────────────────────────┘
```

---

## 2. Estructura de Directorios Propuesta

```
src/
├── index.ts                 # Entry point Worker
├── app.ts                   # Hono app factory
│
├── api/                     # Módulos API (rutas)
│   ├── auth.ts
│   ├── users.ts
│   ├── workspaces.ts
│   ├── products.ts
│   ├── market.ts
│   ├── offers.ts
│   ├── sales.ts
│   ├── payments.ts
│   ├── analytics.ts
│   ├── agents.ts
│   ├── conversations.ts
│   ├── workflows.ts
│   ├── approvals.ts
│   ├── webhooks.ts
│   ├── health.ts
│   └── admin.ts
│
├── middleware/
│   ├── auth.ts              # JWT validation, getCurrentUser
│   ├── permissions.ts       # Role/workspace guards
│   ├── rate-limit.ts        # KV rate limiting
│   ├── error-handler.ts     # Global error handling
│   └── cors.ts              # CORS (si necesario)
│
├── services/                # Lógica de negocio
│   ├── auth-service.ts
│   ├── user-service.ts
│   ├── workspace-service.ts
│   ├── product-service.ts
│   ├── market-service.ts
│   ├── offer-service.ts
│   ├── sales-service.ts
│   ├── payment-service.ts
│   ├── analytics-service.ts
│   ├── agent-service.ts
│   ├── conversation-service.ts
│   ├── workflow-service.ts
│   ├── approval-service.ts
│   └── webhook-service.ts
│
├── db/
│   ├── index.ts             # D1 connection, helpers
│   ├── repositories/        # Repository pattern
│   │   ├── user-repo.ts
│   │   ├── workspace-repo.ts
│   │   ├── product-repo.ts
│   │   ├── market-repo.ts
│   │   ├── offer-repo.ts
│   │   ├── sales-repo.ts
│   │   ├── payment-repo.ts
│   │   ├── analytics-repo.ts
│   │   ├── agent-repo.ts
│   │   ├── conversation-repo.ts
│   │   ├── workflow-repo.ts
│   │   ├── approval-repo.ts
│   │   └── webhook-repo.ts
│   └── schema.ts            # DDL statements, migrations
│
├── integrations/
│   ├── pey.ts               # Pey/CoDi client (mock + real)
│   └── workers-ai.ts        # Workers AI wrapper
│
├── types/
│   ├── bindings.ts          # Env bindings (D1, KV, AI, ASSETS)
│   ├── api.ts               # Request/Response types (Zod schemas)
│   ├── models.ts            # Domain models (User, Workspace, etc.)
│   └── auth.ts              # JWT payload, auth types
│
├── utils/
│   ├── crypto.ts            # JWT (Web Crypto), PBKDF2 hash
│   ├── uuid.ts              # UUID helpers (v4, parse, serialize)
│   ├── date.ts              # Date formatting (ISO 8601)
│   └── validation.ts        # Zod schemas, common validators
│
└── constants/
    ├── roles.ts             # UserRole enum
    ├── status.ts            # Status enums
    └── limits.ts            # Rate limits, pagination defaults
```

---

## 3. Bindings TypeScript (Cloudflare Workers)

### `types/bindings.ts`
```typescript
// Cloudflare Workers environment bindings
export interface Env {
  // D1 Database
  DB: D1Database;
  
  // KV Namespace for rate limiting
  RATE_LIMIT_KV: KVNamespace;
  
  // Workers AI binding
  AI: Ai;
  
  // Static Assets (frontend)
  ASSETS: Fetcher;
  
  // Environment variables
  ENVIRONMENT: string;
  DEBUG: string;
  API_V1_PREFIX: string;
  ACCESS_TOKEN_EXPIRE_MINUTES: string;
  PEY_SANDBOX: string;
  PEY_BASE_URL: string;
  PEY_API_KEY?: string;        // Secret (no en vars)
  PEY_WEBHOOK_SECRET?: string; // Secret
  JWT_SECRET: string;          // Secret
  BCRYPT_ITERATIONS?: string;
}
```

---

## 4. Esquema de Base de Datos (D1)

### Migración desde SQLAlchemy → D1 DDL

Todas las tablas usan:
- **PK:** `id BLOB PRIMARY KEY` (UUID 16 bytes)
- **FKs:** `BLOB` con `REFERENCES table(id) ON DELETE CASCADE|SET NULL`
- **Timestamps:** `TEXT NOT NULL` (ISO 8601 UTC)
- **JSON:** `TEXT DEFAULT '{}'` (JSON serializado)
- **Enums:** `TEXT` con CHECK constraints

### Tablas Core (orden de creación por FK)

```sql
-- 1. workspaces (sin FKs externas)
CREATE TABLE workspaces (
  id BLOB PRIMARY KEY,
  name TEXT NOT NULL,
  slug TEXT UNIQUE NOT NULL,
  description TEXT,
  logo_url TEXT,
  settings TEXT DEFAULT '{}',
  is_active INTEGER DEFAULT 1,
  owner_id BLOB NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE
);

-- 2. users
CREATE TABLE users (
  id BLOB PRIMARY KEY,
  email TEXT UNIQUE NOT NULL,
  hashed_password TEXT NOT NULL,
  full_name TEXT NOT NULL,
  avatar_url TEXT,
  role TEXT NOT NULL DEFAULT 'operator' CHECK (role IN ('admin','manager','operator','viewer','developer')),
  status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive','suspended','pending_verification')),
  permissions TEXT DEFAULT '[]',
  last_login TEXT,
  email_verified INTEGER DEFAULT 0,
  is_deleted INTEGER DEFAULT 0,
  deleted_at TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

-- 3. user_workspace (many-to-many)
CREATE TABLE user_workspace (
  user_id BLOB NOT NULL,
  workspace_id BLOB NOT NULL,
  PRIMARY KEY (user_id, workspace_id),
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

-- 4. api_keys
CREATE TABLE api_keys (
  id BLOB PRIMARY KEY,
  name TEXT NOT NULL,
  key_hash TEXT UNIQUE NOT NULL,
  key_prefix TEXT NOT NULL,
  scopes TEXT DEFAULT '[]',
  expires_at TEXT,
  last_used_at TEXT,
  is_active INTEGER DEFAULT 1,
  user_id BLOB NOT NULL,
  workspace_id BLOB NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

-- 5. approvals
CREATE TABLE approvals (
  id BLOB PRIMARY KEY,
  title TEXT NOT NULL,
  description TEXT,
  status TEXT DEFAULT 'pending' CHECK (status IN ('pending','approved','rejected','cancelled')),
  requester_id BLOB NOT NULL,
  approver_id BLOB,
  workspace_id BLOB NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
  FOREIGN KEY (requester_id) REFERENCES users(id) ON DELETE CASCADE,
  FOREIGN KEY (approver_id) REFERENCES users(id) ON DELETE SET NULL
);

-- 6. market_niches
CREATE TABLE market_niches (
  id BLOB PRIMARY KEY,
  name TEXT NOT NULL,
  description TEXT,
  score REAL,
  competition TEXT,
  trend TEXT,
  metadata TEXT DEFAULT '{}',
  workspace_id BLOB NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

-- 7. products (affiliate)
CREATE TABLE products (
  id BLOB PRIMARY KEY,
  name TEXT NOT NULL,
  description TEXT,
  price REAL,
  currency TEXT DEFAULT 'MXN',
  affiliate_url TEXT,
  affiliate_network TEXT,
  metadata TEXT DEFAULT '{}',
  workspace_id BLOB NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

-- 8. offers
CREATE TABLE offers (
  id BLOB PRIMARY KEY,
  name TEXT NOT NULL,
  description TEXT,
  config TEXT DEFAULT '{}',
  status TEXT DEFAULT 'draft' CHECK (status IN ('draft','active','paused','archived')),
  workspace_id BLOB NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

-- 9. audit_logs
CREATE TABLE audit_logs (
  id BLOB PRIMARY KEY,
  action TEXT NOT NULL,
  entity_type TEXT NOT NULL,
  entity_id BLOB,
  user_id BLOB,
  workspace_id BLOB NOT NULL,
  changes TEXT DEFAULT '{}',
  ip_address TEXT,
  user_agent TEXT,
  created_at TEXT NOT NULL,
  FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
  FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

-- 10. research_tasks
CREATE TABLE research_tasks (
  id BLOB PRIMARY KEY,
  query TEXT NOT NULL,
  status TEXT DEFAULT 'pending' CHECK (status IN ('pending','in_progress','completed','failed')),
  result TEXT,
  workspace_id BLOB NOT NULL,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

-- ... (resto de tablas: leads, campaigns, contacts, transactions, webhook_events, reconciliations, analytics_snapshots, reports, agents, conversations, messages, chatbots, workflows, workflow_executions)
```

### Índices Recomendados
```sql
-- Performance indexes
CREATE INDEX idx_users_email ON users(email);
CREATE INDEX idx_users_workspace ON user_workspace(workspace_id);
CREATE INDEX idx_workspaces_slug ON workspaces(slug);
CREATE INDEX idx_transactions_workspace_status ON transactions(workspace_id, status);
CREATE INDEX idx_transactions_reference ON transactions(reference);
CREATE INDEX idx_webhook_events_workspace ON webhook_events(workspace_id);
CREATE INDEX idx_analytics_snapshots_workspace_date ON analytics_snapshots(workspace_id, created_at);
CREATE INDEX idx_conversations_workspace ON conversations(workspace_id);
CREATE INDEX idx_workflows_workspace ON workflows(workspace_id);
```

---

## 5. Autenticación y Autorización

### JWT (HS256) - Web Crypto API
```typescript
// utils/crypto.ts
export class JWTHandler {
  private key: CryptoKey;
  
  constructor(private secret: string) {}
  
  async init(): Promise<void> {
    const encoder = new TextEncoder();
    const keyData = encoder.encode(this.secret);
    this.key = await crypto.subtle.importKey(
      'raw', keyData,
      { name: 'HMAC', hash: 'SHA-256' },
      false, ['sign', 'verify']
    );
  }
  
  async createToken(payload: JWTPayload, expiresIn: number): Promise<string> {
    const header = { alg: 'HS256', typ: 'JWT' };
    const now = Math.floor(Date.now() / 1000);
    const fullPayload = { ...payload, iat: now, exp: now + expiresIn };
    
    const headerB64 = base64url(JSON.stringify(header));
    const payloadB64 = base64url(JSON.stringify(fullPayload));
    const signingInput = `${headerB64}.${payloadB64}`;
    
    const signature = await crypto.subtle.sign(
      'HMAC', this.key,
      new TextEncoder().encode(signingInput)
    );
    const sigB64 = base64url(new Uint8Array(signature));
    
    return `${signingInput}.${sigB64}`;
  }
  
  async verifyToken(token: string): Promise<JWTPayload | null> {
    const [headerB64, payloadB64, sigB64] = token.split('.');
    if (!headerB64 || !payloadB64 || !sigB64) return null;
    
    const signingInput = `${headerB64}.${payloadB64}`;
    const sigBytes = base64urlToBytes(sigB64);
    
    const valid = await crypto.subtle.verify(
      'HMAC', this.key,
      sigBytes, new TextEncoder().encode(signingInput)
    );
    if (!valid) return null;
    
    const payload = JSON.parse(new TextDecoder().decode(base64urlToBytes(payloadB64)));
    if (payload.exp < Math.floor(Date.now() / 1000)) return null;
    
    return payload;
  }
}
```

### Password Hash (PBKDF2-SHA256) - Web Crypto API
```typescript
// utils/crypto.ts
export class PasswordHash {
  private iterations = 100000;
  
  async hash(password: string): Promise<string> {
    const encoder = new TextEncoder();
    const salt = crypto.getRandomValues(new Uint8Array(16));
    
    const key = await crypto.subtle.importKey(
      'raw', encoder.encode(password), 'PBKDF2', false, ['deriveBits']
    );
    
    const derived = await crypto.subtle.deriveBits(
      { name: 'PBKDF2', hash: 'SHA-256', salt, iterations: this.iterations },
      key, 256
    );
    
    return `pbkdf2_sha256$${this.iterations}$${base64(salt)}$${base64(new Uint8Array(derived))}`;
  }
  
  async verify(password: string, hash: string): Promise<boolean> {
    if (!hash.startsWith('pbkdf2_sha256$')) return false; // No bcrypt support
    
    const [, iterationsStr, saltB64, hashB64] = hash.split('$');
    const iterations = parseInt(iterationsStr);
    const salt = base64ToBytes(saltB64);
    const expectedHash = base64ToBytes(hashB64);
    
    const encoder = new TextEncoder();
    const key = await crypto.subtle.importKey(
      'raw', encoder.encode(password), 'PBKDF2', false, ['deriveBits']
    );
    
    const derived = await crypto.subtle.deriveBits(
      { name: 'PBKDF2', hash: 'SHA-256', salt, iterations },
      key, 256
    );
    
    return timingSafeEqual(new Uint8Array(derived), expectedHash);
  }
}
```

### Middleware Auth (Hono)
```typescript
// middleware/auth.ts
export const authMiddleware = createMiddleware<{ Variables: { user: User; isDemo: boolean } }>(
  async (c, next) => {
    const auth = c.req.header('Authorization');
    if (!auth?.startsWith('Bearer ')) {
      return c.json({ error: 'Unauthorized', message: 'Token requerido' }, 401);
    }
    
    const token = auth.slice(7);
    const payload = await jwtHandler.verifyToken(token);
    if (!payload) {
      return c.json({ error: 'Unauthorized', message: 'Token inválido o expirado' }, 401);
    }
    
    const isDemo = payload.is_demo === true;
    const email = payload.sub;
    
    if (isDemo && email === 'demo@nexus.local') {
      c.set('user', createDemoUser());
      c.set('isDemo', true);
      return next();
    }
    
    const user = await userRepo.findByEmail(email);
    if (!user || user.status !== 'active') {
      return c.json({ error: 'Unauthorized', message: 'Usuario no encontrado o inactivo' }, 401);
    }
    
    c.set('user', user);
    c.set('isDemo', false);
    return next();
  }
);

export const requireRole = (...roles: UserRole[]) => createMiddleware(async (c, next) => {
  const user = c.get('user');
  if (!roles.includes(user.role)) {
    return c.json({ error: 'Forbidden', message: 'Permisos insuficientes' }, 403);
  }
  return next();
});

export const requireNotDemo = createMiddleware(async (c, next) => {
  if (c.get('isDemo')) {
    return c.json({ error: 'Forbidden', message: 'Operación no permitida en modo demo' }, 403);
  }
  return next();
});

export const requireWorkspace = createMiddleware(async (c, next) => {
  const user = c.get('user');
  if (!user.workspaceId) {
    return c.json({ error: 'Bad Request', message: 'Usuario sin workspace' }, 400);
  }
  c.set('workspaceId', user.workspaceId);
  return next();
});
```

---

## 6. Rate Limiting (KV)

```typescript
// middleware/rate-limit.ts
export const rateLimit = (options: { limit: number; window: number; key?: (c: Context) => string }) => 
  createMiddleware(async (c, next) => {
    const kv = c.env.RATE_LIMIT_KV;
    const key = options.key ? options.key(c) : `ratelimit:${c.req.header('CF-Connecting-IP') || 'anon'}`;
    const now = Math.floor(Date.now() / 1000);
    const windowStart = now - options.window;
    
    const stored = await kv.get(key, 'json') as { count: number; reset: number } | null;
    
    let count = 0;
    let reset = now + options.window;
    
    if (stored && stored.reset > now) {
      count = stored.count;
      reset = stored.reset;
    }
    
    if (count >= options.limit) {
      const retryAfter = reset - now;
      return c.json(
        { error: 'Too Many Requests', message: `Rate limit exceeded. Retry in ${retryAfter}s` },
        429,
        { 'X-RateLimit-Limit': options.limit.toString(), 'X-RateLimit-Remaining': '0', 'X-RateLimit-Reset': reset.toString(), 'Retry-After': retryAfter.toString() }
      );
    }
    
    count++;
    await kv.put(key, JSON.stringify({ count, reset }), { expirationTtl: options.window });
    
    c.header('X-RateLimit-Limit', options.limit.toString());
    c.header('X-RateLimit-Remaining', (options.limit - count).toString());
    c.header('X-RateLimit-Reset', reset.toString());
    
    return next();
  });
```

---

## 7. Workers AI Integration

```typescript
// integrations/workers-ai.ts
export class WorkersAI {
  constructor(private ai: Ai) {}
  
  async generateText(model: string, prompt: string, options?: { maxTokens?: number; temperature?: number }) {
    const response = await this.ai.run(model, {
      prompt,
      max_tokens: options?.maxTokens || 1000,
      temperature: options?.temperature || 0.7,
    });
    return response.response || response.text || '';
  }
  
  async chat(model: string, messages: Array<{ role: 'system' | 'user' | 'assistant'; content: string }>) {
    const response = await this.ai.run(model, { messages });
    return response.response || response.message?.content || '';
  }
  
  async listModels(): Promise<string[]> {
    // Workers AI no expone listado directo, usar modelos conocidos
    return [
      '@cf/meta/llama-3-8b-instruct',
      '@cf/meta/llama-3.1-8b-instruct',
      '@cf/mistral/mistral-7b-instruct-v0.1',
      '@cf/google/gemma-7b-it',
    ];
  }
  
  isModelAvailable(model: string): boolean {
    const available = [
      '@cf/meta/llama-3-8b-instruct',
      '@cf/meta/llama-3.1-8b-instruct',
      '@cf/mistral/mistral-7b-instruct-v0.1',
      '@cf/google/gemma-7b-it',
    ];
    return available.includes(model);
  }
}
```

---

## 8. Pey Integration (Payments)

```typescript
// integrations/pey.ts
export interface PeyConfig {
  baseUrl: string;
  apiKey: string;
  webhookSecret: string;
  sandbox: boolean;
}

export interface PeyCobroRequest {
  amount: number;
  currency: string;
  reference: string;
  expiresInMinutes: number;
  customerEmail?: string;
  customerPhone?: string;
  customerName?: string;
}

export interface PeyCobroResponse {
  externalId: string;
  qrCodeUrl: string;
  qrCodeData: string;
  paymentUrl: string;
  expiresAt: string;
}

export class PeyClient {
  constructor(private config: PeyConfig) {}
  
  async createCobro(request: PeyCobroRequest): Promise<PeyCobroResponse> {
    if (this.config.sandbox || !this.config.apiKey) {
      return this.mockCobro(request);
    }
    
    const response = await fetch(`${this.config.baseUrl}/v1/cobros`, {
      method: 'POST',
      headers: {
        'Authorization': `Bearer ${this.config.apiKey}`,
        'Content-Type': 'application/json',
        'Idempotency-Key': request.reference,
      },
      body: JSON.stringify({
        amount: request.amount,
        currency: request.currency,
        reference: request.reference,
        expires_in_minutes: request.expiresInMinutes,
        customer_email: request.customerEmail,
        customer_phone: request.customerPhone,
        customer_name: request.customerName,
      }),
    });
    
    if (!response.ok) {
      throw new Error(`Pey API error: ${response.status}`);
    }
    
    return response.json();
  }
  
  async getCobroStatus(externalId: string): Promise<{ status: string; confirmedAt?: string }> {
    if (this.config.sandbox || !this.config.apiKey) {
      return { status: 'pending' };
    }
    
    const response = await fetch(`${this.config.baseUrl}/v1/cobros/${externalId}`, {
      headers: { 'Authorization': `Bearer ${this.config.apiKey}` },
    });
    return response.json();
  }
  
  verifyWebhook(payload: string, signature: string): boolean {
    const encoder = new TextEncoder();
    const key = await crypto.subtle.importKey(
      'raw', encoder.encode(this.config.webhookSecret),
      { name: 'HMAC', hash: 'SHA-256' }, false, ['verify']
    );
    const sigBytes = base64urlToBytes(signature);
    return crypto.subtle.verify('HMAC', key, sigBytes, encoder.encode(payload));
  }
  
  private mockCobro(request: PeyCobroRequest): PeyCobroResponse {
    return {
      externalId: `pey_mock_${crypto.randomUUID().slice(0, 12)}`,
      qrCodeUrl: `https://sandbox.pey.mx/qr/${request.reference}`,
      qrCodeData: `codi://pay?amount=${request.amount}&currency=${request.currency}&reference=${request.reference}`,
      paymentUrl: `https://sandbox.pey.mx/pay/${request.reference}`,
      expiresAt: new Date(Date.now() + request.expiresInMinutes * 60000).toISOString(),
    };
  }
}
```

---

## 9. Configuración Wrangler (TypeScript)

```toml
# wrangler.toml
name = "nexusecommerceia"
main = "src/index.ts"
compatibility_date = "2026-12-16"
compatibility_flags = ["nodejs_compat"]

# Assets (Frontend)
[assets]
directory = "dist"
binding = "ASSETS"
not_found_handling = "single-page-application"
run_worker_first = true

# Bindings
[[d1_databases]]
binding = "DB"
database_name = "nexus-db"
database_id = "6d1bbcdd-ec6a-439b-863a-dec229180aac"

[[kv_namespaces]]
binding = "RATE_LIMIT_KV"
id = "10e2c13940624328ac83b586b2fec6cc"
preview_id = "10e2c13940624328ac83b586b2fec6cc"

[ai]
binding = "AI"

# Environment variables
[vars]
ENVIRONMENT = "production"
DEBUG = "false"
API_V1_PREFIX = "/api/v1"
ACCESS_TOKEN_EXPIRE_MINUTES = "30"
PEY_SANDBOX = "true"
PEY_BASE_URL = "https://api.sandbox.pey.mx"

# Secrets (configurar via wrangler secret put)
# JWT_SECRET
# PEY_API_KEY
# PEY_WEBHOOK_SECRET
```

---

## 10. Package.json Scripts

```json
{
  "scripts": {
    "dev": "wrangler dev --port 8788",
    "build": "tsc && vite build",
    "deploy": "npm run build && wrangler deploy",
    "deploy:staging": "npm run build && wrangler deploy --env staging",
    "db:migrate": "wrangler d1 execute nexus-db --file=./migrations/0001_initial.sql",
    "db:migrate:remote": "wrangler d1 execute nexus-db --remote --file=./migrations/0001_initial.sql",
    "db:backup": "wrangler d1 backup create nexus-db",
    "test": "vitest run",
    "test:watch": "vitest",
    "typecheck": "tsc --noEmit",
    "lint": "oxlint"
  },
  "dependencies": {
    "hono": "^4.6.0",
    "zod": "^3.23.0",
    "@hono/zod-validator": "^0.4.0"
  },
  "devDependencies": {
    "@cloudflare/workers-types": "^4.2024000.0",
    "typescript": "^5.6.0",
    "vite": "^5.4.0",
    "vitest": "^2.1.0",
    "wrangler": "^3.80.0",
    "oxlint": "^0.11.0"
  }
}
```

---

## 11. Flujo de Request (Hono)

```
Request → Hono App
    │
    ├── /api/v1/* → API Router
    │       │
    │       ├── Middleware: rateLimit (KV)
    │       ├── Middleware: cors (si necesario)
    │       ├── Middleware: auth (JWT) → user en context
    │       ├── Middleware: permissions (roles, workspace)
    │       │
    │       └── Route Handlers → Services → Repositories → D1
    │
    ├── /health* → Health Routes (sin auth)
    │
    └── /* → ASSETS.fetch() → Frontend React (SPA)
```

---

## 12. Validación de Entrada (Zod)

```typescript
// types/api.ts
export const LoginSchema = z.object({
  username: z.string().email(),
  password: z.string().min(1),
});

export const RegisterSchema = z.object({
  email: z.string().email(),
  password: z.string().min(8).max(128),
  fullName: z.string().min(1).max(255),
  workspaceSlug: z.string().min(1).max(100).optional(),
});

export const CreateCobroSchema = z.object({
  amount: z.number().positive().max(999999.99),
  currency: z.string().length(3).default('MXN'),
  origin: z.enum(['direct_sale', 'affiliate', 'commission', 'refund', 'other']).default('direct_sale'),
  provider: z.enum(['pey']).default('pey'),
  paymentMethod: z.string().optional(),
  customerEmail: z.string().email().optional(),
  customerPhone: z.string().optional(),
  customerName: z.string().optional(),
  merchantAccount: z.string().optional(),
  merchantName: z.string().optional(),
  affiliateNetwork: z.string().optional(),
  affiliateProductId: z.string().optional(),
  trackingId: z.string().optional(),
  subId: z.string().optional(),
  expiresInMinutes: z.number().int().positive().max(1440).default(30),
  idempotencyKey: z.string().optional(),
});

// Uso en rutas
app.post('/auth/login', zValidator('json', LoginSchema), async (c) => {
  const { username, password } = c.req.valid('json');
  // ...
});
```

---

## 13. Manejo de Errores Global

```typescript
// middleware/error-handler.ts
export const errorHandler = createMiddleware(async (c, next) => {
  try {
    return await next();
  } catch (err) {
    console.error('[ERROR]', err);
    
    if (err instanceof HTTPException) {
      return c.json({ error: err.message }, err.status);
    }
    
    if (err instanceof ZodError) {
      return c.json(
        { error: 'Validation Error', details: err.flatten().fieldErrors },
        400
      );
    }
    
    return c.json(
      { error: 'Internal Server Error', message: 'Error interno del servidor' },
      500
    );
  }
});
```

---

## 14. Checklist de Migración por Módulo

| Módulo | Archivos TypeScript | Dependencias | Estado |
|--------|---------------------|--------------|--------|
| **Infraestructura** | index.ts, app.ts, bindings, crypto, uuid, validation | hono, zod | 🔄 Pendiente |
| **Auth** | auth.ts, auth-service.ts, middleware/auth.ts | JWT, PBKDF2 | 🔄 Pendiente |
| **Users** | users.ts, user-service.ts, user-repo.ts | D1 | 🔄 Pendiente |
| **Workspaces** | workspaces.ts, workspace-service.ts, workspace-repo.ts | D1 | 🔄 Pendiente |
| **Health** | health.ts | D1, AI | 🔄 Pendiente |
| **Products** | products.ts, product-service.ts, product-repo.ts | D1 | 🔄 Pendiente |
| **Market** | market.ts, market-service.ts, market-repo.ts | D1 | 🔄 Pendiente |
| **Offers** | offers.ts, offer-service.ts, offer-repo.ts | D1 | 🔄 Pendiente |
| **Sales** | sales.ts, sales-service.ts, sales-repo.ts | D1 | 🔄 Pendiente |
| **Payments** | payments.ts, payment-service.ts, payment-repo.ts, pey.ts | D1, KV, Pey | 🔄 Pendiente |
| **Analytics** | analytics.ts, analytics-service.ts, analytics-repo.ts | D1 | 🔄 Pendiente |
| **Agents** | agents.ts, agent-service.ts, agent-repo.ts | D1 | 🔄 Pendiente |
| **Conversations** | conversations.ts, conversation-service.ts, conversation-repo.ts | D1 | 🔄 Pendiente |
| **Workflows** | workflows.ts, workflow-service.ts, workflow-repo.ts | D1 | 🔄 Pendiente |
| **Approvals** | approvals.ts, approval-service.ts, approval-repo.ts | D1 | 🔄 Pendiente |
| **Webhooks** | webhooks.ts, webhook-service.ts, webhook-repo.ts | D1, KV | 🔄 Pendiente |
| **Admin** | admin.ts | D1 | 🔄 Pendiente |

---

## 15. Pruebas Requeridas

### Unit Tests (Vitest)
- `crypto.test.ts` - JWT create/verify, password hash/verify
- `uuid.test.ts` - UUID generation, parsing, serialization
- `validation.test.ts` - Zod schemas
- `pey.test.ts` - Mock Pey client
- `workers-ai.test.ts` - Workers AI wrapper

### Integration Tests
- `auth.integration.test.ts` - Login, register, me, demo
- `users.integration.test.ts` - CRUD users
- `workspaces.integration.test.ts` - CRUD workspaces, members
- `payments.integration.test.ts` - Cobros, webhooks, reconciliations
- `rate-limit.integration.test.ts` - KV rate limiting

### E2E Tests (Playwright - opcional)
- Login → Dashboard → Navegación completa
- Demo mode flow

---

## 16. Despliegue

### Staging
```bash
npm run build
wrangler deploy --env staging
# Verificar en https://nexusecommerceia-staging.ramrmac.workers.dev
```

### Producción
```bash
# 1. Backup D1
wrangler d1 backup create nexus-db

# 2. Build y deploy
npm run build
wrangler deploy

# 3. Verificar health
curl https://nexusecommerceia.ramrmac.workers.dev/health
curl https://nexusecommerceia.ramrmac.workers.dev/api/v1/health
```

### Rollback
```bash
wrangler rollback
# O deploy versión anterior
```

---

**Nota:** Esta arquitectura mantiene compatibilidad 1:1 con los contratos de API existentes. El frontend no requiere cambios salvo apuntar a la misma URL base (`/api/v1`).