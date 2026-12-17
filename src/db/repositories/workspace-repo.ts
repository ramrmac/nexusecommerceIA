// Workspace Repository - D1 data access
import type { D1Database } from '@cloudflare/workers-types';
import { generateUUID, nowISO } from '../../utils/crypto';
import { jsonValue, mapWorkspace, paginate, QueryBuilder, DBWorkspace } from '../index';
import type { Workspace, PaginatedResult } from '../../types/models';

export class WorkspaceRepository {
  constructor(private db: D1Database) {}
  
  async findById(id: string): Promise<Workspace | null> {
    const result = await this.db.prepare('SELECT * FROM workspaces WHERE id = ? AND is_active = 1').bind(id).first<DBWorkspace>();
    return result ? mapWorkspace(result) : null;
  }
  
  async findBySlug(slug: string): Promise<Workspace | null> {
    const result = await this.db.prepare('SELECT * FROM workspaces WHERE slug = ? AND is_active = 1').bind(slug).first<DBWorkspace>();
    return result ? mapWorkspace(result) : null;
  }
  
  async findByOwner(ownerId: string): Promise<Workspace[]> {
    const result = await this.db.prepare('SELECT * FROM workspaces WHERE owner_id = ? AND is_active = 1 ORDER BY created_at DESC').bind(ownerId).all();
    return (result.results || []).map(mapWorkspace);
  }
  
  async list(page = 1, pageSize = 20): Promise<PaginatedResult<Workspace>> {
    const baseQuery = new QueryBuilder()
      .select('*')
      .from('workspaces')
      .where('is_active = 1')
      .orderBy('created_at');
    
    const countQuery = new QueryBuilder()
      .select('COUNT(*) as count')
      .from('workspaces')
      .where('is_active = 1');
    
    return paginate(this.db, baseQuery, countQuery, page, pageSize, mapWorkspace);
  }
  
  async create(data: {
    name: string;
    slug: string;
    ownerId: string;
    description?: string;
    logoUrl?: string;
    settings?: Record<string, unknown>;
  }): Promise<Workspace> {
    const id = generateUUID();
    const now = nowISO();
    
    await this.db.prepare(
      `INSERT INTO workspaces (id, name, slug, description, logo_url, settings, is_active, owner_id, created_at, updated_at)
       VALUES (?, ?, ?, ?, ?, ?, 1, ?, ?, ?)`
    ).bind(
      id,
      data.name,
      data.slug,
      data.description || null,
      data.logoUrl || null,
      jsonValue(data.settings || {}),
      data.ownerId,
      now,
      now
    ).run();
    
    const workspace = await this.findById(id);
    if (!workspace) throw new Error('Failed to create workspace');
    return workspace;
  }
  
  async update(id: string, data: Partial<{
    name: string;
    slug: string;
    description: string;
    logoUrl: string;
    settings: Record<string, unknown>;
    isActive: boolean;
  }>): Promise<Workspace | null> {
    const fields: string[] = [];
    const values: unknown[] = [];
    
    if (data.name !== undefined) { fields.push('name = ?'); values.push(data.name); }
    if (data.slug !== undefined) { fields.push('slug = ?'); values.push(data.slug); }
    if (data.description !== undefined) { fields.push('description = ?'); values.push(data.description); }
    if (data.logoUrl !== undefined) { fields.push('logo_url = ?'); values.push(data.logoUrl); }
    if (data.settings !== undefined) { fields.push('settings = ?'); values.push(jsonValue(data.settings)); }
    if (data.isActive !== undefined) { fields.push('is_active = ?'); values.push(data.isActive ? 1 : 0); }
    
    if (fields.length === 0) return this.findById(id);
    
    fields.push('updated_at = ?');
    values.push(nowISO());
    values.push(id);
    
    await this.db.prepare(`UPDATE workspaces SET ${fields.join(', ')} WHERE id = ?`).bind(...values).run();
    return this.findById(id);
  }
  
  async delete(id: string): Promise<boolean> {
    const result = await this.db.prepare('UPDATE workspaces SET is_active = 0, updated_at = ? WHERE id = ?').bind(nowISO(), id).run();
    return (result.changes || 0) > 0;
  }
  
  async getMembers(workspaceId: string): Promise<Array<{ userId: string; workspaceId: string }>> {
    const result = await this.db.prepare('SELECT user_id, workspace_id FROM user_workspace WHERE workspace_id = ?').bind(workspaceId).all();
    return (result.results || []).map((r: unknown) => ({
      userId: (r as { user_id: string }).user_id,
      workspaceId: (r as { workspace_id: string }).workspace_id,
    }));
  }
  
  async isOwner(userId: string, workspaceId: string): Promise<boolean> {
    const result = await this.db.prepare('SELECT 1 FROM workspaces WHERE id = ? AND owner_id = ?').bind(workspaceId, userId).first();
    return !!result;
  }
  
  async transferOwnership(workspaceId: string, newOwnerId: string): Promise<void> {
    await this.db.prepare('UPDATE workspaces SET owner_id = ?, updated_at = ? WHERE id = ?').bind(newOwnerId, nowISO(), workspaceId).run();
  }
}