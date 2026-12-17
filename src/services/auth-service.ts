// Authentication Service - Business logic for auth
import type { Env } from '../types/bindings';
import { JWTHandler, PasswordHash, generateUUID, nowISO } from '../utils/crypto';
import { UserRepository } from '../db/repositories/user-repo';
import { WorkspaceRepository } from '../db/repositories/workspace-repo';
import type { User, UserRole, UserStatus, Workspace, JWTPayload } from '../types/models';

export class AuthService {
  private jwt: JWTHandler;
  private passwordHash: PasswordHash;
  private userRepo: UserRepository;
  private workspaceRepo: WorkspaceRepository;
  private tokenExpiryMinutes: number;
  
  constructor(env: Env) {
    this.jwt = new JWTHandler(env.JWT_SECRET);
    this.passwordHash = new PasswordHash();
    this.userRepo = new UserRepository(env.DB);
    this.workspaceRepo = new WorkspaceRepository(env.DB);
    this.tokenExpiryMinutes = parseInt(env.ACCESS_TOKEN_EXPIRE_MINUTES) || 30;
  }
  
  async authenticate(email: string, password: string): Promise<User | null> {
    const user = await this.userRepo.findByEmail(email);
    if (!user) return null;
    
    const valid = await this.passwordHash.verify(password, user.hashedPassword);
    if (!valid) return null;
    
    // Update last login
    await this.userRepo.update(user.id, { lastLogin: nowISO() });
    
    return user;
  }
  
  async register(data: {
    email: string;
    password: string;
    fullName: string;
    workspaceSlug?: string;
  }): Promise<{ user: User; workspace: Workspace }> {
    // Check if email exists
    const existing = await this.userRepo.findByEmail(data.email);
    if (existing) {
      throw new Error('El correo ya está registrado');
    }
    
    // Determine workspace slug
    const slug = data.workspaceSlug || data.email.split('@')[0];
    
    // Check if slug exists
    const existingWs = await this.workspaceRepo.findBySlug(slug);
    if (existingWs) {
      throw new Error('El slug del espacio de trabajo ya existe');
    }
    
    // Hash password
    const hashedPassword = await this.passwordHash.hash(data.password);
    
    // Create user
    const user = await this.userRepo.create({
      email: data.email,
      hashedPassword,
      fullName: data.fullName,
      role: UserRole.ADMIN,
      status: UserStatus.ACTIVE,
      emailVerified: true,
    });
    
    // Create workspace
    const workspace = await this.workspaceRepo.create({
      name: `Espacio de ${data.fullName}`,
      slug,
      ownerId: user.id,
    });
    
    // Associate user with workspace
    await this.userRepo.addToWorkspace(user.id, workspace.id);
    
    return { user, workspace };
  }
  
  async createDemoToken(): Promise<{ token: string; expiresIn: number; user: User }> {
    const demoUser: User = {
      id: '00000000000000000000000000000001',
      email: 'demo@nexus.local',
      hashedPassword: '',
      fullName: 'Usuario Demo',
      role: UserRole.VIEWER,
      status: UserStatus.ACTIVE,
      permissions: [],
      emailVerified: true,
      isDeleted: false,
      createdAt: '2024-01-01T00:00:00.000Z',
      updatedAt: '2024-01-01T00:00:00.000Z',
    };
    
    const expiresIn = this.tokenExpiryMinutes * 60;
    const token = await this.jwt.createToken(
      { 
        sub: demoUser.email, 
        is_demo: true, 
        role: demoUser.role 
      },
      expiresIn
    );
    
    return { token, expiresIn, user: demoUser };
  }
  
  async createAccessToken(user: User, isDemo = false): Promise<{ token: string; expiresIn: number }> {
    const expiresIn = this.tokenExpiryMinutes * 60;
    const payload: JWTPayload = {
      sub: user.email,
      role: user.role,
      workspaceId: user.workspaceId,
    };
    
    if (isDemo) {
      payload.is_demo = true;
    }
    
    const token = await this.jwt.createToken(payload, expiresIn);
    return { token, expiresIn };
  }
  
  async verifyToken(token: string): Promise<JWTPayload | null> {
    return this.jwt.verifyToken(token);
  }
  
  async hashPassword(password: string): Promise<string> {
    return this.passwordHash.hash(password);
  }
  
  async verifyPassword(password: string, hash: string): Promise<boolean> {
    return this.passwordHash.verify(password, hash);
  }
  
  async changePassword(userId: string, currentPassword: string, newPassword: string): Promise<boolean> {
    const user = await this.userRepo.findById(userId);
    if (!user) return false;
    
    const valid = await this.passwordHash.verify(currentPassword, user.hashedPassword);
    if (!valid) return false;
    
    const newHash = await this.passwordHash.hash(newPassword);
    await this.userRepo.updatePassword(userId, newHash);
    return true;
  }
  
  async getProfile(userId: string): Promise<User | null> {
    return this.userRepo.findById(userId);
  }
}