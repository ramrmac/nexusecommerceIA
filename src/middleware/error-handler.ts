// Global error handler middleware for Hono
import { createMiddleware } from 'hono/factory';
import { HTTPException } from 'hono/http-exception';
import { ZodError } from 'zod';
import type { Env } from '../types/bindings';

export interface ApiError {
  error: string;
  message: string;
  code?: string;
  status?: number;
  details?: Record<string, unknown>;
}

/**
 * Global error handling middleware
 */
export const errorHandler = createMiddleware<{ Bindings: Env }>(async (c, next) => {
  try {
    return await next();
  } catch (err) {
    // Log error for debugging
    console.error('[ERROR]', {
      message: err instanceof Error ? err.message : 'Unknown error',
      stack: err instanceof Error ? err.stack : undefined,
      path: c.req.path,
      method: c.req.method,
    });
    
    // HTTPException (intentional HTTP errors)
    if (err instanceof HTTPException) {
      return c.json(
        { error: err.message, code: 'HTTP_EXCEPTION' },
        err.status
      );
    }
    
    // Zod validation errors
    if (err instanceof ZodError) {
      return c.json(
        { 
          error: 'Validation Error', 
          message: 'Datos de entrada inválidos',
          code: 'VALIDATION_ERROR',
          details: err.flatten().fieldErrors 
        },
        400
      );
    }
    
    // D1 database errors
    if (err instanceof Error && err.message.includes('D1')) {
      return c.json(
        { 
          error: 'Database Error', 
          message: 'Error de base de datos',
          code: 'DATABASE_ERROR' 
        },
        500
      );
    }
    
    // KV errors
    if (err instanceof Error && err.message.includes('KV')) {
      return c.json(
        { 
          error: 'Storage Error', 
          message: 'Error de almacenamiento temporal',
          code: 'KV_ERROR' 
        },
        500
      );
    }
    
    // Workers AI errors
    if (err instanceof Error && err.message.includes('AI')) {
      return c.json(
        { 
          error: 'AI Service Error', 
          message: 'Servicio de IA no disponible',
          code: 'AI_ERROR' 
        },
        503
      );
    }
    
    // Generic error
    const isDev = c.env.DEBUG === 'true';
    
    return c.json(
      { 
        error: 'Internal Server Error', 
        message: 'Error interno del servidor',
        code: 'INTERNAL_ERROR',
        ...(isDev && { details: { message: err instanceof Error ? err.message : String(err) } })
      },
      500
    );
  }
});

/**
 * Not found handler for 404
 */
export const notFoundHandler = createMiddleware<{ Bindings: Env }>(async (c, next) => {
  await next();
  
  if (c.res.status === 404) {
    return c.json(
      { 
        error: 'Not Found', 
        message: `Ruta ${c.req.method} ${c.req.path} no encontrada`,
        code: 'NOT_FOUND'
      },
      404
    );
  }
});

/**
 * Request logging middleware
 */
export const requestLogger = createMiddleware<{ Bindings: Env }>(async (c, next) => {
  const start = Date.now();
  const requestId = c.req.header('X-Request-ID') || crypto.randomUUID();
  
  c.header('X-Request-ID', requestId);
  
  console.log(`[${new Date().toISOString()}] ${c.req.method} ${c.req.path} - Started`, {
    requestId,
    ip: c.req.header('CF-Connecting-IP'),
    userAgent: c.req.header('User-Agent'),
  });
  
  try {
    await next();
    const duration = Date.now() - start;
    
    // Get the response from context (Hono sets c.res after next())
    const response = c.res;
    if (response) {
      console.log(`[${new Date().toISOString()}] ${c.req.method} ${c.req.path} - ${response.status} (${duration}ms)`, {
        requestId,
        status: response.status,
      });
    }
  } catch (error) {
    const duration = Date.now() - start;
    console.error(`[${new Date().toISOString()}] ${c.req.method} ${c.req.path} - ERROR (${duration}ms)`, {
      requestId,
      error: error instanceof Error ? error.message : String(error),
    });
    throw error;
  }
});

/**
 * CORS middleware (if needed for cross-origin)
 */
export const corsMiddleware = createMiddleware<{ Bindings: Env }>(async (c, next) => {
  const origin = c.req.header('Origin');
  const allowedOrigins = c.env.CORS_ORIGINS?.split(',') || ['*'];
  
  if (origin && (allowedOrigins.includes('*') || allowedOrigins.includes(origin))) {
    c.header('Access-Control-Allow-Origin', origin);
    c.header('Access-Control-Allow-Credentials', 'true');
  }
  
  c.header('Access-Control-Allow-Methods', 'GET, POST, PUT, PATCH, DELETE, OPTIONS');
  c.header('Access-Control-Allow-Headers', 'Content-Type, Authorization, X-Request-ID');
  c.header('Access-Control-Max-Age', '86400');
  
  if (c.req.method === 'OPTIONS') {
    return c.newResponse(null, 204);
  }
  
  return next();
});