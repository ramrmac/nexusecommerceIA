// JWT and Password Hash using Web Crypto API (Cloudflare Workers compatible)

export interface JWTPayload {
  sub: string;
  role?: string;
  workspaceId?: string;
  isDemo?: boolean;
  [key: string]: unknown;
}

/**
 * Base64URL encoding/decoding utilities
 */
function base64urlEncode(data: Uint8Array | string): string {
  const bytes = typeof data === 'string' ? new TextEncoder().encode(data) : data;
  return btoa(String.fromCharCode(...bytes))
    .replace(/\+/g, '-')
    .replace(/\//g, '_')
    .replace(/=/g, '');
}

function base64urlDecode(input: string): Uint8Array {
  const base64 = input.replace(/-/g, '+').replace(/_/g, '/');
  const padded = base64.padEnd(base64.length + (4 - (base64.length % 4)) % 4, '=');
  const binary = atob(padded);
  const bytes = new Uint8Array(binary.length);
  for (let i = 0; i < binary.length; i++) {
    bytes[i] = binary.charCodeAt(i);
  }
  return bytes;
}

/**
 * JWT Handler using Web Crypto API (HS256)
 */
export class JWTHandler {
  private key: CryptoKey | null = null;
  
  constructor(private secret: string) {}
  
  async init(): Promise<void> {
    if (this.key) return;
    const encoder = new TextEncoder();
    const keyData = encoder.encode(this.secret);
    this.key = await crypto.subtle.importKey(
      'raw',
      keyData,
      { name: 'HMAC', hash: 'SHA-256' },
      false,
      ['sign', 'verify']
    );
  }
  
  async createToken(payload: JWTPayload, expiresInSeconds: number): Promise<string> {
    await this.init();
    
    const header = { alg: 'HS256', typ: 'JWT' };
    const now = Math.floor(Date.now() / 1000);
    const fullPayload = { ...payload, iat: now, exp: now + expiresInSeconds };
    
    const headerB64 = base64urlEncode(JSON.stringify(header));
    const payloadB64 = base64urlEncode(JSON.stringify(fullPayload));
    const signingInput = `${headerB64}.${payloadB64}`;
    
    const signature = await crypto.subtle.sign(
      'HMAC',
      this.key!,
      new TextEncoder().encode(signingInput)
    );
    const sigB64 = base64urlEncode(new Uint8Array(signature));
    
    return `${signingInput}.${sigB64}`;
  }
  
  async verifyToken(token: string): Promise<JWTPayload | null> {
    await this.init();
    
    try {
      const parts = token.split('.');
      if (parts.length !== 3) return null;
      
      const [headerB64, payloadB64, sigB64] = parts;
      const signingInput = `${headerB64}.${payloadB64}`;
      const sigBytes = base64urlDecode(sigB64);
      
      const valid = await crypto.subtle.verify(
        'HMAC',
        this.key!,
        sigBytes,
        new TextEncoder().encode(signingInput)
      );
      
      if (!valid) return null;
      
      const payload = JSON.parse(new TextDecoder().decode(base64urlDecode(payloadB64))) as JWTPayload;
      
      // Check expiration
      if (payload.exp && payload.exp < Math.floor(Date.now() / 1000)) {
        return null;
      }
      
      return payload;
    } catch {
      return null;
    }
  }
}

/**
 * Password Hash using PBKDF2-SHA256 via Web Crypto API
 * Format: pbkdf2_sha256$iterations$saltBase64$hashBase64
 */
export class PasswordHash {
  private iterations = 100000;
  private keyLength = 256; // bits
  
  constructor(iterations?: number) {
    if (iterations) this.iterations = iterations;
  }
  
  async hash(password: string): Promise<string> {
    const encoder = new TextEncoder();
    const salt = crypto.getRandomValues(new Uint8Array(16));
    
    const passwordKey = await crypto.subtle.importKey(
      'raw',
      encoder.encode(password),
      'PBKDF2',
      false,
      ['deriveBits']
    );
    
    const derived = await crypto.subtle.deriveBits(
      {
        name: 'PBKDF2',
        hash: 'SHA-256',
        salt,
        iterations: this.iterations,
      },
      passwordKey,
      this.keyLength
    );
    
    const hashBytes = new Uint8Array(derived);
    const saltB64 = base64urlEncode(salt);
    const hashB64 = base64urlEncode(hashBytes);
    
    return `pbkdf2_sha256$${this.iterations}$${saltB64}$${hashB64}`;
  }
  
  async verify(password: string, hash: string): Promise<boolean> {
    // Only support pbkdf2_sha256 format (no bcrypt in Workers)
    if (!hash.startsWith('pbkdf2_sha256$')) {
      return false;
    }
    
    try {
      const [, iterationsStr, saltB64, hashB64] = hash.split('$');
      const iterations = parseInt(iterationsStr, 10);
      const salt = base64urlDecode(saltB64);
      const expectedHash = base64urlDecode(hashB64);
      
      const encoder = new TextEncoder();
      const passwordKey = await crypto.subtle.importKey(
        'raw',
        encoder.encode(password),
        'PBKDF2',
        false,
        ['deriveBits']
      );
      
      const derived = await crypto.subtle.deriveBits(
        {
          name: 'PBKDF2',
          hash: 'SHA-256',
          salt,
          iterations,
        },
        passwordKey,
        this.keyLength
      );
      
      const derivedBytes = new Uint8Array(derived);
      
      // Timing-safe comparison
      if (derivedBytes.length !== expectedHash.length) return false;
      let result = 0;
      for (let i = 0; i < derivedBytes.length; i++) {
        result |= derivedBytes[i] ^ expectedHash[i];
      }
      return result === 0;
    } catch {
      return false;
    }
  }
}

/**
 * Generate a random UUID v4 as 32-char hex string
 */
export function generateUUID(): string {
  const bytes = crypto.getRandomValues(new Uint8Array(16));
  // Set version (4) and variant bits
  bytes[6] = (bytes[6] & 0x0f) | 0x40;
  bytes[8] = (bytes[8] & 0x3f) | 0x80;
  return Array.from(bytes, b => b.toString(16).padStart(2, '0')).join('');
}

/**
 * Parse UUID from various formats to 32-char hex
 */
export function parseUUID(input: string | Uint8Array): string {
  if (input instanceof Uint8Array) {
    if (input.length === 16) {
      return Array.from(input, b => b.toString(16).padStart(2, '0')).join('');
    }
    throw new Error('Invalid UUID bytes length');
  }
  
  // Remove hyphens if present
  const clean = input.replace(/-/g, '');
  if (clean.length === 32 && /^[0-9a-f]{32}$/i.test(clean)) {
    return clean.toLowerCase();
  }
  throw new Error('Invalid UUID format');
}

/**
 * Convert 32-char hex UUID to standard format (8-4-4-4-12)
 */
export function formatUUID(hex: string): string {
  if (hex.length !== 32) throw new Error('Invalid hex length');
  return `${hex.slice(0, 8)}-${hex.slice(8, 12)}-${hex.slice(12, 16)}-${hex.slice(16, 20)}-${hex.slice(20)}`;
}

/**
 * Convert standard UUID to 32-char hex
 */
export function uuidToHex(uuid: string): string {
  return uuid.replace(/-/g, '').toLowerCase();
}

/**
 * Current timestamp in ISO 8601 UTC
 */
export function nowISO(): string {
  return new Date().toISOString();
}

/**
 * Timing-safe string comparison
 */
export function timingSafeEqual(a: string, b: string): boolean {
  if (a.length !== b.length) return false;
  let result = 0;
  for (let i = 0; i < a.length; i++) {
    result |= a.charCodeAt(i) ^ b.charCodeAt(i);
  }
  return result === 0;
}