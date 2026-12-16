// Nexus Affiliate Commerce AI - Dashboard Page

import { useState, useEffect } from 'react';
import { clsx } from 'clsx';
import { Button } from '../components/ui/Button';
import { Icon } from '../components/ui/Icon';
import { KpiCard } from '../components/ui/KpiCard';
import { InsightCard } from '../components/ui/InsightCard';
import { StatusBadge } from '../components/ui/StatusBadge';
import { DataTable } from '../components/ui/DataTable';
import { SkeletonLoader, KpiSkeleton, CardSkeleton, ErrorState } from '../components/ui/States';

import { fetchDashboardSummary } from '../services/dashboardService';
import { mockDateRanges } from '../services/mockData';
import { formatMoney, formatRelativeTime } from '../utils/formatters';
import type {
  DateRange,
  DashboardSummary,
  CampaignPerformanceRow,
  AffiliateProductRow,
  AutomationStatus,
  RecentActivityItem,
  IntegrationHealth,
} from '../types';

const DATE_RANGE_LABELS: Record<string, string> = {
  '7d': 'Últimos 7 días',
  '30d': 'Últimos 30 días',
  '90d': 'Últimos 90 días',
  'this_quarter': 'Este trimestre',
};

export function Dashboard() {
  const [dateRange, setDateRange] = useState<DateRange>({ preset: '30d' });
  const [dashboardData, setDashboardData] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);

  // Cargar datos reales del backend
  useEffect(() => {
    setLoading(true);
    setError(null);
    fetchDashboardSummary(dateRange)
      .then((data) => {
        setDashboardData(data);
        setLoading(false);
      })
      .catch((err) => {
        setError(err?.message || 'No se pudo conectar con el backend');
        setLoading(false);
      });
  }, [dateRange]);

  if (error) {
    return (
      <div className="space-y-gutter-lg">
        <ErrorState
          title="No se pudieron cargar los datos"
          description={
            error ||
            'No se pudo conectar con el backend. Verifique que el servidor esté en ejecución y vuelva a intentarlo.'
          }
          actionLabel="Reintentar"
          onActionClick={() => {
            setError(null);
            setLoading(true);
            fetchDashboardSummary(dateRange)
              .then((data) => {
                setDashboardData(data);
                setLoading(false);
              })
              .catch((err) => {
                setError(err?.message || 'Error al cargar');
                setLoading(false);
              });
          }}
        />
      </div>
    );
  }

  if (loading || !dashboardData) {
    return (
      <div className="space-y-gutter-lg">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="font-headline text-display-lg text-on-surface">Dashboard</h1>
            <p className="font-body text-body-md text-on-surface-variant mt-gutter-xs">Centro de operaciones comerciales</p>
          </div>
          <div className="flex items-center gap-gutter-sm">
            <SkeletonLoader variant="button" />
            <SkeletonLoader variant="button" />
          </div>
        </div>
        <KpiSkeleton count={6} />
        <div className="grid gap-gutter-md lg:grid-cols-3">
          <CardSkeleton count={3} />
        </div>
      </div>
    );
  }

  const { kpis, insights, campaigns, affiliateProducts, automations, recentActivity, integrations } = dashboardData;

  // Columnas para tablas
  const campaignColumns = [
    { key: 'name', header: 'Campaña', render: (v: unknown, row: CampaignPerformanceRow) => (
      <div>
        <p className="font-label text-label-md text-on-surface">{row.name}</p>
        <p className="font-body text-body-sm text-on-surface-variant">{row.channel}</p>
      </div>
    )},
    { key: 'spend', header: 'Inversión', render: (v: unknown, row: CampaignPerformanceRow) => formatMoney(row.spend), align: 'right' },
    { key: 'revenue', header: 'Ingresos', render: (v: unknown, row: CampaignPerformanceRow) => formatMoney(row.revenue), align: 'right' },
    { key: 'roas', header: 'ROAS', render: (v: unknown, row: CampaignPerformanceRow) => `${row.roas.toFixed(2)}x`, align: 'right' },
    { key: 'conversions', header: 'Conversiones', align: 'right' },
    { key: 'ctr', header: 'CTR', render: (v: unknown, row: CampaignPerformanceRow) => `${row.ctr.toFixed(1)}%`, align: 'right' },
    { key: 'status', header: 'Estado', render: (v: unknown, row: CampaignPerformanceRow) => (
      <StatusBadge variant={row.status === 'active' ? 'success' : row.status === 'paused' ? 'warning' : 'status'}>
        {row.status === 'active' && 'Activa'}{row.status === 'paused' && 'Pausada'}{row.status === 'completed' && 'Completada'}{row.status === 'draft' && 'Borrador'}
      </StatusBadge>
    ), align: 'center' },
  ];

  const productColumns = [
    { key: 'name', header: 'Producto', render: (v: unknown, row: AffiliateProductRow) => (
      <div>
        <p className="font-label text-label-md text-on-surface truncate max-w-xs">{row.name}</p>
        <p className="font-body text-body-sm text-on-surface-variant">{row.network} · {row.category}</p>
      </div>
    )},
    { key: 'price', header: 'Precio', render: (v: unknown, row: AffiliateProductRow) => formatMoney(row.price), align: 'right' },
    { key: 'commissionRate', header: 'Comisión', render: (v: unknown, row: AffiliateProductRow) => `${row.commissionRate}%`, align: 'right' },
    { key: 'epc', header: 'EPC', render: (v: unknown, row: AffiliateProductRow) => formatMoney(row.epc), align: 'right' },
    { key: 'conversions', header: 'Conv.', align: 'right' },
    { key: 'trend', header: 'Tendencia', render: (v: unknown, row: AffiliateProductRow) => (
      <span className={clsx('font-label text-label-sm', row.trend === 'up' ? 'text-success' : row.trend === 'down' ? 'text-error' : 'text-on-surface-variant')}>
        {row.trend === 'up' && '↑ Subiendo'}{row.trend === 'down' && '↓ Bajando'}{row.trend === 'stable' && '→ Estable'}
      </span>
    ), align: 'center' },
  ];

  const automationColumns = [
    { key: 'name', header: 'Automatización', render: (v: unknown, row: AutomationStatus) => (
      <div className="flex items-center gap-gutter-sm">
        <Icon name={row.type === 'agent' ? 'smart_toy' : row.type === 'workflow' ? 'bolt' : 'schedule'} className="text-on-surface-variant" aria-hidden="true" size={18} />
        <div>
          <p className="font-label text-label-md text-on-surface">{row.name}</p>
          <p className="font-body text-body-sm text-on-surface-variant capitalize">{row.type}</p>
        </div>
      </div>
    )},
    { key: 'status', header: 'Estado', render: (v: unknown, row: AutomationStatus) => (
      <StatusBadge variant="dot" dotColor={row.status === 'active' ? 'success' : row.status === 'idle' ? 'status' : row.status === 'paused' ? 'warning' : 'error'}>
        {row.status === 'active' && 'Activo'}{row.status === 'idle' && 'En espera'}{row.status === 'paused' && 'Pausado'}{row.status === 'error' && 'Error'}
      </StatusBadge>
    ), align: 'center' },
    { key: 'lastRun', header: 'Última ejecución', render: (v: unknown, row: AutomationStatus) => formatRelativeTime(row.lastRun), align: 'right' },
    { key: 'successRate', header: 'Éxito', render: (v: unknown, row: AutomationStatus) => `${row.successRate.toFixed(1)}%`, align: 'right' },
  ];

  const activityColumns = [
    { key: 'type', header: 'Tipo', render: (v: unknown, row: RecentActivityItem) => (
      <Icon
        name={
          row.type === 'sale'
            ? 'shopping-cart'
            : row.type === 'lead'
              ? 'user-plus'
              : row.type === 'conversation'
                ? 'message-circle'
                : row.type === 'payment'
                  ? 'bank'
                  : row.type === 'insight'
                    ? 'trending-up'
                    : 'settings'
        }
        className="text-on-surface-variant"
        aria-hidden="true"
        size={18}
      />
    ), width: '40px', align: 'center' },
    { key: 'title', header: 'Actividad', render: (v: unknown, row: RecentActivityItem) => (
      <div>
        <p className="font-label text-label-md text-on-surface">{row.title}</p>
        <p className="font-body text-body-sm text-on-surface-variant">{row.description}</p>
      </div>
    )},
    { key: 'timestamp', header: 'Hace', render: (v: unknown, row: RecentActivityItem) => formatRelativeTime(row.timestamp), align: 'right' },
  ];

  const integrationColumns = [
    { key: 'name', header: 'Integración', render: (v: unknown, row: IntegrationHealth) => (
      <div className="flex items-center gap-gutter-sm">
        <Icon
          name={
            row.type === 'payment'
              ? 'bank'
              : row.type === 'affiliate_network'
                ? 'globe'
                : row.type === 'whatsapp'
                  ? 'phone'
                  : row.type === 'analytics'
                    ? 'bar-chart-3'
                    : row.type === 'ai'
                      ? 'brain'
                      : 'users'
          }
          className="text-on-surface-variant"
          aria-hidden="true"
          size={18}
        />
        <div>
          <p className="font-label text-label-md text-on-surface">{row.name}</p>
          <p className="font-body text-body-sm text-on-surface-variant capitalize">{row.type}</p>
        </div>
      </div>
    )},
    { key: 'status', header: 'Estado', render: (v: unknown, row: IntegrationHealth) => (
      <StatusBadge variant="dot" dotColor={row.status === 'connected' ? 'success' : row.status === 'degraded' ? 'warning' : row.status === 'disconnected' ? 'error' : row.status === 'sandbox' ? 'status' : 'warning'}>
        {row.status === 'connected' && 'Conectado'}{row.status === 'degraded' && 'Degradado'}{row.status === 'disconnected' && 'Desconectado'}{row.status === 'sandbox' && 'Sandbox'}{row.status === 'demo' && 'Demo'}
      </StatusBadge>
    ), align: 'center' },
    { key: 'lastSync', header: 'Última sync', render: (v: unknown, row: IntegrationHealth) => formatRelativeTime(row.lastSync), align: 'right' },
  ];



  return (
    <div className="space-y-gutter-lg">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-gutter-md">
        <div>
          <h1 className="font-headline text-display-lg text-on-surface">Dashboard</h1>
          <p className="font-body text-body-md text-on-surface-variant mt-gutter-xs">Centro de operaciones comerciales — {DATE_RANGE_LABELS[dateRange.preset]}</p>
        </div>
        <div className="flex items-center gap-gutter-sm">
          <div className="relative">
            <select
              value={dateRange.preset}
              onChange={(e) => setDateRange({ preset: e.target.value as DateRange['preset'] })}
              className="input-base pr-10 appearance-none cursor-pointer"
              aria-label="Rango de fechas"
            >
              {mockDateRanges.map((range) => (
                <option key={range.preset} value={range.preset}>{DATE_RANGE_LABELS[range.preset]}</option>
              ))}
            </select>
            <Icon
              name="expand_more"
              className="absolute right-gutter-md top-1/2 -translate-y-1/2 pointer-events-none text-on-surface-variant"
              aria-hidden="true"
              size={18}
            />
          </div>
          <Button variant="secondary" leftIcon={<Icon name="download" size={16} />}>
            Exportar
          </Button>
          <Button variant="primary" leftIcon={<Icon name="refresh" size={16} />}>
            Actualizar
          </Button>
        </div>
      </div>

      {/* Origen de datos (tiempo real, backend) */}
      <div className="flex items-center gap-gutter-sm px-gutter-md py-gutter-sm rounded-md bg-surface-container-low border border-outline-variant text-on-surface-variant">
        <Icon name="description" className="text-sm" aria-hidden="true" size={16} />
        <span className="font-body text-body-sm font-medium">
          Datos en tiempo real desde el backend
        </span>
      </div>

      {/* KPIs Grid */}
      <div className="grid gap-gutter-md lg:grid-cols-2 xl:grid-cols-3">
        {kpis.map((kpi) => (
          <KpiCard key={kpi.id} metric={kpi} />
        ))}
      </div>

      {/* Main Content Grid */}
      <div className="grid gap-gutter-md lg:grid-cols-12">
        {/* Left Column - Insights & Tables */}
        <div className="lg:col-span-8 space-y-gutter-md">
          {/* Nexus AI Insights */}
          <section aria-labelledby="insights-title" className="space-y-gutter-md">
            <h2 id="insights-title" className="font-headline text-headline-md text-on-surface flex items-center gap-gutter-sm">
              <Icon name="auto_awesome" className="text-primary" aria-hidden="true" size={20} />
              Nexus AI Insights
            </h2>
            <div className="grid gap-gutter-md sm:grid-cols-2">
              {insights.map((insight) => (
                <InsightCard
                  key={insight.id}
                  insight={insight}
                  onActionClick={() => console.log('Navigate to:', insight.actionRoute)}
                />
              ))}
            </div>
          </section>

          {/* Campaign Performance */}
          <section aria-labelledby="campaigns-title" className="space-y-gutter-md">
            <div className="flex items-center justify-between">
              <h2 id="campaigns-title" className="font-headline text-headline-md text-on-surface">Rendimiento de campañas</h2>
              <Button variant="secondary" size="sm">Ver todas</Button>
            </div>
            <DataTable
              data={campaigns}
              columns={campaignColumns}
              variant="interactive"
              keyExtractor={(row) => row.id}
              onRowClick={(row) => console.log('Campaign:', row.id)}
              emptyMessage="No hay campañas en este período"
            />
          </section>

          {/* Affiliate Products */}
          <section aria-labelledby="products-title" className="space-y-gutter-md">
            <div className="flex items-center justify-between">
              <h2 id="products-title" className="font-headline text-headline-md text-on-surface">Productos afiliados destacados</h2>
              <Button variant="secondary" size="sm">Ver catálogo</Button>
            </div>
            <DataTable
              data={affiliateProducts}
              columns={productColumns}
              variant="interactive"
              keyExtractor={(row) => row.id}
              onRowClick={(row) => console.log('Product:', row.id)}
              emptyMessage="No hay productos afiliados"
            />
          </section>
        </div>

        {/* Right Column - Automations, Activity, Integrations */}
        <div className="lg:col-span-4 space-y-gutter-md">
          {/* Automation Status */}
          <section aria-labelledby="automations-title" className="space-y-gutter-md">
            <div className="flex items-center justify-between">
              <h2 id="automations-title" className="font-headline text-headline-md text-on-surface flex items-center gap-gutter-sm">
                <Icon name="bolt" className="text-secondary" aria-hidden="true" size={20} />
                Estado de automatizaciones
              </h2>
            </div>
            <DataTable
              data={automations}
              columns={automationColumns}
              variant="standard"
              keyExtractor={(row) => row.id}
              emptyMessage="No hay automatizaciones configuradas"
            />
          </section>

          {/* Recent Activity */}
          <section aria-labelledby="activity-title" className="space-y-gutter-md">
            <div className="flex items-center justify-between">
              <h2 id="activity-title" className="font-headline text-headline-md text-on-surface flex items-center gap-gutter-sm">
                <Icon name="timeline" className="text-secondary" aria-hidden="true" size={20} />
                Actividad reciente
              </h2>
            </div>
            <DataTable
              data={recentActivity}
              columns={activityColumns}
              variant="standard"
              keyExtractor={(row) => row.id}
              emptyMessage="Sin actividad reciente"
            />
          </section>

          {/* Integrations Health */}
          <section aria-labelledby="integrations-title" className="space-y-gutter-md">
            <div className="flex items-center justify-between">
              <h2 id="integrations-title" className="font-headline text-headline-md text-on-surface flex items-center gap-gutter-sm">
                <Icon name="integration_instructions" className="text-secondary" aria-hidden="true" size={20} />
                Estado de integraciones
              </h2>
              <span className="badge-warning">Entorno Demo</span>
            </div>
            <DataTable
              data={integrations}
              columns={integrationColumns}
              variant="standard"
              keyExtractor={(row) => row.id}
              emptyMessage="No hay integraciones configuradas"
            />
          </section>
        </div>
      </div>
    </div>
  );
}