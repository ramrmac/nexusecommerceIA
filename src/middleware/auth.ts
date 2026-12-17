// Authentication middleware for Hono
import { createMiddleware } from 'hono/factory';
import type { Env } from '../types/bindings';
import { JWTHandler } from '../utils/crypto';
import { UserRepository } from '../db/repositories/user-repo';
import type { User, JWTPayload } from '../types/models';

// Extend Hono context with user info
declare module 'hono' {
  interface ContextVariableMap {
    user: User;
    isDemo: boolean;
    workspaceId: string;
    jwtPayload: JWTPayload;
  }
}

// Lazy initialization of JWT handler
let jwtHandler: JWTHandler | null = null;

function getJWTHandler(secret: string): JWTHandler {
  if (!jwtHandler) {
    jwtHandler = new JWTHandler(secret);
  }
  return jwtHandler;
}

/**
 * Main authentication middleware
 * Validates JWT token and attaches user to context
 */
export const authMiddleware = createMiddleware<{ Bindings: Env }>(async (c, next) => {
  const authHeader = c.req.header('Authorization');
  
  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    return c.json({ error: 'Unauthorized', message: 'Token requerido' }, 401);
  }
  
  const token = authHeader.slice(7);
  const handler = getJWTHandler(c.env.JWT_SECRET);
  const payload = await handler.verifyToken(token);
  
  if (!payload) {
    return c.json({ error: 'Unauthorized', message: 'Token inválido o expirado' }, 401);
  }
  
  // Check if demo token
  const isDemo = payload.is_demo === true;
  const email = payload.sub as string;
  
  if (isDemo && email === 'demo@nexus.local') {
    // Virtual demo user
    const demoUser: User = {
      id: '00000000000000000000000000000001',
      email: 'demo@nexus.local',
      hashedPassword: '',
      fullName: 'Usuario Demo',
      role: 'viewer' as User['role'],
      status: 'active' as User['status'],
      permissions: [],
      emailVerified: true,
      isDeleted: false,
      createdAt: '2024-01-01T00:00:00.000Z',
      updatedAt: '2024-01-01T00:00:00.000Z',
    };
    
    c.set('user', demoUser);
    c.set('isDemo', true);
    c.set('jwtPayload', payload);
    return next();
  }
  
  // Real user - fetch from database
  const userRepo = new UserRepository(c.env.DB);
  const user = await userRepo.findByEmail(email);
  
  if (!user || user.status !== 'active') {
    return c.json({ error: 'Unauthorized', message: 'Usuario no encontrado o inactivo' }, 401);
  }
  
  // Get primary workspace
  const workspaceId = await userRepo.getPrimaryWorkspace(user.id);
  
  c.set('user', user);
  c.set('isDemo', false);
  c.set('workspaceId', workspaceId || '');
  c.set('jwtPayload', payload);
  
  return next();
});

/**
 * Middleware to require specific roles
 */
export const requireRole = (...roles: User['role'][]) => 
  createMiddleware<{ Bindings: Env }>(async (c, next) => {
    const user = c.get('user');
    if (!roles.includes(user.role)) {
      return c.json({ error: 'Forbidden', message: 'Permisos insuficientes' }, 403);
    }
    return next();
  });

/**
 * Middleware to block demo users from write operations
 */
export const requireNotDemo = createMiddleware<{ Bindings: Env }>(async (c, next) => {
  if (c.get('isDemo')) {
    return c.json({ error: 'Forbidden', message: 'Operación no permitida en modo demostración' }, 403);
  }
  return next();
});

/**
 * Middleware to require workspace membership
 */
export const requireWorkspace = createMiddleware<{ Bindings: Env }>(async (c, next) => {
  const workspaceId = c.get('workspaceId');
  if (!workspaceId) {
    return c.json({ error: 'Bad Request', message: 'Usuario sin espacio de trabajo asignado' }, 400);
  }
  return next();
});

/**
 * Middleware to verify user owns resource or is admin
 */
export const requireOwnershipOrAdmin = (getResourceUserId: (c: any) => Promise<string>) =>
  createMiddleware<{ Bindings: Env }>(async (c, next) => {
    const user = c.get('user');
    const resourceUserId = await getResourceUserId(c);
    
    if (user.id !== resourceUserId && user.role !== 'admin') {
      return c.json({ error: 'Forbidden', message: 'No tienes permiso para acceder a este recurso' }, 403);
    }
    return next();
  });

/**
 * Optional auth - doesn't fail if no token, but sets user if valid
 */
export const optionalAuth = createMiddleware<{ Bindings: Env }>(async (c, next) => {
  const authHeader = c.req.header('Authorization');
  
  if (!authHeader || !authHeader.startsWith('Bearer ')) {
    return next();
  }
  
  const token = authHeader.slice(7);
  const handler = getJWTHandler(c.env.JWT_SECRET);
  const payload = await handler.verifyToken(token);
  
  if (!payload) {
    return next();
  }
  
  const isDemo = payload.is_demo === true;
  const email = payload.sub as string;
  
  if (isDemo && email === 'demo@nexus.local') {
    const demoUser: User = {
      id: '00000000000000000000000000000001',
      email: 'demo@nexus.local',
      hashedPassword: '',
      fullName: 'Usuario Demo',
      role: 'viewer',
      status: 'active',
      permissions: [],
      emailVerified: true,
      isDeleted: false,
      createdAt: '2024-01-01T00:00:00.000Z',
      updatedAt: '2024-01-01T00:00:00.000Z',
    };
    c.set('user', demoUser);
    c.set('isDemo', true);
    c.set('jwtPayload', payload);
    return next();
  }
  
  const userRepo = new UserRepository(c.env.DB);
  const user = await userRepo.findByEmail(email);
  
  if (user && user.status === 'active') {
    const workspaceId = await userRepo.getPrimaryWorkspace(user.id);
    c.set('user', user);
    c.set('isDemo', false);
    c.set('workspaceId', workspaceId || '');
    c.set('jwtPayload', payload);
  }
  
  return next();
});