// Nexus Affiliate Commerce AI - Página de autenticación
// Los endpoints de datos del backend requieren JWT (ver backend/app/api/v1/endpoints/auth).
// Esta página obtiene el token y lo persiste en localStorage para que apiClient lo envíe.
import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/Button';
import axios from 'axios';

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';

interface FormFields {
  email: string;
  password: string;
  fullName: string;
  workspaceSlug: string;
}

export function Login() {
  const navigate = useNavigate();
  const [isRegister, setIsRegister] = useState(false);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [form, setForm] = useState<FormFields>({
    email: '',
    password: '',
    fullName: '',
    workspaceSlug: '',
  });

  const handleChange = (key: keyof FormFields) => (e: React.ChangeEvent<HTMLInputElement>) => {
    setForm({ ...form, [key]: e.target.value });
    setError(null);
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    try {
      if (isRegister) {
        await axios.post(`${API_BASE_URL}/auth/register`, {
          email: form.email,
          password: form.password,
          full_name: form.fullName,
          workspace_slug: form.workspaceSlug || form.email.split('@')[0],
        });
        // Tras registrarse, se inicia sesión automáticamente
        await performLogin();
      } else {
        await performLogin();
      }
    } catch (err: any) {
      setError(
        err.response?.data?.detail || err.response?.data?.message || 'No se pudo completar la operación'
      );
    } finally {
      setLoading(false);
    }
  };

  const performLogin = async () => {
    const formData = new URLSearchParams();
    formData.append('username', form.email);
    formData.append('password', form.password);
    const res = await axios.post(`${API_BASE_URL}/auth/login`, formData, {
      headers: { 'Content-Type': 'application/x-www-form-urlencoded' },
    });
    const token = res.data.access_token;
    if (!token) throw new Error('El backend no devolvió un token de acceso');
    localStorage.setItem('nexus_auth_token', token);
    navigate('/dashboard', { replace: true });
  };

  const handleDemoLogin = async () => {
    setLoading(true);
    setError(null);
    try {
      const res = await axios.post(`${API_BASE_URL}/auth/demo`);
      const token = res.data.access_token;
      if (!token) throw new Error('El backend no devolvió un token de acceso');
      localStorage.setItem('nexus_auth_token', token);
      localStorage.setItem('nexus_demo_mode', 'true');
      navigate('/dashboard', { replace: true });
    } catch (err: any) {
      setError(
        err.response?.data?.detail || err.response?.data?.message || 'No se pudo acceder como invitado'
      );
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="min-h-screen bg-surface-container-lowest flex items-center justify-center p-gutter-lg">
      <div className="surface-elevated rounded-lg border border-outline-variant shadow-elevation-2 w-full max-w-md p-gutter-lg">
        <div className="flex items-center gap-gutter-sm mb-gutter-lg">
          <div className="w-10 h-10 rounded-md bg-primary-container flex items-center justify-center">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" aria-hidden="true">
              <path d="M12 2L2 7V17L12 22L22 17V7L12 2Z" stroke="#3F008E" strokeWidth="2" strokeLinejoin="round" />
              <path d="M12 2V22" stroke="#3F008E" strokeWidth="2" />
              <path d="M2 7L22 17" stroke="#3F008E" strokeWidth="2" />
              <path d="M22 7L2 17" stroke="#3F008E" strokeWidth="2" />
            </svg>
          </div>
          <h1 className="font-headline text-headline-lg text-on-surface">NEXUS</h1>
        </div>

        {error && (
          <div className="mb-gutter-md p-gutter-sm rounded-sm bg-error-container/20 border border-error-container/50 text-error text-body-sm">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="space-y-gutter-md">
          <div className="space-y-gutter-sm">
            <label className="font-label text-label-sm text-on-surface-variant">Correo electrónico</label>
            <input
              type="email"
              value={form.email}
              onChange={handleChange('email')}
              placeholder="tú@empresa.com"
              className="input-base"
              required
            />
          </div>
          <div className="space-y-gutter-sm">
            <label className="font-label text-label-sm text-on-surface-variant">Contraseña</label>
            <input
              type="password"
              value={form.password}
              onChange={handleChange('password')}
              placeholder="••••••••"
              className="input-base"
              required
            />
          </div>
          {isRegister && (
            <>
              <div className="space-y-gutter-sm">
                <label className="font-label text-label-sm text-on-surface-variant">Nombre completo</label>
                <input
                  type="text"
                  value={form.fullName}
                  onChange={handleChange('fullName')}
                  placeholder="Juan Pérez"
                  className="input-base"
                  required
                />
              </div>
              <div className="space-y-gutter-sm">
                <label className="font-label text-label-sm text-on-surface-variant">Slug del espacio de trabajo</label>
                <input
                  type="text"
                  value={form.workspaceSlug}
                  onChange={handleChange('workspaceSlug')}
                  placeholder="mi-empresa"
                  className="input-base"
                  required
                />
              </div>
            </>
          )}
          <Button variant="primary" type="submit" fullWidth isLoading={loading} disabled={loading}>
            {isRegister ? 'Crear cuenta' : 'Iniciar sesión'}
          </Button>
        </form>

        <p className="text-center text-body-sm text-on-surface-variant mt-gutter-md">
          {isRegister ? '¿Ya tienes cuenta?' : '¿No tienes cuenta?'}&nbsp;
          <button
            type="button"
            onClick={() => setIsRegister(!isRegister)}
            className="text-primary font-medium hover:underline bg-transparent border-none p-0 cursor-pointer"
          >
            {isRegister ? 'Inicia sesión' : 'Regístrate'}
          </button>
        </p>

        <div className="relative mt-gutter-lg">
          <div className="absolute inset-0 flex items-center" aria-hidden="true">
            <div className="w-full border-t border-outline-variant" />
          </div>
          <div className="relative flex justify-center text-sm">
            <span className="bg-surface-elevated px-gutter-sm text-on-surface-variant">
              O
            </span>
          </div>
        </div>

        <Button
          variant="secondary"
          fullWidth
          onClick={handleDemoLogin}
          disabled={loading}
          className="mt-gutter-md"
        >
          Explorar como invitado
        </Button>

        <p className="text-center text-body-xs text-on-surface-variant/60 mt-gutter-sm max-w-sm mx-auto">
          Estás utilizando la versión de demostración de Nexus.<br />
          Puedes explorar sus funcionalidades sin crear una cuenta.
        </p>
      </div>
    </div>
  );
}
