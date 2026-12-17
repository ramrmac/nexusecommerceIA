// Users endpoints
import { Hono } from 'hono';
import { zValidator } from '@hono/zod-validator';
import { HTTPException } from 'hono/http-exception';
import type { Env } from '../types/bindings';
import { UserRepository } from '../db/repositories/user-repo';
import { authMiddleware, requireRole, requireNotDemo } from '../middleware/auth';
import { rateLimiters } from '../middleware/rate-limit';
import { PaginationParamsSchema, UUIDSchema, UserResponseSchema } from '../types/api';
import { z } from 'zod';
import { UserRole } from '../types/models';

export const usersRoutes = new Hono<{ Bindings: Env }>();

// All routes require authentication
usersRoutes.use('*', authMiddleware);
usersRoutes.use('*', requireNotDemo);

// GET /api/v1/users/me - Current user profile (with workspace info)
usersRoutes.get('/me', async (c) => {
  const user = c.get('user');
  const workspaceId = c.get('workspaceId');
  
  return c.json({
    id: user.id,
    email: user.email,
    full_name: user.fullName,
    avatar_url: user.avatarUrl,
    role: user.role,
    status: user.status,
    permissions: user.permissions,
    last_login: user.lastLogin,
    email_verified: user.emailVerified,
    workspace_id: workspaceId,
    created_at: user.createdAt,
    updated_at: user.updatedAt,
  });
});

// GET /api/v1/users - List users in workspace (admin only)
usersRoutes.get(
  '/',
  requireRole(UserRole.ADMIN),
  zValidator('query', PaginationParamsSchema),
  async (c) => {
    const workspaceId = c.get('workspaceId');
    const { page, pageSize } = c.req.valid('query');
    
    const userRepo = new UserRepository(c.env.DB);
    const result = await userRepo.findByWorkspace(workspaceId, page, pageSize);
    
    return c.json({
      items: result.items.map((u: typeof result.items[0]) => ({
        id: u.id,
        email: u.email,
        full_name: u.fullName,
        avatar_url: u.avatarUrl,
        role: u.role,
        status: u.status,
        permissions: u.permissions,
        last_login: u.lastLogin,
        email_verified: u.emailVerified,
        created_at: u.createdAt,
        updated_at: u.updatedAt,
      })),
      total: result.total,
      page: result.page,
      page_size: result.pageSize,
      total_pages: result.totalPages,
    });
  }
);

// GET /api/v1/users/:id - Get user by ID (admin or self)
usersRoutes.get(
  '/:id',
  zValidator('param', z.object({ id: UUIDSchema })),
  async (c) => {
    const { id } = c.req.valid('param');
    const user = c.get('user');
    
    // Users can only view their own profile unless admin
    if (user.id !== id && user.role !== UserRole.ADMIN) {
      throw new HTTPException(403, { message: 'Permisos insuficientes' });
    }
    
    const userRepo = new UserRepository(c.env.DB);
    const targetUser = await userRepo.findById(id);
    
    if (!targetUser) {
      throw new HTTPException(404, { message: 'Usuario no encontrado' });
    }
    
    return c.json({
      id: targetUser.id,
      email: targetUser.email,
      full_name: targetUser.fullName,
      avatar_url: targetUser.avatarUrl,
      role: targetUser.role,
      status: targetUser.status,
      permissions: targetUser.permissions,
      last_login: targetUser.lastLogin,
      email_verified: targetUser.emailVerified,
      created_at: targetUser.createdAt,
      updated_at: targetUser.updatedAt,
    });
  }
);

// PATCH /api/v1/users/:id - Update user (admin or self for limited fields)
usersRoutes.patch(
  '/:id',
  zValidator('param', z.object({ id: UUIDSchema })),
  zValidator('json', UserResponseSchema.partial()),
  async (c) => {
    const { id } = c.req.valid('param');
    const data = c.req.valid('json');
    const user = c.get('user');
    
    const userRepo = new UserRepository(c.env.DB);
    
    // Check permissions
    if (user.id !== id && user.role !== UserRole.ADMIN) {
      throw new HTTPException(403, { message: 'Permisos insuficientes' });
    }
    
    // Non-admin users can only update certain fields
    const allowedFields = user.role === UserRole.ADMIN 
      ? ['fullName', 'avatarUrl', 'role', 'status', 'permissions', 'emailVerified']
      : ['fullName', 'avatarUrl'];
    
    const updateData: Record<string, unknown> = {};
    for (const key of allowedFields) {
      if (data[key as keyof typeof data] !== undefined) {
        updateData[key] = data[key as keyof typeof data];
      }
    }
    
    if (Object.keys(updateData).length === 0) {
      throw new HTTPException(400, { message: 'No hay campos válidos para actualizar' });
    }
    
    const updated = await userRepo.update(id, updateData as any);
    
    if (!updated) {
      throw new HTTPException(404, { message: 'Usuario no encontrado' });
    }
    
    return c.json({
      id: updated.id,
      email: updated.email,
      full_name: updated.fullName,
      avatar_url: updated.avatarUrl,
      role: updated.role,
      status: updated.status,
      permissions: updated.permissions,
      last_login: updated.lastLogin,
      email_verified: updated.emailVerified,
      created_at: updated.createdAt,
      updated_at: updated.updatedAt,
    });
  }
);

// DELETE /api/v1/users/:id - Soft delete user (admin only)
usersRoutes.delete(
  '/:id',
  requireRole(UserRole.ADMIN),
  zValidator('param', z.object({ id: UUIDSchema })),
  async (c) => {
    const { id } = c.req.valid('param');
    const user = c.get('user');
    
    // Prevent self-deletion
    if (user.id === id) {
      throw new HTTPException(400, { message: 'No puedes eliminarte a ti mismo' });
    }
    
    const userRepo = new UserRepository(c.env.DB);
    const deleted = await userRepo.softDelete(id);
    
    if (!deleted) {
      throw new HTTPException(404, { message: 'Usuario no encontrado' });
    }
    
    return c.json({ message: 'Usuario eliminado correctamente' });
  }
);