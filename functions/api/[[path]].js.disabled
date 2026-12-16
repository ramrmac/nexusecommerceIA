/**
 * Cloudflare Pages Function - API Proxy
 * Redirige /api/* → Backend remoto (Railway/Fly.io/Cloud Run)
 * 
 * Configuración en Cloudflare Pages Dashboard > Functions > Environment Variables:
 * - BACKEND_URL: https://nexus-api.up.railway.app (o tu URL de backend)
 */

export async function onRequest(context) {
  const { request, env, next } = context;
  
  // URL del backend desde variable de entorno
  const BACKEND_URL = env.BACKEND_URL || 'https://nexus-api.up.railway.app';
  
  const url = new URL(request.url);
  
  // Reescribir /api/* → backend/api/v1/*
  // Ejemplo: /api/v1/auth/login → https://nexus-api.up.railway.app/api/v1/auth/login
  const targetPath = url.pathname.replace(/^\/api/, '');
  const targetUrl = `${BACKEND_URL}/api/v1${targetPath}${url.search}`;
  
  // Preparar headers para forward
  const forwardHeaders = new Headers();
  request.headers.forEach((value, key) => {
    // No forward host, lo setea el proxy
    if (key.toLowerCase() !== 'host') {
      forwardHeaders.set(key, value);
    }
  });
  
  // Asegurar headers necesarios
  forwardHeaders.set('X-Forwarded-Host', url.host);
  forwardHeaders.set('X-Forwarded-Proto', url.protocol.replace(':', ''));
  forwardHeaders.set('X-Forwarded-For', request.headers.get('CF-Connecting-IP') || '');
  
  // Body para métodos con payload
  let body = undefined;
  if (['POST', 'PUT', 'PATCH', 'DELETE'].includes(request.method)) {
    try {
      body = await request.arrayBuffer();
    } catch (e) {
      body = undefined;
    }
  }
  
  // Fetch al backend
  let response;
  try {
    response = await fetch(targetUrl, {
      method: request.method,
      headers: forwardHeaders,
      body,
      redirect: 'manual',
      // Timeout implícito de CF: 100s
    });
  } catch (error) {
    return new Response(JSON.stringify({
      error: 'Backend unreachable',
      message: 'No se pudo conectar con el servidor API',
      detail: error.message
    }), {
      status: 502,
      headers: { 'Content-Type': 'application/json' }
    });
  }
  
  // Headers de respuesta con CORS
  const responseHeaders = new Headers(response.headers);
  
  // CORS para frontend en workers.dev
  const FRONTEND_ORIGIN = 'https://nexusecommerceia.ramrmac.workers.dev';
  responseHeaders.set('Access-Control-Allow-Origin', FRONTEND_ORIGIN);
  responseHeaders.set('Access-Control-Allow-Credentials', 'true');
  responseHeaders.set('Access-Control-Allow-Methods', 'GET,POST,PUT,PATCH,DELETE,OPTIONS');
  responseHeaders.set('Access-Control-Allow-Headers', 'Content-Type,Authorization,X-Requested-With,X-Request-ID,X-Demo-Mode');
  responseHeaders.set('Access-Control-Max-Age', '3600');
  
  // Manejar preflight OPTIONS
  if (request.method === 'OPTIONS') {
    return new Response(null, { 
      status: 204, 
      headers: responseHeaders 
    });
  }
  
  // Remover headers problemáticos para streaming
  responseHeaders.delete('Transfer-Encoding');
  
  return new Response(response.body, {
    status: response.status,
    statusText: response.statusText,
    headers: responseHeaders,
  });
}