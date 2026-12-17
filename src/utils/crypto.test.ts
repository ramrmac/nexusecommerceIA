// Unit tests for crypto utilities
import { describe, it, expect, beforeAll } from 'vitest';
import { JWTHandler, PasswordHash, generateUUID, parseUUID, formatUUID, uuidToHex, nowISO } from './crypto';

describe('crypto utilities', () => {
  let jwt: JWTHandler;
  let passwordHash: PasswordHash;
  const testSecret = 'test-secret-key-for-testing-purposes-only';
  
  beforeAll(() => {
    jwt = new JWTHandler(testSecret);
    passwordHash = new PasswordHash(1000); // Lower iterations for faster tests
  });
  
  describe('JWTHandler', () => {
    it('should create and verify a valid token', async () => {
      const payload = { sub: 'test@example.com', role: 'admin', workspaceId: 'ws-123' };
      const token = await jwt.createToken(payload, 3600);
      
      expect(token).toBeDefined();
      expect(token.split('.').length).toBe(3);
      
      const verified = await jwt.verifyToken(token);
      expect(verified).not.toBeNull();
      expect(verified?.sub).toBe(payload.sub);
      expect(verified?.role).toBe(payload.role);
      expect(verified?.workspaceId).toBe(payload.workspaceId);
    });
    
    it('should reject expired token', async () => {
      const payload = { sub: 'test@example.com' };
      // Create token with negative expiration (already expired)
      const token = await jwt.createToken(payload, -1);
      
      const verified = await jwt.verifyToken(token);
      expect(verified).toBeNull();
    });
    
    it('should reject tampered token', async () => {
      const payload = { sub: 'test@example.com' };
      const token = await jwt.createToken(payload, 3600);
      
      // Tamper with the payload
      const parts = token.split('.');
      const tampered = `${parts[0]}.${parts[1]}tampered.${parts[2]}`;
      
      const verified = await jwt.verifyToken(tampered);
      expect(verified).toBeNull();
    });
    
    it('should reject malformed token', async () => {
      const verified = await jwt.verifyToken('invalid.token');
      expect(verified).toBeNull();
      
      const verified2 = await jwt.verifyToken('not.a.jwt.token.here');
      expect(verified2).toBeNull();
    });
    
    it('should handle demo token payload', async () => {
      const payload = { sub: 'demo@nexus.local', is_demo: true, role: 'viewer' };
      const token = await jwt.createToken(payload, 3600);
      
      const verified = await jwt.verifyToken(token);
      expect(verified).not.toBeNull();
      expect(verified?.is_demo).toBe(true);
    });
  });
  
  describe('PasswordHash', () => {
    it('should hash and verify password', async () => {
      const password = 'MySecurePassword123!';
      const hash = await passwordHash.hash(password);
      
      expect(hash).toBeDefined();
      expect(hash.startsWith('pbkdf2_sha256$')).toBe(true);
      
      const valid = await passwordHash.verify(password, hash);
      expect(valid).toBe(true);
    });
    
    it('should reject incorrect password', async () => {
      const password = 'MySecurePassword123!';
      const hash = await passwordHash.hash(password);
      
      const valid = await passwordHash.verify('WrongPassword', hash);
      expect(valid).toBe(false);
    });
    
    it('should reject non-pbkdf2 hashes', async () => {
      const valid = await passwordHash.verify('password', 'bcrypt$hash');
      expect(valid).toBe(false);
    });
    
    it('should produce different hashes for same password', async () => {
      const password = 'MySecurePassword123!';
      const hash1 = await passwordHash.hash(password);
      const hash2 = await passwordHash.hash(password);
      
      expect(hash1).not.toBe(hash2);
      
      // Both should verify
      expect(await passwordHash.verify(password, hash1)).toBe(true);
      expect(await passwordHash.verify(password, hash2)).toBe(true);
    });
  });
  
  describe('UUID utilities', () => {
    it('should generate valid UUID v4', () => {
      const uuid = generateUUID();
      
      expect(uuid).toHaveLength(32);
      expect(uuid).toMatch(/^[0-9a-f]{32}$/);
      
      // Check version bits (4xxx)
      expect(parseInt(uuid[12], 16)).toBe(4);
      
      // Check variant bits (8/9/a/b)
      const variant = parseInt(uuid[16], 16);
      expect(variant >= 8 && variant <= 11).toBe(true);
    });
    
    it('should generate unique UUIDs', () => {
      const uuids = new Set<string>();
      for (let i = 0; i < 100; i++) {
        uuids.add(generateUUID());
      }
      expect(uuids.size).toBe(100);
    });
    
    it('should parse UUID from hex string', () => {
      const hex = '1234567890abcdef1234567890abcdef';
      const parsed = parseUUID(hex);
      expect(parsed).toBe(hex);
    });
    
    it('should parse UUID from standard format', () => {
      const standard = '12345678-90ab-cdef-1234-567890abcdef';
      const parsed = parseUUID(standard);
      expect(parsed).toBe('1234567890abcdef1234567890abcdef');
    });
    
    it('should parse UUID from Uint8Array', () => {
      const bytes = new Uint8Array([
        0x12, 0x34, 0x56, 0x78, 0x90, 0xab, 0xcd, 0xef,
        0x12, 0x34, 0x56, 0x78, 0x90, 0xab, 0xcd, 0xef
      ]);
      const parsed = parseUUID(bytes);
      expect(parsed).toBe('1234567890abcdef1234567890abcdef');
    });
    
    it('should format UUID to standard format', () => {
      const hex = '1234567890abcdef1234567890abcdef';
      const formatted = formatUUID(hex);
      expect(formatted).toBe('12345678-90ab-cdef-1234-567890abcdef');
    });
    
    it('should convert standard UUID to hex', () => {
      const standard = '12345678-90ab-cdef-1234-567890abcdef';
      const hex = uuidToHex(standard);
      expect(hex).toBe('1234567890abcdef1234567890abcdef');
    });
  });
  
  describe('nowISO', () => {
    it('should return valid ISO 8601 timestamp', () => {
      const timestamp = nowISO();
      expect(timestamp).toMatch(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\.\d{3}Z$/);
      
      // Should be parseable
      const date = new Date(timestamp);
      expect(date.toISOString()).toBe(timestamp);
    });
  });
});