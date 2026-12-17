// Authentication endpoints
import { Hono } from 'hono';
import { zValidator } from '@hono/zod-validator';
import { HTTPException } from 'hono/http-exception';
import type { Env } from '../types/bindings';
import { AuthService } from '../services/auth-service';
import { authMiddleware, requireNotDemo } from '../middleware/auth';
import { rateLimiters } from '../middleware/rate-limit';
import { 
  LoginSchema, 
  RegisterSchema, 
  DemoLoginSchema,
  TokenResponseSchema,
  DemoUserResponseSchema,
  UserResponseSchema,
} from '../types/api';
import type { User } from '../types/models';

export const authRoutes = new Hono<{ Bindings: Env }>();

// Apply auth middleware to protected routes
authRoutes.use('/me', authMiddleware);

// POST /api/v1/auth/login
authRoutes.post(
  '/login',
  rateLimiters.auth,
  zValidator('json', LoginSchema),
  async (c) => {
    const { username, password } = c.req.valid('json');
    const authService = new AuthService(c.env);
    
    const user = await authService.authenticate(username, password);
    if (!user) {
      throw new HTTPException(401, { message: 'Credenciales incorrectas' });
    }
    
    const { token, expiresIn } = await authService.createAccessToken(user);
    
    return c.json({
      access_token: token,
      token_type: 'bearer',
      expires_in: expiresIn,
    });
  }
);

// POST /api/v1/auth/register
authRoutes.post(
  '/register',
  rateLimiters.register,
  zValidator('json', RegisterSchema),
  async (c) => {
    const data = c.req.valid('json');
    const authService = new AuthService(c.env);
    
    try {
      const { user } = await authService.register(data);
      
      return c.json({
        id: user.id,
        email: user.email,
        full_name: user.fullName,
        role: user.role,
        status: user.status,
        email_verified: user.emailVerified,
        created_at: user.createdAt,
      }, 201);
    } catch (error) {
      if (error instanceof Error) {
        if (error.message.includes('correo ya está registrado')) {
          throw new HTTPException(400, { message: error.message });
        }
        if (error.message.includes('slug del espacio de trabajo ya existe')) {
          throw new HTTPException(400, { message: error.message });
        }
      }
      throw error;
    }
  }
);

// POST /api/v1/auth/demo
authRoutes.post(
  '/demo',
  rateLimiters.demo,
  zValidator('json', DemoLoginSchema),
  async (c) => {
    const authService = new AuthService(c.env);
    const { token, expiresIn, user } = await authService.createDemoToken();
    
    return c.json({
      access_token: token,
      token_type: 'bearer',
      expires_in: expiresIn,
      user: {
        id: user.id,
        email: user.email,
        full_name: user.fullName,
        role: user.role,
        status: user.status,
        email_verified: user.emailVerified,
        created_at: user.createdAt,
      },
      is_demo: true,
    });
  }
);

// GET /api/v1/auth/me
authRoutes.get('/me', async (c) => {
  const user = c.get('user') as User;
  const isDemo = c.get('isDemo') as boolean;
  
  return c.json({
    id: user.id,
    email: user.email,
    full_name: user.fullName,
    role: user.role,
    status: user.status,
    email_verified: user.emailVerified,
    created_at: user.createdAt,
    is_demo: isDemo,
  });
});