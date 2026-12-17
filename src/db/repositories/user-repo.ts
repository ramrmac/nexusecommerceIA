// User Repository - D1 data access
import type { D1Database } from '@cloudflare/workers-types';
import { generateUUID, nowISO, parseUUID } from '../../utils/crypto';
import { mapUser, DBUser, paginate, QueryBuilder, jsonValue, findByEmail } from '../index';
import type { User, UserRole, UserStatus, Workspace, PaginatedResult } from '../../types/models';

export class UserRepository {
  constructor(private db: D1Database) {}
  
  async findById(id: string): Promise<User | null> {
    const result = await this.db.prepare('SELECT * FROM users WHERE id = ? AND is_deleted = 0').bind(id).first<DBUser>();
    return result ? mapUser(result) : null;
  }
  
  async findByEmail(email: string): Promise<User | null> {
    const result = await this.db.prepare('SELECT * FROM users WHERE email = ? AND is_deleted = 0').bind(email).first<DBUser>();
    return result ? mapUser(result) : null;
  }
  
  async findByWorkspace(workspaceId: string, page = 1, pageSize = 20): Promise<PaginatedResult<User>> {
    const baseQuery = new QueryBuilder()
      .select('u.*')
      .from('users u')
      .from('user_workspace uw')
      .where('u.id = uw.user_id')
      .and('uw.workspace_id = ?', workspaceId)
      .and('u.is_deleted = 0')
      .orderBy('u.created_at');
    
    const countQuery = new QueryBuilder()
      .select('COUNT(*) as count')
      .from('users u')
      .from('user_workspace uw')
      .where('u.id = uw.user_id')
      .and('uw.workspace_id = ?', workspaceId)
      .and('u.is_deleted = 0');
    
    return paginate(this.db, baseQuery, countQuery, page, pageSize, mapUser);
  }
  
  async getWorkspaces(userId: string): Promise<Workspace[]> {
    const result = await this.db.prepare(
      `SELECT w.* FROM workspaces w
       JOIN user_workspace uw ON w.id = uw.workspace_id
       WHERE uw.user_id = ? AND w.is_active = 1`
    ).bind(userId).all();
    
    return (result.results || []).map((r: unknown) => ({
      id: (r as { id: string }).id,
      name: (r as { name: string }).name,
      slug: (r as { slug: string }).slug,
      description: (r as { description: string | null }).description,
      logoUrl: (r as { logo_url: string | null }).logo_url,
      settings: JSON.parse((r as { settings: string }).settings || '{}'),
      isActive: (r as { is_active: number }).is_active === 1,
      ownerId: (r as { owner_id: string }).owner_id,
      createdAt: (r as { created_at: string }).created_at,
      updatedAt: (r as { updated_at: string }).updated_at,
    }));
  }
  
  async getPrimaryWorkspace(userId: string): Promise<string | null> {
    const workspaces = await this.getWorkspaces(userId);
    return workspaces.length > 0 ? workspaces[0].id : null;
  }
  
  async create(data: {
    email: string;
    hashedPassword: string;
    fullName: string;
    role?: UserRole;
    status?: UserStatus;
    emailVerified?: boolean;
  }): Promise<User> {
    const id = generateUUID();
    const now = nowISO();
    
    await this.db.prepare(
      `INSERT INTO users (id, email, hashed_password, full_name, role, status, permissions, email_verified, created_at, updated_at)
       VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)`
    ).bind(
      id,
      data.email,
      data.hashedPassword,
      data.fullName,
      data.role || UserRole.OPERATOR,
      data.status || UserStatus.ACTIVE,
      jsonValue([]),
      data.emailVerified ? 1 : 0,
      now,
      now
    ).run();
    
    const user = await this.findById(id);
    if (!user) throw new Error('Failed to create user');
    return user;
  }
  
  async update(id: string, data: Partial<{
    email: string;
    fullName: string;
    avatarUrl: string;
    role: UserRole;
    status: UserStatus;
    permissions: string[];
    lastLogin: string;
    emailVerified: boolean;
  }>): Promise<User | null> {
    const fields: string[] = [];
    const values: unknown[] = [];
    
    if (data.email !== undefined) { fields.push('email = ?'); values.push(data.email); }
    if (data.fullName !== undefined) { fields.push('full_name = ?'); values.push(data.fullName); }
    if (data.avatarUrl !== undefined) { fields.push('avatar_url = ?'); values.push(data.avatarUrl); }
    if (data.role !== undefined) { fields.push('role = ?'); values.push(data.role); }
    if (data.status !== undefined) { fields.push('status = ?'); values.push(data.status); }
    if (data.permissions !== undefined) { fields.push('permissions = ?'); values.push(jsonValue(data.permissions)); }
    if (data.lastLogin !== undefined) { fields.push('last_login = ?'); values.push(data.lastLogin); }
    if (data.emailVerified !== undefined) { fields.push('email_verified = ?'); values.push(data.emailVerified ? 1 : 0); }
    
    if (fields.length === 0) return this.findById(id);
    
    fields.push('updated_at = ?');
    values.push(nowISO());
    values.push(id);
    
    await this.db.prepare(`UPDATE users SET ${fields.join(', ')} WHERE id = ?`).bind(...values).run();
    return this.findById(id);
  }
  
  async updatePassword(id: string, hashedPassword: string): Promise<void> {
    await this.db.prepare('UPDATE users SET hashed_password = ?, updated_at = ? WHERE id = ?')
      .bind(hashedPassword, nowISO(), id).run();
  }
  
  async softDelete(id: string): Promise<boolean> {
    const result = await this.db.prepare(
      'UPDATE users SET is_deleted = 1, deleted_at = ?, updated_at = ? WHERE id = ?'
    ).bind(nowISO(), nowISO(), id).run();
    return (result.changes || 0) > 0;
  }
  
  async addToWorkspace(userId: string, workspaceId: string): Promise<void> {
    await this.db.prepare(
      'INSERT OR IGNORE INTO user_workspace (user_id, workspace_id) VALUES (?, ?)'
    ).bind(userId, workspaceId).run();
  }
  
  async removeFromWorkspace(userId: string, workspaceId: string): Promise<void> {
    await this.db.prepare(
      'DELETE FROM user_workspace WHERE user_id = ? AND workspace_id = ?'
    ).bind(userId, workspaceId).run();
  }
  
  async isWorkspaceMember(userId: string, workspaceId: string): Promise<boolean> {
    const result = await this.db.prepare(
      'SELECT 1 FROM user_workspace WHERE user_id = ? AND workspace_id = ?'
    ).bind(userId, workspaceId).first();
    return !!result;
  }
  
  async countByWorkspace(workspaceId: string): Promise<number> {
    const result = await this.db.prepare(
      'SELECT COUNT(*) as count FROM user_workspace WHERE workspace_id = ?'
    ).bind(workspaceId).first<{ count: number }>();
    return result?.count || 0;
  }
}