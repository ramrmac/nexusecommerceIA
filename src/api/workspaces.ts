// Workspaces endpoints
import { Hono } from 'hono';
import { zValidator } from '@hono/zod-validator';
import { HTTPException } from 'hono/http-exception';
import type { Env } from '../types/bindings';
import { WorkspaceRepository } from '../db/repositories/workspace-repo';
import { UserRepository } from '../db/repositories/user-repo';
import { authMiddleware, requireRole, requireNotDemo, requireWorkspace } from '../middleware/auth';
import { rateLimiters } from '../middleware/rate-limit';
import { PaginationParamsSchema, UUIDSchema } from '../types/api';
import { z } from 'zod';
import { 
  CreateWorkspaceSchema, 
  UpdateWorkspaceSchema, 
  WorkspaceResponseSchema,
  WorkspaceMemberSchema,
} from '../types/api';
import { UserRole } from '../types/models';

export const workspacesRoutes = new Hono<{ Bindings: Env }>();

// All routes require authentication
workspacesRoutes.use('*', authMiddleware);
workspacesRoutes.use('*', requireNotDemo);

// GET /api/v1/workspaces/me - Current user's workspaces
workspacesRoutes.get('/me', async (c) => {
  const user = c.get('user');
  const userRepo = new UserRepository(c.env.DB);
  const workspaces = await userRepo.getWorkspaces(user.id);
  
  return c.json({ workspaces });
});

// GET /api/v1/workspaces - List workspaces (admin only)
workspacesRoutes.get(
  '/',
  requireRole(UserRole.ADMIN),
  zValidator('query', PaginationParamsSchema),
  async (c) => {
    const { page, pageSize } = c.req.valid('query');
    const wsRepo = new WorkspaceRepository(c.env.DB);
    
    const result = await wsRepo.list(page, pageSize);
    
    return c.json({
      items: result.items,
      total: result.total,
      page: result.page,
      page_size: result.pageSize,
      total_pages: result.totalPages,
    });
  }
);

// POST /api/v1/workspaces - Create workspace (admin only)
workspacesRoutes.post(
  '/',
  requireRole(UserRole.ADMIN),
  zValidator('json', CreateWorkspaceSchema),
  async (c) => {
    const data = c.req.valid('json');
    const user = c.get('user');
    const wsRepo = new WorkspaceRepository(c.env.DB);
    
    const workspace = await wsRepo.create({
      name: data.name,
      slug: data.slug,
      ownerId: user.id,
      description: data.description,
      logoUrl: data.logoUrl,
    });
    
    // Add creator as member
    const userRepo = new UserRepository(c.env.DB);
    await userRepo.addToWorkspace(user.id, workspace.id);
    
    return c.json(workspace, 201);
  }
);

// GET /api/v1/workspaces/:id - Get workspace
workspacesRoutes.get(
  '/:id',
  zValidator('param', z.object({ id: UUIDSchema })),
  async (c) => {
    const { id } = c.req.valid('param');
    const user = c.get('user');
    const wsRepo = new WorkspaceRepository(c.env.DB);
    const userRepo = new UserRepository(c.env.DB);
    
    // Check membership
    const isMember = await userRepo.isWorkspaceMember(user.id, id);
    if (!isMember && user.role !== UserRole.ADMIN) {
      throw new HTTPException(403, { message: 'No eres miembro de este espacio de trabajo' });
    }
    
    const workspace = await wsRepo.findById(id);
    if (!workspace) {
      throw new HTTPException(404, { message: 'Espacio de trabajo no encontrado' });
    }
    
    return c.json(workspace);
  }
);

// PATCH /api/v1/workspaces/:id - Update workspace (admin/owner)
workspacesRoutes.patch(
  '/:id',
  zValidator('param', z.object({ id: UUIDSchema })),
  zValidator('json', UpdateWorkspaceSchema),
  async (c) => {
    const { id } = c.req.valid('param');
    const data = c.req.valid('json');
    const user = c.get('user');
    const wsRepo = new WorkspaceRepository(c.env.DB);
    const userRepo = new UserRepository(c.env.DB);
    
    // Check ownership or admin
    const isOwner = await wsRepo.isOwner(user.id, id);
    if (!isOwner && user.role !== UserRole.ADMIN) {
      throw new HTTPException(403, { message: 'Solo el propietario o un admin puede actualizar' });
    }
    
    const workspace = await wsRepo.update(id, data);
    if (!workspace) {
      throw new HTTPException(404, { message: 'Espacio de trabajo no encontrado' });
    }
    
    return c.json(workspace);
  }
);

// GET /api/v1/workspaces/:id/members - List workspace members
workspacesRoutes.get(
  '/:id/members',
  zValidator('param', z.object({ id: UUIDSchema })),
  async (c) => {
    const { id } = c.req.valid('param');
    const user = c.get('user');
    const wsRepo = new WorkspaceRepository(c.env.DB);
    const userRepo = new UserRepository(c.env.DB);
    
    // Check membership
    const isMember = await userRepo.isWorkspaceMember(user.id, id);
    if (!isMember && user.role !== UserRole.ADMIN) {
      throw new HTTPException(403, { message: 'No eres miembro de este espacio de trabajo' });
    }
    
    const members = await wsRepo.getMembers(id);
    
    // Enrich with user data
    const enrichedMembers = await Promise.all(
      members.map(async (m) => {
        const u = await userRepo.findById(m.userId);
        return {
          user_id: m.userId,
          workspace_id: m.workspaceId,
          user: u ? {
            id: u.id,
            email: u.email,
            full_name: u.fullName,
            avatar_url: u.avatarUrl,
            role: u.role,
            status: u.status,
          } : null,
        };
      })
    );
    
    return c.json({ members: enrichedMembers });
  }
);

// POST /api/v1/workspaces/:id/members - Add member (admin/owner)
workspacesRoutes.post(
  '/:id/members',
  zValidator('param', z.object({ id: UUIDSchema })),
  zValidator('json', WorkspaceMemberSchema),
  async (c) => {
    const { id } = c.req.valid('param');
    const { userId } = c.req.valid('json');
    const user = c.get('user');
    const wsRepo = new WorkspaceRepository(c.env.DB);
    const userRepo = new UserRepository(c.env.DB);
    
    // Check ownership or admin
    const isOwner = await wsRepo.isOwner(user.id, id);
    if (!isOwner && user.role !== UserRole.ADMIN) {
      throw new HTTPException(403, { message: 'Solo el propietario o un admin puede agregar miembros' });
    }
    
    // Check if user exists
    const targetUser = await userRepo.findById(userId);
    if (!targetUser) {
      throw new HTTPException(404, { message: 'Usuario no encontrado' });
    }
    
    // Add to workspace
    await userRepo.addToWorkspace(userId, id);
    
    return c.json({ message: 'Miembro agregado correctamente' }, 201);
  }
);

// DELETE /api/v1/workspaces/:id/members/:userId - Remove member (admin/owner)
workspacesRoutes.delete(
  '/:id/members/:userId',
  zValidator('param', z.object({ id: UUIDSchema, userId: UUIDSchema })),
  async (c) => {
    const { id, userId } = c.req.valid('param');
    const user = c.get('user');
    const wsRepo = new WorkspaceRepository(c.env.DB);
    const userRepo = new UserRepository(c.env.DB);
    
    // Check ownership or admin
    const isOwner = await wsRepo.isOwner(user.id, id);
    if (!isOwner && user.role !== UserRole.ADMIN) {
      throw new HTTPException(403, { message: 'Solo el propietario o un admin puede remover miembros' });
    }
    
    // Prevent removing owner
    if (await wsRepo.isOwner(userId, id)) {
      throw new HTTPException(400, { message: 'No se puede remover al propietario del workspace' });
    }
    
    await userRepo.removeFromWorkspace(userId, id);
    
    return c.json({ message: 'Miembro removido correctamente' });
  }
);