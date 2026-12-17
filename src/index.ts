// Cloudflare Worker Entry Point - TypeScript + Hono
import { createApp } from './app';
import type { Env } from './types/bindings';

// Export the worker fetch handler
export default {
  async fetch(request: Request, env: Env, ctx: ExecutionContext): Promise<Response> {
    const app = createApp(env);
    return app.fetch(request, env, ctx);
  },
} satisfies ExportedHandler<Env>;