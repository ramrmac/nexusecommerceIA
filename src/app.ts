// Hono App Factory
import { Hono } from 'hono';
import { cors } from 'hono/cors';
import type { Env } from './types/bindings';
import { errorHandler, notFoundHandler, requestLogger } from './middleware/error-handler';
import { healthRoutes } from './api/health';
import { authRoutes } from './api/auth';
import { usersRoutes } from './api/users';
import { workspacesRoutes } from './api/workspaces';
// Import other routes as they are created
// import { productsRoutes } from './api/products';
// import { marketRoutes } from './api/market';
// import { offersRoutes } from './api/offers';
// import { salesRoutes } from './api/sales';
// import { paymentsRoutes } from './api/payments';
// import { analyticsRoutes } from './api/analytics';
// import { agentsRoutes } from './api/agents';
// import { conversationsRoutes } from './api/conversations';
// import { workflowsRoutes } from './api/workflows';
// import { approvalsRoutes } from './api/approvals';
// import { webhooksRoutes } from './api/webhooks';

/**
 * Create the main Hono application
 */
export function createApp(env: Env): Hono<{ Bindings: Env }> {
  const app = new Hono<{ Bindings: Env }>();
  
  // Global middleware
  app.use('*', requestLogger);
  app.use('*', errorHandler);
  app.use('*', cors({
    origin: env.CORS_ORIGINS?.split(',') || ['*'],
    allowHeaders: ['Content-Type', 'Authorization', 'X-Request-ID'],
    allowMethods: ['GET', 'POST', 'PUT', 'PATCH', 'DELETE', 'OPTIONS'],
    credentials: true,
    maxAge: 86400,
  }));
  
  // API v1 routes
  const apiPrefix = env.API_V1_PREFIX || '/api/v1';
  const api = new Hono<{ Bindings: Env }>();
  
  // Health (no auth required)
  api.route('/health', healthRoutes);
  
  // Auth routes
  api.route('/auth', authRoutes);
  
  // Protected routes (require auth)
  api.route('/users', usersRoutes);
  api.route('/workspaces', workspacesRoutes);
  
  // TODO: Add remaining routes
  // api.route('/products', productsRoutes);
  // api.route('/market', marketRoutes);
  // api.route('/offers', offersRoutes);
  // api.route('/sales', salesRoutes);
  // api.route('/payments', paymentsRoutes);
  // api.route('/analytics', analyticsRoutes);
  // api.route('/agents', agentsRoutes);
  // api.route('/conversations', conversationsRoutes);
  // api.route('/workflows', workflowsRoutes);
  // api.route('/approvals', approvalsRoutes);
  // api.route('/webhooks', webhooksRoutes);
  
  // Mount API
  app.route(apiPrefix, api);
  
  // 404 handler for API routes
  app.use(`${apiPrefix}/*`, notFoundHandler);
  
  // Frontend static assets (SPA) - handled by Workers Static Assets binding
  // The ASSETS binding serves index.html for non-API routes automatically
  // when not_found_handling = "single-page-application" in wrangler.toml
  
  return app;
}