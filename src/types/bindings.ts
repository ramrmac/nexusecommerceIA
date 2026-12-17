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
  CORS_ORIGINS: string;
  
  // Secrets (set via wrangler secret put)
  JWT_SECRET: string;
  PEY_API_KEY?: string;
  PEY_WEBHOOK_SECRET?: string;
}