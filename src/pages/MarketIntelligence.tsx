// Nexus Affiliate Commerce AI - Market Intelligence Page

import React, { useState, useMemo } from 'react';
import { clsx } from 'clsx';
import { Button } from '../components/ui/Button';
import { StatusBadge } from '../components/ui/StatusBadge';
import { DataTable } from '../components/ui/DataTable';
import { DetailDrawer } from '../components/ui/DetailDrawer';
import { EmptyState, SkeletonLoader, TableSkeleton } from '../components/ui/States';
import { LineChartComponent } from '../components/charts';
import { getMockNicheOpportunities, getMockMarketAnalysis } from '../services/mockData';
import { formatMoney, formatNumber } from '../utils/formatters';
import type { NicheOpportunity, MarketAnalysis, MarketKeyword, CompetitorInsight, ISODateString } from '../types';
import type { Column } from '../components/ui/DataTable';

export function MarketIntelligence() {
  const [niches, setNiches] = useState<NicheOpportunity[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedNiche, setSelectedNiche] = useState<NicheOpportunity | null>(null);
  const [analysis, setAnalysis] = useState<MarketAnalysis | null>(null);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [competitionFilter, setCompetitionFilter] = useState('');

  // Cargar datos
  React.useEffect(() => {
    setLoading(true);
    const timer = setTimeout(() => {
      setNiches(getMockNicheOpportunities());
      setLoading(false);
    }, 300);
    return () => clearTimeout(timer);
  }, []);

  const handleNicheClick = (niche: NicheOpportunity) => {
    setSelectedNiche(niche);
    setDrawerOpen(true);
    // Cargar análisis
    setLoading(true);
    setTimeout(() => {
      setAnalysis(getMockMarketAnalysis(niche.id));
      setLoading(false);
    }, 500);
  };

  const filteredNiches = useMemo(() => {
    return niches.filter((niche) => {
      const matchesSearch = niche.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        niche.keywords.some(k => k.toLowerCase().includes(searchTerm.toLowerCase()));
      const matchesCategory = !categoryFilter || niche.category === categoryFilter;
      const matchesCompetition = !competitionFilter || niche.competitionLevel === competitionFilter;
      return matchesSearch && matchesCategory && matchesCompetition;
    });
  }, [niches, searchTerm, categoryFilter, competitionFilter]);

  const categories = useMemo(() => [...new Set(niches.map(n => n.category))], [niches]);

  const columns: Column<NicheOpportunity>[] = [
    { key: 'name', header: 'Nicho', render: (_v: unknown, row: NicheOpportunity) => (
      <div>
        <p className="font-label text-label-md text-on-surface">{row.name}</p>
        <p className="font-body text-body-sm text-on-surface-variant">{row.category}</p>
      </div>
    )},
    { key: 'estimatedDemand', header: 'Demanda', render: (_v: unknown, row: NicheOpportunity) => (
      <div className="flex items-center gap-gutter-sm">
        <div className="w-24 h-2 bg-surface-container rounded-sm overflow-hidden">
          <div className="h-full bg-primary" style={{ width: `${row.estimatedDemand}%` }} />
        </div>
        <span className="font-mono text-mono-sm text-on-surface">{row.estimatedDemand}/100</span>
      </div>
    )},
    { key: 'competitionLevel', header: 'Competencia', render: (_v: unknown, row: NicheOpportunity) => (
      <StatusBadge variant="dot" dotColor={row.competitionLevel === 'low' ? 'success' : row.competitionLevel === 'medium' ? 'warning' : 'error'}>
        {row.competitionLevel === 'low' && 'Baja'}{row.competitionLevel === 'medium' && 'Media'}{row.competitionLevel === 'high' && 'Alta'}
      </StatusBadge>
    ), align: 'center' },
    { key: 'commercialPotential', header: 'Potencial', render: (_v: unknown, row: NicheOpportunity) => (
      <StatusBadge variant={row.commercialPotential === 'high' ? 'success' : row.commercialPotential === 'medium' ? 'warning' : 'error'}>
        {row.commercialPotential === 'high' && 'Alto'}{row.commercialPotential === 'medium' && 'Medio'}{row.commercialPotential === 'low' && 'Bajo'}
      </StatusBadge>
    ), align: 'center' },
    { key: 'trend', header: 'Tendencia', render: (_v: unknown, row: NicheOpportunity) => (
      <span className={clsx('font-label text-label-sm', row.trend === 'rising' ? 'text-success' : row.trend === 'declining' ? 'text-error' : 'text-on-surface-variant')}>
        {row.trend === 'rising' && '↑ Subiendo'}{row.trend === 'declining' && '↓ Bajando'}{row.trend === 'stable' && '→ Estable'}
      </span>
    ), align: 'center' },
    { key: 'researchStatus', header: 'Investigación', render: (_v: unknown, row: NicheOpportunity) => (
      <StatusBadge variant={
        row.researchStatus === 'completed' ? 'success' :
        row.researchStatus === 'in_progress' ? 'warning' :
        row.researchStatus === 'not_started' ? 'status' : 'error'
      }>
        {row.researchStatus === 'completed' && 'Completada'}{row.researchStatus === 'in_progress' && 'En progreso'}{row.researchStatus === 'not_started' && 'No iniciada'}{row.researchStatus === 'archived' && 'Archivada'}
      </StatusBadge>
    ), align: 'center' },
  ];

  if (loading && niches.length === 0) {
    return (
      <div className="space-y-gutter-lg">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="font-headline text-display-lg text-on-surface">Market Intelligence</h1>
            <p className="font-body text-body-md text-on-surface-variant mt-gutter-xs">Investigación de mercados y descubrimiento de oportunidades</p>
          </div>
        </div>
        <div className="grid gap-gutter-md lg:grid-cols-4">
          <SkeletonLoader variant="kpi" />
          <SkeletonLoader variant="kpi" />
          <SkeletonLoader variant="kpi" />
          <SkeletonLoader variant="kpi" />
        </div>
        <TableSkeleton columns={7} rows={5} />
      </div>
    );
  }

  return (
    <div className="space-y-gutter-lg">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-gutter-md">
        <div>
          <h1 className="font-headline text-display-lg text-on-surface">Market Intelligence</h1>
          <p className="font-body text-body-md text-on-surface-variant mt-gutter-xs">Investigación de mercados y descubrimiento de oportunidades</p>
        </div>
        <div className="flex items-center gap-gutter-sm">
          <Button variant="primary" leftIcon={<span className="material-symbols-outlined">add</span>}>
            Nuevo análisis
          </Button>
          <Button variant="secondary" leftIcon={<span className="material-symbols-outlined">download</span>}>
            Exportar
          </Button>
        </div>
      </div>

      {/* Origen de datos */}
      <div className="flex items-center gap-gutter-sm px-gutter-md py-gutter-sm rounded-md bg-surface-container-high border border-outline-variant text-on-surface-variant">
        <span className="material-symbols-outlined text-sm">description</span>
        <span className="font-body text-body-sm font-medium">Datos simulados (modo demo)</span>
      </div>

      {/* KPIs Summary */}
      <div className="grid gap-gutter-md lg:grid-cols-4">
        <div className="card-elevated p-gutter-md">
          <p className="font-body text-body-sm text-on-surface-variant">Nichos analizados</p>
          <p className="font-headline text-headline-lg tabular-nums text-on-surface mt-gutter-xs">{niches.length}</p>
        </div>
        <div className="card-elevated p-gutter-md">
          <p className="font-body text-body-sm text-on-surface-variant">Oportunidades altas</p>
          <p className="font-headline text-headline-lg tabular-nums text-success mt-gutter-xs">
            {niches.filter(n => n.commercialPotential === 'high').length}
          </p>
        </div>
        <div className="card-elevated p-gutter-md">
          <p className="font-body text-body-sm text-on-surface-variant">En investigación</p>
          <p className="font-headline text-headline-lg tabular-nums text-warning mt-gutter-xs">
            {niches.filter(n => n.researchStatus === 'in_progress').length}
          </p>
        </div>
        <div className="card-elevated p-gutter-md">
          <p className="font-body text-body-sm text-on-surface-variant">Demanda promedio</p>
          <p className="font-headline text-headline-lg tabular-nums text-on-surface mt-gutter-xs">
            {niches.length > 0 ? Math.round(niches.reduce((a, b) => a + b.estimatedDemand, 0) / niches.length) : 0}/100
          </p>
        </div>
      </div>

      {/* Filters */}
      <div className="card-elevated p-gutter-md">
        <div className="flex flex-col sm:flex-row gap-gutter-md">
          <div className="relative flex-1">
            <span className="material-symbols-outlined absolute left-gutter-md top-1/2 -translate-y-1/2 text-on-surface-variant">search</span>
            <input
              type="search"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Buscar nichos, palabras clave…"
              className="input-base pl-10"
              aria-label="Buscar nichos"
            />
          </div>
          <select
            value={categoryFilter}
            onChange={(e) => setCategoryFilter(e.target.value)}
            className="input-base w-auto"
            aria-label="Filtrar por categoría"
          >
            <option value="">Todas las categorías</option>
            {categories.map(cat => <option key={cat} value={cat}>{cat}</option>)}
          </select>
          <select
            value={competitionFilter}
            onChange={(e) => setCompetitionFilter(e.target.value)}
            className="input-base w-auto"
            aria-label="Filtrar por competencia"
          >
            <option value="">Toda la competencia</option>
            <option value="low">Baja</option>
            <option value="medium">Media</option>
            <option value="high">Alta</option>
          </select>
        </div>
      </div>

      {/* Niches Table */}
      <section aria-labelledby="niches-title" className="space-y-gutter-md">
        <div className="flex items-center justify-between">
          <h2 id="niches-title" className="font-headline text-headline-md text-on-surface">Oportunidades de nicho</h2>
          <span className="font-body text-body-sm text-on-surface-variant">{filteredNiches.length} resultados</span>
        </div>
        {filteredNiches.length > 0 ? (
          <DataTable
            data={filteredNiches}
            columns={columns}
            variant="interactive"
            keyExtractor={(row) => row.id}
            onRowClick={handleNicheClick}
            emptyMessage="No se encontraron nichos con los filtros actuales"
          />
        ) : (
          <EmptyState
            icon="search_off"
            title="Sin resultados"
            description="No se encontraron nichos que coincidan con los filtros actuales"
            actionLabel="Limpiar filtros"
            onActionClick={() => { setSearchTerm(''); setCategoryFilter(''); setCompetitionFilter(''); }}
          />
        )}
      </section>

      {/* Analysis Drawer */}
      <DetailDrawer
        isOpen={drawerOpen}
        onClose={() => { setDrawerOpen(false); setSelectedNiche(null); setAnalysis(null); }}
        title={selectedNiche?.name || 'Análisis de nicho'}
        subtitle={selectedNiche?.category}
        size="xl"
      >
        {analysis && (
          <div className="space-y-gutter-lg">
            {/* Keywords */}
            <section aria-labelledby="keywords-title">
              <h3 id="keywords-title" className="font-headline text-headline-md text-on-surface mb-gutter-md">Palabras clave principales</h3>
              <div className="grid gap-gutter-md sm:grid-cols-2 lg:grid-cols-3">
                {analysis.keywords.slice(0, 9).map((kw: MarketKeyword) => (
                  <div key={kw.keyword} className="card-elevated p-gutter-md">
                    <p className="font-label text-label-md text-on-surface truncate">{kw.keyword}</p>
                    <div className="flex items-center gap-gutter-md mt-gutter-sm text-body-sm text-on-surface-variant">
                      <span><span className="font-mono text-mono-sm">{formatNumber(kw.searchVolume)}</span> búsquedas/mes</span>
                      <span>Dificultad: <span className="font-mono text-mono-sm">{kw.difficulty}/100</span></span>
                      <span>CPC: <span className="font-mono text-mono-sm">{formatMoney(kw.cpc)}</span></span>
                    </div>
                    <StatusBadge variant="status" className="mt-gutter-xs">{kw.intent}</StatusBadge>
                  </div>
                ))}
              </div>
            </section>

            {/* Seasonality */}
            <section aria-labelledby="seasonality-title">
              <h3 id="seasonality-title" className="font-headline text-headline-md text-on-surface mb-gutter-md">Estacionalidad</h3>
              <LineChartComponent
                series={[{ label: 'Índice de demanda', data: analysis.seasonalityChart.map(s => ({ date: s.month as ISODateString, value: s.index })), color: '#D2BBFF', type: 'estimated' }]}
                data={analysis.seasonalityChart.map(s => ({ date: s.month as ISODateString, value: s.index }))}
                height={200}
              />
            </section>

            {/* Competitors */}
            <section aria-labelledby="competitors-title">
              <h3 id="competitors-title" className="font-headline text-headline-md text-on-surface mb-gutter-md">Análisis de competencia</h3>
              <div className="space-y-gutter-sm">
                {analysis.competitorAnalysis.map((comp: CompetitorInsight) => (
                  <div key={comp.name} className="card-elevated p-gutter-md">
                    <div className="flex items-start justify-between">
                      <div>
                        <p className="font-label text-label-md text-on-surface">{comp.name}</p>
                        <p className="font-body text-body-sm text-on-surface-variant">{comp.domain}</p>
                      </div>
                      <StatusBadge variant="numeric">{comp.strengthScore}/100</StatusBadge>
                    </div>
                    <div className="mt-gutter-md grid gap-gutter-md sm:grid-cols-3">
                      <div>
                        <p className="font-body text-body-sm text-on-surface-variant">Tráfico est.</p>
                        <p className="font-mono text-mono-sm text-on-surface">{formatNumber(comp.estimatedTraffic)}</p>
                      </div>
                      <div>
                        <p className="font-body text-body-sm text-on-surface-variant">Redes</p>
                        <p className="font-body text-body-sm text-on-surface">{comp.affiliateNetworks.join(', ')}</p>
                      </div>
                      <div>
                        <p className="font-body text-body-sm text-on-surface-variant">Top keywords</p>
                        <p className="font-body text-body-sm text-on-surface truncate">{comp.topKeywords.slice(0, 3).join(', ')}</p>
                      </div>
                    </div>
                  </div>
                ))}
              </div>
            </section>

            {/* Recommendations */}
            <section aria-labelledby="recommendations-title">
              <h3 id="recommendations-title" className="font-headline text-headline-md text-on-surface mb-gutter-md">Recomendaciones del Market Agent</h3>
              <ul className="space-y-gutter-sm">
                {analysis.recommendations.map((rec, i) => (
                  <li key={i} className="flex items-start gap-gutter-sm p-gutter-md card-elevated">
                    <span className="material-symbols-outlined text-primary flex-shrink-0">arrow_forward</span>
                    <span className="font-body text-body-md text-on-surface">{rec}</span>
                  </li>
                ))}
              </ul>
            </section>

            {/* Entry Barriers */}
            <section aria-labelledby="barriers-title">
              <h3 id="barriers-title" className="font-headline text-headline-md text-on-surface mb-gutter-md">Barreras de entrada</h3>
              <ul className="space-y-gutter-sm">
                {analysis.entryBarriers.map((barrier, i) => (
                  <li key={i} className="flex items-start gap-gutter-sm p-gutter-md card-elevated">
                    <span className="material-symbols-outlined text-warning flex-shrink-0">warning_amber</span>
                    <span className="font-body text-body-md text-on-surface">{barrier}</span>
                  </li>
                ))}
              </ul>
            </section>

            {/* Action Buttons */}
            <div className="flex items-center justify-end gap-gutter-sm pt-gutter-md border-t border-outline-variant">
              <Button variant="secondary" onClick={() => setDrawerOpen(false)}>Cerrar</Button>
              <Button variant="primary" leftIcon={<span className="material-symbols-outlined">save</span>}>
                Guardar informe
              </Button>
            </div>
          </div>
        )}
        {!analysis && !loading && (
          <div className="flex items-center justify-center h-64">
            <EmptyState icon="error_outline" title="Error al cargar análisis" actionLabel="Reintentar" onActionClick={() => selectedNiche && setAnalysis(getMockMarketAnalysis(selectedNiche.id))} />
          </div>
        )}
        {loading && (
          <div className="flex items-center justify-center h-64">
            <SkeletonLoader variant="card" />
          </div>
        )}
      </DetailDrawer>
    </div>
  );
}