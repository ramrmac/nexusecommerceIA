// Nexus Affiliate Commerce AI - Main App Component

import { BrowserRouter, Routes, Route, Navigate } from 'react-router-dom';
import { Icon } from './components/ui/Icon';
import { MainLayout } from './layouts/MainLayout';
import { Dashboard } from './pages/Dashboard';
import { MarketIntelligence } from './pages/MarketIntelligence';
import { Products } from './pages/Products';
import { Login } from './pages/Login';

const hasToken = () => !!localStorage.getItem('nexus_auth_token');

// Placeholder pages for other routes
const PlaceholderPage = ({ title, description }: { title: string; description: string }) => (
  <div className="space-y-gutter-lg">
    <div>
      <h1 className="font-headline text-display-lg text-on-surface">{title}</h1>
      <p className="font-body text-body-md text-on-surface-variant mt-gutter-xs">{description}</p>
    </div>
    <div className="card-elevated p-gutter-lg text-center">
      <Icon name="construction" className="text-on-surface-variant/30 mb-gutter-md block" size={48} aria-hidden="true" />
      <h2 className="font-headline text-headline-md text-on-surface mb-gutter-sm">En desarrollo</h2>
      <p className="font-body text-body-md text-on-surface-variant max-w-md mx-auto">
        Esta pantalla se implementará en la siguiente fase. La estructura de navegación y el layout principal ya están listos.
      </p>
    </div>
  </div>
);

const Pages = {
  Activity: () => <PlaceholderPage title="Centro de actividad" description="Timeline de actividad comercial y eventos del sistema" />,
  Notifications: () => <PlaceholderPage title="Notificaciones" description="Centro de alertas y notificaciones del sistema" />,
  Niches: () => <PlaceholderPage title="Investigación de nichos" description="Análisis detallado de nichos de mercado" />,
  Competitors: () => <PlaceholderPage title="Competencia" description="Análisis competitivo y benchmarking" />,
  Opportunities: () => <PlaceholderPage title="Oportunidades" description="Oportunidades comerciales detectadas por IA" />,
  Catalog: () => <PlaceholderPage title="Catálogo" description="Catálogo completo de productos afiliados" />,
  Networks: () => <PlaceholderPage title="Redes de afiliados" description="Gestión de redes y programas de afiliados" />,
  Evaluation: () => <PlaceholderPage title="Evaluación de productos" description="Herramientas de evaluación y scoring de productos" />,
  Pipeline: () => <PlaceholderPage title="Sales Pipeline" description="Pipeline de ventas Kanban y tabla" />,
  Campaigns: () => <PlaceholderPage title="Campañas" description="Gestión de campañas de marketing" />,
  LandingPages: () => <PlaceholderPage title="Landing Pages" description="Constructor y gestión de landing pages" />,
  Funnels: () => <PlaceholderPage title="Embudos de conversión" description="Análisis y optimización de embudos" />,
  Agents: () => <PlaceholderPage title="AI Agents" description="Centro de control de agentes de IA" />,
  Workflows: () => <PlaceholderPage title="Workflows" description="Constructor visual de flujos de automatización" />,
  Automations: () => <PlaceholderPage title="Automatizaciones" description="Gestión de automatizaciones activas" />,
  ScheduledTasks: () => <PlaceholderPage title="Tareas programadas" description="Cron jobs y tareas recurrentes" />,
  Conversations: () => <PlaceholderPage title="Conversations" description="Bandeja de entrada unificada multicanal" />,
  Chatbots: () => <PlaceholderPage title="Chatbots" description="Configuración y gestión de chatbots" />,
  WhatsApp: () => <PlaceholderPage title="WhatsApp" description="Integración y gestión de WhatsApp Business" />,
  Contacts: () => <PlaceholderPage title="Contactos y prospectos" description="CRM de contactos y gestión de leads" />,
  Payments: () => <PlaceholderPage title="Pey / CoDi" description="Supervisión de pagos y conciliación" />,
  Transactions: () => <PlaceholderPage title="Transacciones" description="Historial y gestión de transacciones" />,
  Webhooks: () => <PlaceholderPage title="Webhooks" description="Monitor y depuración de webhooks" />,
  Reconciliation: () => <PlaceholderPage title="Conciliación" description="Conciliación bancaria y de afiliados" />,
  Analytics: () => <PlaceholderPage title="Analytics" description="Dashboard analítico y reportes" />,
  Conversions: () => <PlaceholderPage title="Conversiones" description="Análisis de conversión y atribución" />,
  Performance: () => <PlaceholderPage title="Rendimiento" description="Rendimiento por producto, nicho y canal" />,
  Reports: () => <PlaceholderPage title="Informes" description="Generador de informes programados" />,
  Integrations: () => <PlaceholderPage title="Integraciones" description="Gestión de integraciones externas" />,
  Users: () => <PlaceholderPage title="Usuarios y permisos" description="Administración de usuarios y roles" />,
  Settings: () => <PlaceholderPage title="Configuración" description="Configuración global de la plataforma" />,
  Audit: () => <PlaceholderPage title="Auditoría" description="Registro de auditoría y compliance" />,
};

function App() {
  // Sin token de acceso solo es posible llegar a la pantalla de login.
  // Los endpoints de datos del backend requieren JWT.
  if (!hasToken()) {
    return (
      <BrowserRouter>
        <Routes>
          <Route path="/login" element={<Login />} />
          <Route path="/" element={<Navigate to="/login" replace />} />
          <Route path="*" element={<Navigate to="/login" replace />} />
        </Routes>
      </BrowserRouter>
    );
  }
  return (
    <BrowserRouter>
      <Routes>
        <Route path="/login" element={<Navigate to="/dashboard" replace />} />
        <Route element={<MainLayout />}>
          <Route path="/dashboard" element={<Dashboard />} />
          <Route path="/activity" element={<Pages.Activity />} />
          <Route path="/notifications" element={<Pages.Notifications />} />
          <Route path="/market-intelligence" element={<MarketIntelligence />} />
          <Route path="/market-intelligence/niches" element={<Pages.Niches />} />
          <Route path="/market-intelligence/competitors" element={<Pages.Competitors />} />
          <Route path="/market-intelligence/opportunities" element={<Pages.Opportunities />} />
          <Route path="/products" element={<Products />} />
          <Route path="/products/catalog" element={<Pages.Catalog />} />
          <Route path="/products/networks" element={<Pages.Networks />} />
          <Route path="/products/evaluation" element={<Pages.Evaluation />} />
          <Route path="/pipeline" element={<Pages.Pipeline />} />
          <Route path="/campaigns" element={<Pages.Campaigns />} />
          <Route path="/landing-pages" element={<Pages.LandingPages />} />
          <Route path="/funnels" element={<Pages.Funnels />} />
          <Route path="/agents" element={<Pages.Agents />} />
          <Route path="/workflows" element={<Pages.Workflows />} />
          <Route path="/automations" element={<Pages.Automations />} />
          <Route path="/scheduled-tasks" element={<Pages.ScheduledTasks />} />
          <Route path="/conversations" element={<Pages.Conversations />} />
          <Route path="/chatbots" element={<Pages.Chatbots />} />
          <Route path="/whatsapp" element={<Pages.WhatsApp />} />
          <Route path="/contacts" element={<Pages.Contacts />} />
          <Route path="/payments" element={<Pages.Payments />} />
          <Route path="/payments/transactions" element={<Pages.Transactions />} />
          <Route path="/payments/webhooks" element={<Pages.Webhooks />} />
          <Route path="/payments/reconciliation" element={<Pages.Reconciliation />} />
          <Route path="/analytics" element={<Pages.Analytics />} />
          <Route path="/analytics/conversions" element={<Pages.Conversions />} />
          <Route path="/analytics/performance" element={<Pages.Performance />} />
          <Route path="/analytics/reports" element={<Pages.Reports />} />
          <Route path="/admin/integrations" element={<Pages.Integrations />} />
          <Route path="/admin/users" element={<Pages.Users />} />
          <Route path="/admin/settings" element={<Pages.Settings />} />
          <Route path="/admin/audit" element={<Pages.Audit />} />
          <Route path="/" element={<Navigate to="/dashboard" replace />} />
          <Route path="*" element={<Navigate to="/dashboard" replace />} />
        </Route>
      </Routes>
    </BrowserRouter>
  );
}

export default App;