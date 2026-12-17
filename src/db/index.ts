// D1 Database connection and query helpers
import type { D1Database, D1PreparedStatement, D1Result } from '@cloudflare/workers-types';
import { generateUUID, nowISO, parseUUID } from '../utils/crypto';

export interface DBUser {
  id: string; // 32-char hex
  email: string;
  hashed_password: string;
  full_name: string;
  avatar_url: string | null;
  role: string;
  status: string;
  permissions: string; // JSON
  last_login: string | null;
  email_verified: number; // 0/1
  is_deleted: number; // 0/1
  deleted_at: string | null;
  created_at: string;
  updated_at: string;
}

export interface DBWorkspace {
  id: string;
  name: string;
  slug: string;
  description: string | null;
  logo_url: string | null;
  settings: string; // JSON
  is_active: number;
  owner_id: string;
  created_at: string;
  updated_at: string;
}

export interface DBUserWorkspace {
  user_id: string;
  workspace_id: string;
}

// Row mappers
export function mapUser(row: DBUser) {
  return {
    id: row.id,
    email: row.email,
    hashedPassword: row.hashed_password,
    fullName: row.full_name,
    avatarUrl: row.avatar_url,
    role: row.role,
    status: row.status,
    permissions: JSON.parse(row.permissions || '[]'),
    lastLogin: row.last_login,
    emailVerified: row.email_verified === 1,
    isDeleted: row.is_deleted === 1,
    deletedAt: row.deleted_at,
    createdAt: row.created_at,
    updatedAt: row.updated_at,
  };
}

export function mapWorkspace(row: DBWorkspace) {
  return {
    id: row.id,
    name: row.name,
    slug: row.slug,
    description: row.description,
    logoUrl: row.logo_url,
    settings: JSON.parse(row.settings || '{}'),
    isActive: row.is_active === 1,
    ownerId: row.owner_id,
    createdAt: row.created_at,
    updatedAt: row.updated_at,
  };
}

// Query builder helpers
export class QueryBuilder {
  private sql: string[] = [];
  private params: unknown[] = [];
  
  select(columns: string | string[]): this {
    const cols = Array.isArray(columns) ? columns.join(', ') : columns;
    this.sql.push(`SELECT ${cols}`);
    return this;
  }
  
  from(table: string): this {
    this.sql.push(`FROM ${table}`);
    return this;
  }
  
  where(condition: string, ...values: unknown[]): this {
    this.sql.push(`WHERE ${condition}`);
    this.params.push(...values);
    return this;
  }
  
  and(condition: string, ...values: unknown[]): this {
    this.sql.push(`AND ${condition}`);
    this.params.push(...values);
    return this;
  }
  
  or(condition: string, ...values: unknown[]): this {
    this.sql.push(`OR ${condition}`);
    this.params.push(...values);
    return this;
  }
  
  orderBy(column: string, direction: 'ASC' | 'DESC' = 'DESC'): this {
    this.sql.push(`ORDER BY ${column} ${direction}`);
    return this;
  }
  
  limit(limit: number, offset?: number): this {
    this.sql.push(`LIMIT ${limit}`);
    if (offset !== undefined) {
      this.sql.push(`OFFSET ${offset}`);
    }
    return this;
  }
  
  build(): { sql: string; params: unknown[] } {
    return { sql: this.sql.join(' '), params: this.params };
  }
}

// Pagination helper
export interface PaginatedResult<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}

export async function paginate<T>(
  db: D1Database,
  baseQuery: QueryBuilder,
  countQuery: QueryBuilder,
  page: number,
  pageSize: number,
  mapper: (row: unknown) => T
): Promise<PaginatedResult<T>> {
  // Get total count
  const { sql: countSql, params: countParams } = countQuery.build();
  const countResult = await db.prepare(countSql).bind(...countParams).first<{ count: number }>();
  const total = countResult?.count || 0;
  
  // Get page data
  const { sql, params } = baseQuery
    .limit(pageSize, (page - 1) * pageSize)
    .build();
  const result = await db.prepare(sql).bind(...params).all();
  
  return {
    items: (result.results || []).map(mapper),
    total,
    page,
    pageSize,
    totalPages: Math.ceil(total / pageSize),
  };
}

// Transaction helper
export async function withTransaction<T>(
  db: D1Database,
  fn: (tx: D1Database) => Promise<T>
): Promise<T> {
  // D1 doesn't have explicit transactions in the same way
  // but we can use batch for atomic operations
  return fn(db);
}

// Common query patterns
export async function findById<T>(
  db: D1Database,
  table: string,
  id: string,
  mapper: (row: unknown) => T
): Promise<T | null> {
  const result = await db.prepare(`SELECT * FROM ${table} WHERE id = ?`).bind(id).first();
  return result ? mapper(result) : null;
}

export async function findByEmail<T>(
  db: D1Database,
  email: string,
  mapper: (row: unknown) => T
): Promise<T | null> {
  const result = await db.prepare('SELECT * FROM users WHERE email = ?').bind(email).first();
  return result ? mapper(result) : null;
}

export async function findUserWorkspaces(db: D1Database, userId: string): Promise<string[]> {
  const result = await db.prepare('SELECT workspace_id FROM user_workspace WHERE user_id = ?').bind(userId).all();
  return (result.results || []).map((r: unknown) => (r as { workspace_id: string }).workspace_id);
}

export async function isWorkspaceMember(db: D1Database, userId: string, workspaceId: string): Promise<boolean> {
  const result = await db.prepare(
    'SELECT 1 FROM user_workspace WHERE user_id = ? AND workspace_id = ?'
  ).bind(userId, workspaceId).first();
  return !!result;
}

export async function isWorkspaceAdmin(db: D1Database, userId: string, workspaceId: string): Promise<boolean> {
  const result = await db.prepare(
    'SELECT 1 FROM workspaces WHERE id = ? AND owner_id = ?'
  ).bind(workspaceId, userId).first();
  return !!result;
}

// Soft delete helper
export async function softDelete(db: D1Database, table: string, id: string): Promise<boolean> {
  const result = await db.prepare(
    `UPDATE ${table} SET is_deleted = 1, deleted_at = ?, updated_at = ? WHERE id = ? AND is_deleted = 0`
  ).bind(nowISO(), nowISO(), id).run();
  return ((result as any).changes || 0) > 0;
}

// JSON helpers for D1
export function jsonValue(obj: unknown): string {
  return JSON.stringify(obj);
}

export function parseJson<T>(json: string | null): T {
  if (!json) return {} as T;
  try {
    return JSON.parse(json);
  } catch {
    return {} as T;
  }
}