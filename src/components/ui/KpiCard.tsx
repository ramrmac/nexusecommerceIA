// Nexus Affiliate Commerce AI - KPI Card Component

import React from 'react';
import { clsx } from 'clsx';
import type { KpiMetric } from '../../types';
import { formatMoney, getTrendColor, getTrendIcon } from '../../utils/formatters';

export interface KpiCardProps {
  metric: KpiMetric;
  onClick?: () => void;
  className?: string;
}

export function KpiCard({ metric, onClick, className }: KpiCardProps) {
  const { value, formattedValue, label, changePercent, changeLabel, trend, icon, unit, source, isDemo } = metric;

  const trendColor = getTrendColor(trend || 'neutral');
  const trendIcon = getTrendIcon(trend || 'neutral');

  const displayValue = formattedValue || (typeof value === 'number' && unit === 'MXN'
    ? formatMoney({ amount: value, currency: 'MXN' })
    : typeof value === 'number'
      ? value.toLocaleString('es-MX')
      : String(value));

  return (
    <article
      className={clsx(
        'card-elevated',
        'relative overflow-hidden',
        onClick && 'cursor-pointer hover:border-primary hover:shadow-elevation-1 transition-all duration-state-change',
        className
      )}
      onClick={onClick}
      role={onClick ? 'button' : undefined}
      tabIndex={onClick ? 0 : undefined}
      onKeyDown={onClick ? (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); onClick(); }} : undefined}
    >
      <div className="flex items-start justify-between gap-gutter-md">
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-gutter-xs mb-gutter-xs">
            {icon && (
              <span className="material-symbols-outlined text-primary text-lg" aria-hidden="true">
                {icon}
              </span>
            )}
            <h3 className="font-label text-label-lg text-on-surface-variant truncate">{label}</h3>
          </div>
          <div className="font-headline text-headline-lg tabular-nums text-on-surface">
            {displayValue}
            {unit && unit !== 'MXN' && unit !== '%' && (
              <span className="font-body text-body-md text-on-surface-variant ml-gutter-xs">{unit}</span>
            )}
          </div>
          {changePercent !== undefined && (
            <div className={clsx('mt-gutter-xs flex items-center gap-gutter-xs', trendColor)}>
              <span className="material-symbols-outlined text-sm" aria-hidden="true">{trendIcon}</span>
              <span className="font-label text-label-sm">
                {changePercent >= 0 ? '+' : ''}{changePercent.toFixed(1)}%
              </span>
              {changeLabel && (
                <span className="font-body text-body-sm text-on-surface-variant">{changeLabel}</span>
              )}
            </div>
          )}
        </div>

        {(isDemo || source === 'demo' || source === 'estimated') && (
          <div className="flex-shrink-0">
            <span className="badge-warning text-badge-warning">Datos de demostración</span>
          </div>
        )}
      </div>

      {source && source !== 'demo' && source !== 'estimated' && (
        <div className="mt-gutter-md pt-gutter-md border-t border-outline-variant flex items-center justify-between">
          <span className="font-body text-body-sm text-on-surface-variant">
            Fuente: <span className="font-mono text-mono-sm text-primary ml-gutter-xs capitalize">{source}</span>
          </span>
          {source === 'confirmed' && (
            <span className="badge-success">Confirmado</span>
          )}
          {source === 'reported' && (
            <span className="badge-status">Reportado</span>
          )}
        </div>
      )}
    </article>
  );
}