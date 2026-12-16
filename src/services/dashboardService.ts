// Nexus Affiliate Commerce AI - Servicio de datos reales del dashboard
// Consulta exclusivamente al backend (API REST) y transforma la respuesta a
// los tipos del frontend. Nunca utiliza datos mock ni inventa cifras.
import { apiClient } from './apiClient';
import { formatMoney } from '../utils/formatters';
import type {
  DashboardSummary,
  DateRange,
  KpiMetric,
  CampaignPerformanceRow,
  AffiliateProductRow,
  AutomationStatus,
  RecentActivityItem,
  IntegrationHealth,
} from '../types';

const DASHBOARD_PATH = '/analytics/dashboard/summary';

interface BackendKpi {
  id: string;
  label: string;
  value: number | string;
  currency?: string | null;
  trend?: 'up' | 'down' | 'neutral';
  trend_value?: number | null;
  format?: 'currency' | 'number' | 'percent';
  count?: number;
  volume?: number;
}

interface BackendDashboardSummary {
  kpis: BackendKpi[];
  insights: unknown[];
  campaigns: unknown[];
  affiliate_products: unknown[];
  automations: unknown[];
  recent_activity: unknown[];
  integrations: unknown[];
  payments: Record<string, unknown>;
  conversions: Record<string, unknown>;
  products: Record<string, unknown>;
  orders: Record<string, unknown>;
  date_range: { preset?: string; start_date?: string; end_date?: string };
}

const KPI_ICONS: Record<string, string> = {
  confirmed_sales: 'shopping_cart',
  reported_commissions: 'attach_money',
  estimated_commissions: 'trending_up',
  total_leads: 'person_add',
  active_conversations: 'chat',
  conversion_rate: 'trending_up',
  payments_confirmed: 'check_circle',
  payments_pending: 'schedule',
  payments_failed: 'error_outline',
  codi_push_requests: 'phone_android',
  payment_links: 'link',
  conversions_registered: 'check_circle',
  products_registered: 'inventory',
};

const KPI_SOURCE: Record<string, 'confirmed' | 'reported' | 'estimated'> = {
  confirmed_sales: 'confirmed',
  reported_commissions: 'reported',
  estimated_commissions: 'estimated',
  total_leads: 'confirmed',
  active_conversations: 'confirmed',
  conversion_rate: 'estimated',
  payments_confirmed: 'confirmed',
  payments_pending: 'confirmed',
  payments_failed: 'confirmed',
  codi_push_requests: 'confirmed',
  payment_links: 'confirmed',
  conversions_registered: 'confirmed',
  products_registered: 'confirmed',
};

function formatKpiValue(kpi: BackendKpi): string {
  const value = typeof kpi.value === 'number' ? kpi.value : 0;
  const currency = (kpi.currency || 'MXN') as 'MXN' | 'USD' | 'EUR';
  if (kpi.format === 'currency') {
    return formatMoney({ amount: value, currency });
  }
  if (kpi.format === 'percent') {
    return `${value.toFixed(1)}%`;
  }
  return value.toLocaleString('es-MX');
}

/**
 * Obtiene el resumen del dashboard con datos reales del backend.
 * Lanza error si la API no responde (sin fallback a mock).
 */
export async function fetchDashboardSummary(range: DateRange): Promise<DashboardSummary> {
  const data = await apiClient.get<BackendDashboardSummary>(
    `${DASHBOARD_PATH}?range=${range.preset}`
  );

  const kpis: KpiMetric[] = (data.kpis || []).map((kpi) => ({
    id: kpi.id,
    label: kpi.label,
    value: typeof kpi.value === 'number' ? kpi.value : 0,
    formattedValue: formatKpiValue(kpi),
    unit: kpi.format === 'currency' ? (kpi.currency || 'MXN') : undefined,
    trend: kpi.trend || 'neutral',
    icon: KPI_ICONS[kpi.id],
    source: KPI_SOURCE[kpi.id] || 'estimated',
    isDemo: false,
  }));

  const campaigns: CampaignPerformanceRow[] = (data.campaigns || []).map((c: any) => ({
    id: String(c.id || ''),
    name: c.name || '',
    channel: c.channel || '',
    spend: { amount: Number(c.spend || 0), currency: 'MXN' },
    revenue: { amount: Number(c.revenue || 0), currency: 'MXN' },
    roas: Number(c.roas || 0),
    conversions: Number(c.conversions || 0),
    ctr: Number(c.ctr || 0),
    cpc: { amount: 0, currency: 'MXN' },
    status: c.status || 'draft',
    isDemo: false,
  }));

  const affiliateProducts: AffiliateProductRow[] = (data.affiliate_products || []).map(
    (p: any) => ({
      id: String(p.id || ''),
      name: p.name || '',
      network: '',
      category: '',
      price: { amount: Number(p.price || 0), currency: p.currency || 'MXN' },
      commissionRate: Number(p.commission_rate || 0),
      commissionAmount: { amount: 0, currency: 'MXN' },
      clicks: 0,
      conversions: Number(p.conversions || 0),
      epc: { amount: Number(p.epc || 0), currency: 'MXN' },
      trend: (p.trend || 'stable') as 'up' | 'down' | 'stable',
      lastUpdated: '',
      source: 'api',
      isDemo: false,
    })
  );

  const automations: AutomationStatus[] = (data.automations || []).map((a: any) => ({
    id: String(a.id || ''),
    name: a.name || '',
    type: (a.type || 'workflow') as 'agent' | 'workflow' | 'scheduled_task',
    status: (a.status || 'idle') as 'active' | 'idle' | 'paused' | 'error',
    lastRun: a.last_run || '',
    nextRun: undefined,
    successRate: Number(a.success_rate || 0),
    isDemo: false,
  }));

  const recentActivity: RecentActivityItem[] = (data.recent_activity || []).map(
    (act: any) => ({
      id: String(act.id || ''),
      type: (act.type || 'system') as
        | 'sale'
        | 'lead'
        | 'conversation'
        | 'payment'
        | 'insight'
        | 'system',
      title: act.title || '',
      description: act.description || '',
      timestamp: act.timestamp || '',
      metadata: undefined,
      isDemo: false,
    })
  );

  const integrations: IntegrationHealth[] = (data.integrations || []).map((i: any) => ({
    id: String(i.id || ''),
    name: i.name || '',
    type: (i.type || 'payment') as
      | 'payment'
      | 'affiliate_network'
      | 'whatsapp'
      | 'analytics'
      | 'ai'
      | 'crm',
    status: (i.status || 'disconnected') as
      | 'connected'
      | 'degraded'
      | 'disconnected'
      | 'sandbox'
      | 'demo',
    lastSync: i.last_sync || '',
    details: i.health_score !== undefined ? `Salud: ${i.health_score}` : undefined,
    isDemo: false,
  }));

  return {
    kpis,
    insights: [], // El backend no almacena insights; no se inventan.
    campaigns,
    affiliateProducts: affiliateProducts,
    automations,
    recentActivity,
    integrations,
    dateRange: {
      preset: (data.date_range?.preset as DateRange['preset']) || '30d',
      startDate: data.date_range?.start_date || undefined,
      endDate: data.date_range?.end_date || undefined,
    },
    isDemo: false,
  } as DashboardSummary;
}

/**
 * Indica si el dashboard está en modo demostración (datos sintéticos).
 * Siempre falso: la interfaz de producción usa exclusivamente datos reales.
 */
export function isDashboardDemo(): boolean {
  return false;
}
