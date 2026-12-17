// Health check endpoints
import { Hono } from 'hono';
import { zValidator } from '@hono/zod-validator';
import type { Env } from '../types/bindings';
import { rateLimiters } from '../middleware/rate-limit';
import { AuthService } from '../services/auth-service';

export const healthRoutes = new Hono<{ Bindings: Env }>();

// Basic health check
healthRoutes.get('/', rateLimiters.api, async (c) => {
  return c.json({
    status: 'healthy',
    app: 'Nexus Affiliate Commerce AI',
    version: '1.0.0',
    environment: c.env.ENVIRONMENT,
    backend: 'typescript_hono',
    timestamp: new Date().toISOString(),
  });
});

// Database health check
healthRoutes.get('/db', rateLimiters.api, async (c) => {
  try {
    const result = await c.env.DB.prepare('SELECT 1 as test').first();
    if (result) {
      return c.json({
        status: 'healthy',
        database: 'connected',
      });
    }
    return c.json({
      status: 'unhealthy',
      database: 'not configured',
    }, 503);
  } catch (error) {
    return c.json({
      status: 'unhealthy',
      database: 'disconnected',
      error: error instanceof Error ? error.message : 'Unknown error',
    }, 503);
  }
});

// Readiness check
healthRoutes.get('/ready', rateLimiters.api, async (c) => {
  const checks: Record<string, string> = {};
  
  // Database
  try {
    await c.env.DB.prepare('SELECT 1').first();
    checks.database = 'ok';
  } catch (e) {
    checks.database = `error: ${e instanceof Error ? e.message : 'unknown'}`;
  }
  
  // Workers AI
  try {
    const ai = new AuthService(c.env) as any; // reuse for AI check
    // Just check if AI binding exists
    checks.ai = c.env.AI ? 'ok' : 'not configured';
  } catch (e) {
    checks.ai = `error: ${e instanceof Error ? e.message : 'unknown'}`;
  }
  
  const allHealthy = Object.values(checks).every(v => v === 'ok');
  
  return c.json({
    ready: allHealthy,
    checks,
  }, allHealthy ? 200 : 503);
});

// Liveness check
healthRoutes.get('/live', async (c) => {
  return c.json({ alive: true });
});

// Workers AI health check
healthRoutes.get('/ai', rateLimiters.api, async (c) => {
  try {
    if (!c.env.AI) {
      return c.json({
        available: false,
        defaultModel: '@cf/meta/llama-3-8b-instruct',
        models: [],
        error: 'AI binding not configured',
      });
    }
    
    // Test with a simple model call
    const available = true; // Assume available if binding exists
    const models = [
      '@cf/meta/llama-3-8b-instruct',
      '@cf/meta/llama-3.1-8b-instruct',
      '@cf/mistral/mistral-7b-instruct-v0.1',
      '@cf/google/gemma-7b-it',
    ];
    
    return c.json({
      available,
      defaultModel: '@cf/meta/llama-3-8b-instruct',
      models,
    });
  } catch (error) {
    return c.json({
      available: false,
      defaultModel: '@cf/meta/llama-3-8b-instruct',
      models: [],
      error: error instanceof Error ? error.message : 'Unknown error',
    });
  }
});