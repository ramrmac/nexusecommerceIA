// Rate limiting middleware using Cloudflare KV
import { createMiddleware } from 'hono/factory';
import type { Env } from '../types/bindings';

export interface RateLimitOptions {
  limit: number;
  window: number; // seconds
  key?: (c: any) => string;
  skipSuccessfulRequests?: boolean;
  skipFailedRequests?: boolean;
}

const DEFAULT_KEY_GENERATOR = (c: any) => {
  // Use CF-Connecting-IP header (Cloudflare sets this) or fallback
  const ip = c.req.header('CF-Connecting-IP') || c.req.header('X-Forwarded-For') || 'anonymous';
  return `ratelimit:${ip}`;
};

/**
 * Rate limiting middleware using fixed window algorithm with Cloudflare KV
 */
export const rateLimit = (options: RateLimitOptions) => 
  createMiddleware<{ Bindings: Env }>(async (c, next) => {
    const kv = c.env.RATE_LIMIT_KV;
    const key = options.key ? options.key(c) : DEFAULT_KEY_GENERATOR(c);
    const now = Math.floor(Date.now() / 1000);
    const windowStart = now - options.window;
    
    try {
      const stored = await kv.get(key, 'json') as { count: number; reset: number } | null;
      
      let count = 0;
      let reset = now + options.window;
      
      if (stored && stored.reset > now) {
        count = stored.count;
        reset = stored.reset;
      } else {
        // Window expired, reset
        count = 0;
        reset = now + options.window;
      }
      
      // Check if limit exceeded
      if (count >= options.limit) {
        const retryAfter = reset - now;
        return c.json(
          { 
            error: 'Too Many Requests', 
            message: `Límite de tasa excedido. Reintenta en ${retryAfter} segundos` 
          },
          429,
          {
            'X-RateLimit-Limit': options.limit.toString(),
            'X-RateLimit-Remaining': '0',
            'X-RateLimit-Reset': reset.toString(),
            'Retry-After': retryAfter.toString(),
          }
        );
      }
      
      // Increment counter
      count++;
      await kv.put(key, JSON.stringify({ count, reset }), { expirationTtl: options.window });
      
      // Add rate limit headers
      c.header('X-RateLimit-Limit', options.limit.toString());
      c.header('X-RateLimit-Remaining', (options.limit - count).toString());
      c.header('X-RateLimit-Reset', reset.toString());
      
      return next();
    } catch (error) {
      // On KV error, allow request but log
      console.error('[RATE_LIMIT] KV error:', error);
      return next();
    }
  });

/**
 * Predefined rate limiters for common endpoints
 */
export const rateLimiters = {
  // Strict limits for auth endpoints
  auth: rateLimit({ limit: 5, window: 60 }), // 5/min
  register: rateLimit({ limit: 3, window: 60 }), // 3/min
  demo: rateLimit({ limit: 10, window: 60 }), // 10/min
  
  // General API limits
  api: rateLimit({ limit: 60, window: 60 }), // 60/min
  apiStrict: rateLimit({ limit: 30, window: 60 }), // 30/min
  
  // Webhook endpoints (higher limits)
  webhook: rateLimit({ limit: 100, window: 60 }), // 100/min
  
  // Custom key generators
  byUser: (limit: number, window: number) => rateLimit({ 
    limit, 
    window, 
    key: (c) => {
      const user = c.get('user');
      return user ? `ratelimit:user:${user.id}` : DEFAULT_KEY_GENERATOR(c);
    }
  }),
  
  byWorkspace: (limit: number, window: number) => rateLimit({ 
    limit, 
    window, 
    key: (c) => {
      const workspaceId = c.get('workspaceId');
      return workspaceId ? `ratelimit:ws:${workspaceId}` : DEFAULT_KEY_GENERATOR(c);
    }
  }),
};

/**
 * Helper to create custom rate limiter with workspace/user key
 */
export function createRateLimiter(options: Omit<RateLimitOptions, 'key'> & { 
  keyType: 'ip' | 'user' | 'workspace' | 'custom';
  customKey?: (c: any) => string;
}) {
  let keyGen: (c: any) => string;
  
  switch (options.keyType) {
    case 'user':
      keyGen = (c) => {
        const user = c.get('user');
        return user ? `ratelimit:user:${user.id}` : DEFAULT_KEY_GENERATOR(c);
      };
      break;
    case 'workspace':
      keyGen = (c) => {
        const workspaceId = c.get('workspaceId');
        return workspaceId ? `ratelimit:ws:${workspaceId}` : DEFAULT_KEY_GENERATOR(c);
      };
      break;
    case 'custom':
      keyGen = options.customKey || DEFAULT_KEY_GENERATOR;
      break;
    default:
      keyGen = DEFAULT_KEY_GENERATOR;
  }
  
  return rateLimit({ ...options, key: keyGen });
}