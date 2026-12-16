// Nexus Affiliate Commerce AI - Main Layout

import { useState, useEffect } from 'react';
import { Outlet, NavLink, useLocation, useNavigate } from 'react-router-dom';
import { clsx } from 'clsx';
import { Icon } from '../components/ui/Icon';
import { StatusBadge } from '../components/ui/StatusBadge';
import { useSidebar, useKeyboardShortcut } from '../hooks';
import type { SidebarGroup } from '../types';

const sidebarGroups: SidebarGroup[] = [
  {
    id: 'workspace',
    label: 'Workspace',
    items: [
      { id: 'overview', label: 'Overview', route: '/dashboard', icon: 'dashboard' },
      { id: 'activity', label: 'Centro de actividad', route: '/activity', icon: 'timeline' },
      { id: 'notifications', label: 'Notificaciones', route: '/notifications', icon: 'notifications', badge: 3, badgeColor: 'warning' },
    ],
  },
  {
    id: 'intelligence',
    label: 'Inteligencia comercial',
    items: [
      { id: 'market-intelligence', label: 'Market Intelligence', route: '/market-intelligence', icon: 'insights' },
      { id: 'niches', label: 'Investigación de nichos', route: '/market-intelligence/niches', icon: 'search' },
      { id: 'competitors', label: 'Competencia', route: '/market-intelligence/competitors', icon: 'business_center' },
      { id: 'opportunities', label: 'Oportunidades', route: '/market-intelligence/opportunities', icon: 'trending_up' },
    ],
  },
  {
    id: 'affiliates',
    label: 'Afiliados y productos',
    items: [
      { id: 'product-discovery', label: 'Product Discovery', route: '/products', icon: 'shopping_cart' },
      { id: 'catalog', label: 'Catálogo', route: '/products/catalog', icon: 'inventory' },
      { id: 'networks', label: 'Redes de afiliados', route: '/products/networks', icon: 'hub' },
      { id: 'evaluation', label: 'Evaluación de productos', route: '/products/evaluation', icon: 'assessment' },
    ],
  },
  {
    id: 'sales',
    label: 'Ventas y marketing',
    items: [
      { id: 'pipeline', label: 'Sales Pipeline', route: '/pipeline', icon: 'trending_up' },
      { id: 'campaigns', label: 'Campañas', route: '/campaigns', icon: 'campaign' },
      { id: 'landing-pages', label: 'Landing Pages', route: '/landing-pages', icon: 'web' },
      { id: 'funnels', label: 'Embudos de conversión', route: '/funnels', icon: 'funnel_chart' },
    ],
  },
  {
    id: 'automation',
    label: 'Automatización',
    items: [
      { id: 'agents', label: 'AI Agents', route: '/agents', icon: 'smart_toy', badge: '●', badgeColor: 'success' },
      { id: 'workflows', label: 'Workflows', route: '/workflows', icon: 'bolt' },
      { id: 'automations', label: 'Automatizaciones', route: '/automations', icon: 'automation' },
      { id: 'scheduled-tasks', label: 'Tareas programadas', route: '/scheduled-tasks', icon: 'schedule' },
    ],
  },
  {
    id: 'support',
    label: 'Atención al cliente',
    items: [
      { id: 'conversations', label: 'Conversations', route: '/conversations', icon: 'chat', badge: '12', badgeColor: 'secondary' },
      { id: 'chatbots', label: 'Chatbots', route: '/chatbots', icon: 'android' },
      { id: 'whatsapp', label: 'WhatsApp', route: '/whatsapp', icon: 'phone_android' },
      { id: 'contacts', label: 'Contactos y prospectos', route: '/contacts', icon: 'people' },
    ],
  },
  {
    id: 'payments',
    label: 'Pagos',
    items: [
      { id: 'payments', label: 'Pey / CoDi', route: '/payments', icon: 'account_balance' },
      { id: 'transactions', label: 'Transacciones', route: '/payments/transactions', icon: 'receipt' },
      { id: 'webhooks', label: 'Webhooks', route: '/payments/webhooks', icon: 'webhook' },
      { id: 'reconciliation', label: 'Conciliación', route: '/payments/reconciliation', icon: 'sync' },
    ],
  },
  {
    id: 'analytics',
    label: 'Inteligencia y reportes',
    items: [
      { id: 'analytics', label: 'Analytics', route: '/analytics', icon: 'analytics' },
      { id: 'conversions', label: 'Conversiones', route: '/analytics/conversions', icon: 'check_circle' },
      { id: 'performance', label: 'Rendimiento', route: '/analytics/performance', icon: 'show_chart' },
      { id: 'reports', label: 'Informes', route: '/analytics/reports', icon: 'description' },
    ],
  },
  {
    id: 'admin',
    label: 'Administración',
    items: [
      { id: 'integrations', label: 'Integraciones', route: '/admin/integrations', icon: 'integration_instructions' },
      { id: 'users', label: 'Usuarios y permisos', route: '/admin/users', icon: 'group' },
      { id: 'settings', label: 'Configuración', route: '/admin/settings', icon: 'settings' },
      { id: 'audit', label: 'Auditoría', route: '/admin/audit', icon: 'history' },
    ],
  },
];

export function MainLayout() {
  const { isOpen, isMobile, toggle, close } = useSidebar();
  const location = useLocation();
  const navigate = useNavigate();
  const [searchOpen, setSearchOpen] = useState(false);
  const [notificationsOpen, setNotificationsOpen] = useState(false);
  const isDemo = localStorage.getItem('nexus_demo_mode') === 'true';

  // Close sidebar on route change in mobile
  useEffect(() => {
    if (isMobile) close();
  }, [location.pathname, isMobile, close]);

  // Global search shortcut (Cmd/Ctrl + K)
  useKeyboardShortcut('k', () => {
    setSearchOpen(true);
  }, { meta: true, ctrl: true });

  const userProfile = isDemo
    ? {
        initials: 'UD',
        name: 'Usuario Demo',
        email: 'demo@nexus.local',
        role: 'Solo lectura (Demo)',
      }
    : {
        initials: 'ER',
        name: 'Elena Ríos',
        email: 'elena.rios@nexus.ai',
        role: 'Ops Lead',
      };

  const demoBanner = isDemo ? (
    <div className="fixed bottom-4 right-4 z-50 animate-slide-in-right" role="status" aria-live="polite">
      <div className="surface-elevated-2 border border-warning/50 bg-warning-container/90 rounded-lg shadow-elevation-3 p-gutter-md max-w-sm flex items-start gap-gutter-sm">
        <Icon name="info" className="text-warning flex-shrink-0 mt-0.5" aria-hidden="true" size={20} />
        <div className="flex-1 min-w-0">
          <p className="font-label text-label-sm text-on-warning-container">MODO DEMOSTRACIÓN</p>
          <p className="font-body text-body-sm text-on-warning-container/80 mt-0.5">
            Estás explorando Nexus con permisos limitados. Algunas operaciones están deshabilitadas.
          </p>
          <button
            type="button"
            onClick={() => {
              localStorage.removeItem('nexus_demo_mode');
              localStorage.removeItem('nexus_auth_token');
              navigate('/login', { replace: true });
            }}
            className="mt-gutter-sm font-body text-body-sm text-warning-container hover:underline bg-transparent border-none p-0 cursor-pointer"
          >
            Volver al login
          </button>
        </div>
      </div>
    </div>
  ) : null;

  return (
    <div className="min-h-screen bg-background flex">
      {/* Sidebar */}
      <aside
        className={clsx(
          'fixed lg:static inset-y-0 left-0 z-40 w-64 bg-surface-container-lowest border-r border-outline-variant transition-transform duration-300 ease-out-cubic flex flex-col',
          isMobile && !isOpen && '-translate-x-full',
          isMobile && isOpen && 'translate-x-0'
        )}
        aria-label="Navegación principal"
      >
        {/* Brand */}
        <div className="flex items-center gap-gutter-md p-gutter-md border-b border-outline-variant">
          <div className="w-10 h-10 rounded-md bg-primary-container flex items-center justify-center flex-shrink-0">
            <svg width="24" height="24" viewBox="0 0 24 24" fill="none" xmlns="http://www.w3.org/2000/svg" aria-hidden="true">
              <path d="M12 2L2 7V17L12 22L22 17V7L12 2Z" stroke="#3F008E" strokeWidth="2" strokeLinejoin="round"/>
              <path d="M12 2V22" stroke="#3F008E" strokeWidth="2"/>
              <path d="M2 7L22 17" stroke="#3F008E" strokeWidth="2"/>
              <path d="M22 7L2 17" stroke="#3F008E" strokeWidth="2"/>
            </svg>
          </div>
          <div className="flex-1 min-w-0">
            <h1 className="font-headline text-headline-md text-on-surface truncate">NEXUS</h1>
            <p className="font-body text-body-sm text-on-surface-variant truncate">Affiliate Commerce AI</p>
          </div>
        </div>

        {/* Navigation */}
        <nav className="flex-1 overflow-y-auto p-gutter-sm space-y-gutter-xs" role="navigation" aria-label="Menú principal">
          {sidebarGroups.map((group) => (
            <div key={group.id} className="space-y-gutter-xs">
              <h2 className="px-gutter-md py-gutter-xs font-label text-label-sm text-on-surface-variant uppercase tracking-wider">
                {group.label}
              </h2>
              {group.items.map((item) => {
                return (
                  <NavLink
                    key={item.id}
                    to={item.route}
                    className={({ isActive: active }) => clsx(
                      'flex items-center gap-gutter-md px-gutter-md py-gutter-sm rounded-sm transition-colors duration-state-change',
                      'hover:bg-surface-container-high',
                      active
                        ? 'bg-surface-container-high text-primary font-medium'
                        : 'text-on-surface-variant hover:text-on-surface',
                      isMobile && 'lg:hidden'
                    )}
                    onClick={close}
                    title={item.label}
                  >
                    <Icon name={item.icon} className="text-lg flex-shrink-0" aria-hidden="true" size={20} />
                    <span className="font-body text-body-md truncate flex-1">{item.label}</span>
                    {item.badge && (
                      <StatusBadge
                        variant={typeof item.badge === 'string' && item.badge.startsWith('●') ? 'dot' : 'numeric'}
                        dotColor={(item.badgeColor || 'status') as 'success' | 'warning' | 'error' | 'status'}
                        showDot={typeof item.badge === 'string' && item.badge.startsWith('●')}
                      >
                        {typeof item.badge === 'string' && item.badge.startsWith('●') ? '' : item.badge}
                      </StatusBadge>
                    )}
                  </NavLink>
                );
              })}
            </div>
          ))}
        </nav>

        {/* Footer */}
        <div className="p-gutter-md border-t border-outline-variant">
          <div className="flex items-center gap-gutter-md p-gutter-sm rounded-md bg-surface-container-low">
            <div className="w-8 h-8 rounded-full bg-primary-container flex items-center justify-center flex-shrink-0">
              <span className="font-title text-title-md text-on-primary-container">{userProfile.initials}</span>
            </div>
            <div className="flex-1 min-w-0">
              <p className="font-label text-label-sm text-on-surface truncate">{userProfile.name}</p>
              <p className="font-body text-body-sm text-on-surface-variant truncate">{userProfile.role}</p>
            </div>
          </div>
        </div>
      </aside>

      {/* Mobile sidebar backdrop */}
      {isMobile && isOpen && (
        <div
          className="fixed inset-0 z-30 bg-surface-dim/80 lg:hidden animate-fade-in"
          onClick={close}
          aria-hidden="true"
        />
      )}

      {/* Main content */}
      <div className="flex-1 flex flex-col min-w-0 lg:ml-64">
        {/* Topbar */}
        <header className="sticky top-0 z-30 h-14 bg-surface-container-lowest border-b border-outline-variant flex items-center gap-gutter-md px-gutter-md lg:px-gutter-lg">
          {/* Mobile menu button */}
          <button
            type="button"
            onClick={toggle}
            className="btn-icon lg:hidden text-on-surface-variant hover:text-on-surface"
            aria-label={isOpen ? 'Cerrar menú' : 'Abrir menú'}
            aria-expanded={isOpen}
          >
            <Icon name={isOpen ? 'close' : 'menu'} aria-hidden="true" />
          </button>

          {/* Global search */}
          <div className="relative flex-1 max-w-xl">
            <button
              type="button"
              onClick={() => setSearchOpen(true)}
              className="w-full flex items-center gap-gutter-sm px-gutter-md py-gutter-xs bg-surface-container-low border border-outline-variant rounded-sm text-on-surface-variant hover:border-primary hover:text-on-surface transition-colors duration-state-change"
              aria-label="Buscar globalmente (⌘K)"
            >
              <Icon name="search" className="text-on-surface-variant" aria-hidden="true" />
              <span className="font-body text-body-md flex-1 text-left">Buscar nichos, productos, prospectos, transacciones…</span>
              <kbd className="font-mono text-mono-sm px-gutter-xs py-gutter-xs bg-surface-container-high rounded-sm border border-outline-variant">⌘K</kbd>
            </button>
          </div>

          {/* Demo badge */}
          {isDemo && (
            <StatusBadge variant="warning" className="hidden sm:inline-flex" showDot dotColor="warning">
              MODO DEMO
            </StatusBadge>
          )}

          {/* Notifications */}
          <div className="relative">
            <button
              type="button"
              onClick={() => setNotificationsOpen(!notificationsOpen)}
              className="btn-icon relative text-on-surface-variant hover:text-on-surface"
              aria-label="Notificaciones"
              aria-expanded={notificationsOpen}
            >
              <Icon name="notifications" aria-hidden="true" />
              <span className="absolute -top-1 -right-1 w-4 h-4 bg-error rounded-full font-label text-label-xs text-on-error flex items-center justify-center">3</span>
            </button>

            {notificationsOpen && (
              <div className="absolute right-0 top-full mt-gutter-sm w-80 surface-elevated-2 rounded-lg shadow-elevation-3 border border-outline-variant animate-fade-in z-50">
                <div className="p-gutter-md border-b border-outline-variant flex items-center justify-between">
                  <h3 className="font-title text-title-md text-on-surface">Notificaciones</h3>
                  <button type="button" className="btn-icon text-on-surface-variant" aria-label="Cerrar">
                      <Icon name="close" aria-hidden="true" />
                  </button>
                </div>
                <div className="max-h-96 overflow-y-auto">
                  <div className="p-gutter-md text-center text-on-surface-variant font-body text-body-sm">
                    Próximamente: centro de notificaciones
                  </div>
                </div>
              </div>
            )}
          </div>

          {/* User profile */}
          <div className="flex items-center gap-gutter-md ml-gutter-md">
            <button
              type="button"
              className="flex items-center gap-gutter-sm p-gutter-xs rounded-md hover:bg-surface-container-high transition-colors duration-state-change"
              aria-label="Menú de usuario"
            >
              <div className="w-8 h-8 rounded-full bg-primary-container flex items-center justify-center">
                <span className="font-title text-title-md text-on-primary-container">{userProfile.initials}</span>
              </div>
              <div className="hidden md:block text-left">
                <p className="font-label text-label-sm text-on-surface">{userProfile.name}</p>
                <p className="font-body text-body-sm text-on-surface-variant">{userProfile.role}</p>
              </div>
              <Icon name="expand_more" className="text-on-surface-variant hidden md:block" aria-hidden="true" />
            </button>
            <button
              type="button"
              onClick={() => {
                localStorage.removeItem('nexus_auth_token');
                navigate('/login', { replace: true });
              }}
              className="ml-gutter-md p-gutter-xs rounded-md hover:bg-surface-container-high transition-colors duration-state-change"
              aria-label="Cerrar sesión"
            >
              <Icon name="logout" aria-hidden="true" size={18} />
              <span className="hidden sm:inline font-body text-body-sm text-on-surface-variant">Cerrar sesión</span>
            </button>
          </div>
        </header>

        {/* Page content */}
        <main className="flex-1 p-gutter-lg overflow-auto" role="main">
          <Outlet />
        </main>
        {demoBanner}
      </div>

      {/* Global Search Modal */}
      {searchOpen && (
        <div className="fixed inset-0 z-50 flex items-start justify-center pt-20 lg:pt-32 animate-fade-in" role="dialog" aria-modal="true" aria-label="Búsqueda global">
          <div className="absolute inset-0 bg-surface-dim/80 backdrop-blur-sm" onClick={() => setSearchOpen(false)} />
          <div className="relative w-full max-w-2xl mx-gutter-md surface-elevated-2 rounded-lg shadow-elevation-3 border border-outline-variant animate-slide-in-right">
            <div className="p-gutter-md border-b border-outline-variant flex items-center gap-gutter-md">
              <Icon name="search" className="text-on-surface-variant" aria-hidden="true" />
              <input
                type="search"
                placeholder="Buscar nichos, productos, prospectos, transacciones…"
                className="flex-1 bg-transparent border-none outline-none text-on-surface font-body text-body-md placeholder-on-surface-variant"
                autoFocus
                aria-label="Búsqueda global"
              />
              <kbd className="font-mono text-mono-sm px-gutter-xs py-gutter-xs bg-surface-container-high rounded-sm border border-outline-variant">Esc</kbd>
            </div>
            <div className="p-gutter-md max-h-96 overflow-y-auto">
              <div className="space-y-gutter-md">
                <div>
                  <h4 className="font-label text-label-sm text-on-surface-variant uppercase tracking-wider mb-gutter-sm">Resultados recientes</h4>
                  <div className="space-y-gutter-xs">
                    <button className="w-full text-left p-gutter-sm rounded-md hover:bg-surface-container-high transition-colors flex items-center gap-gutter-md">
                      <Icon name="insights" className="text-primary" aria-hidden="true" size={18} />
                      <span className="font-body text-body-md">Nicho: Suplementos para gamers</span>
                    </button>
                    <button className="w-full text-left p-gutter-sm rounded-md hover:bg-surface-container-high transition-colors flex items-center gap-gutter-md">
                      <Icon name="shopping_cart" className="text-primary" aria-hidden="true" size={18} />
                      <span className="font-body text-body-md">Producto: Teclado Mecánico RGB Pro</span>
                    </button>
                    <button className="w-full text-left p-gutter-sm rounded-md hover:bg-surface-container-high transition-colors flex items-center gap-gutter-md">
                      <Icon name="person" className="text-primary" aria-hidden="true" size={18} />
                      <span className="font-body text-body-md">Prospecto: Carlos Mendoza</span>
                    </button>
                    <button className="w-full text-left p-gutter-sm rounded-md hover:bg-surface-container-high transition-colors flex items-center gap-gutter-md">
                      <Icon name="receipt" className="text-primary" aria-hidden="true" size={18} />
                      <span className="font-body text-body-md">Transacción: PEY-2024-001234</span>
                    </button>
                  </div>
                </div>
                <div>
                  <h4 className="font-label text-label-sm text-on-surface-variant uppercase tracking-wider mb-gutter-sm">Acciones rápidas</h4>
                  <div className="grid grid-cols-2 gap-gutter-sm">
                    {[
                      { icon: 'add', label: 'Nuevo prospecto', href: '/pipeline' },
                      { icon: 'shopping_cart', label: 'Buscar producto', href: '/products' },
                      { icon: 'insights', label: 'Analizar nicho', href: '/market-intelligence' },
                      { icon: 'bolt', label: 'Crear workflow', href: '/workflows' },
                    ].map((action) => (
                      <button
                        key={action.label}
                        className="p-gutter-md rounded-md border border-outline-variant hover:border-primary hover:bg-surface-container-high transition-colors flex flex-col items-center gap-gutter-xs"
                      >
                        <Icon name={action.icon} className="text-primary" aria-hidden="true" size={20} />
                        <span className="font-body text-body-sm text-center">{action.label}</span>
                      </button>
                    ))}
                  </div>
                </div>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}