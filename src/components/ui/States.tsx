// Nexus Affiliate Commerce AI - State Components (Empty, Error, Skeleton)

import React from 'react';
import { clsx } from 'clsx';
import { Button } from './Button';

export interface EmptyStateProps {
  icon?: string;
  title: string;
  description?: string;
  actionLabel?: string;
  onActionClick?: () => void;
  actionVariant?: 'primary' | 'secondary';
  className?: string;
  illustration?: React.ReactNode;
}

export function EmptyState({
  icon = 'inbox',
  title,
  description,
  actionLabel,
  onActionClick,
  actionVariant = 'primary',
  className,
  illustration,
}: EmptyStateProps) {
  return (
    <div className={clsx('empty-state', className)}>
      {illustration ? (
        <div className="mb-gutter-md">{illustration}</div>
      ) : (
        <span className="material-symbols-outlined empty-state-icon" aria-hidden="true">{icon}</span>
      )}
      <h3 className="empty-state-title">{title}</h3>
      {description && <p className="empty-state-description">{description}</p>}
      {actionLabel && onActionClick && (
        <Button
          variant={actionVariant}
          size="md"
          leftIcon={actionVariant === 'primary' ? <span className="material-symbols-outlined">add</span> : undefined}
          onClick={onActionClick}
        >
          {actionLabel}
        </Button>
      )}
    </div>
  );
}

export interface ErrorStateProps {
  icon?: string;
  title: string;
  description?: string;
  actionLabel?: string;
  onActionClick?: () => void;
  actionVariant?: 'primary' | 'secondary' | 'destructive';
  className?: string;
  details?: string;
}

export function ErrorState({
  icon = 'error_outline',
  title,
  description,
  actionLabel,
  onActionClick,
  actionVariant = 'primary',
  className,
  details,
}: ErrorStateProps) {
  return (
    <div className={clsx('error-state', className)}>
      <span className="material-symbols-outlined error-state-icon" aria-hidden="true">{icon}</span>
      <h3 className="error-state-title">{title}</h3>
      {description && <p className="error-state-description">{description}</p>}
      {details && (
        <details className="mt-gutter-md text-left w-full max-w-xs">
          <summary className="font-label text-label-sm text-on-surface-variant cursor-pointer mb-gutter-xs">
            Detalles técnicos
          </summary>
          <pre className="font-mono text-mono-sm text-error-container p-gutter-sm bg-error-container/20 rounded-sm overflow-x-auto">
            {details}
          </pre>
        </details>
      )}
      {actionLabel && onActionClick && (
        <Button
          variant={actionVariant}
          size="md"
          leftIcon={<span className="material-symbols-outlined">refresh</span>}
          onClick={onActionClick}
        >
          {actionLabel}
        </Button>
      )}
    </div>
  );
}

export interface SkeletonLoaderProps {
  variant?: 'text' | 'title' | 'card' | 'table-row' | 'kpi' | 'avatar' | 'button';
  lines?: number;
  className?: string;
  width?: string;
  height?: string;
}

export function SkeletonLoader({
  variant = 'text',
  lines = 1,
  className,
  width,
  height,
}: SkeletonLoaderProps) {
  const baseStyles = 'skeleton animate-pulse';

  const variants = {
    text: 'h-4 w-full',
    title: 'h-6 w-3/4',
    card: 'h-32 w-full rounded-md',
    avatar: 'h-10 w-10 rounded-full',
    button: 'h-10 w-24 rounded-sm',
    'table-row': 'h-12 w-full',
    kpi: 'h-24 w-full rounded-md',
  };

  if (variant === 'text' && lines > 1) {
    return (
      <div className={clsx('space-y-gutter-xs', className)} style={{ width, height }}>
        {Array.from({ length: lines }).map((_, i) => (
          <div key={i} className={clsx(baseStyles, 'h-4', i === lines - 1 ? 'w-3/4' : 'w-full')} />
        ))}
      </div>
    );
  }

  return (
    <div
      className={clsx(baseStyles, variants[variant], className)}
      style={{ width, height }}
      aria-hidden="true"
    />
  );
}

export function TableSkeleton({ columns, rows = 5 }: { columns: number; rows?: number }) {
  return (
    <div className="table-container">
      <table className="table-base" role="table" aria-label="Cargando datos">
        <thead>
          <tr>
            {Array.from({ length: columns }).map((_, i) => (
              <th key={i} className="px-gutter-md py-gutter-sm">
                <SkeletonLoader variant="title" />
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {Array.from({ length: rows }).map((_, rowIndex) => (
            <tr key={rowIndex}>
              {Array.from({ length: columns }).map((_, colIndex) => (
                <td key={colIndex} className="px-gutter-md py-gutter-sm">
                  <SkeletonLoader variant="text" />
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

export function CardSkeleton({ count = 3 }: { count?: number }) {
  return (
    <div className="grid gap-gutter-md lg:grid-cols-3">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="card-elevated animate-pulse">
          <SkeletonLoader variant="card" />
        </div>
      ))}
    </div>
  );
}

export function KpiSkeleton({ count = 4 }: { count?: number }) {
  return (
    <div className="grid gap-gutter-md lg:grid-cols-2 xl:grid-cols-4">
      {Array.from({ length: count }).map((_, i) => (
        <div key={i} className="card-elevated animate-pulse">
          <div className="flex items-start justify-between gap-gutter-md">
            <div className="flex-1">
              <SkeletonLoader variant="text" width="60%" />
              <SkeletonLoader variant="title" className="mt-gutter-md" />
              <SkeletonLoader variant="text" width="40%" className="mt-gutter-xs" />
            </div>
            <SkeletonLoader variant="avatar" />
          </div>
        </div>
      ))}
    </div>
  );
}

export function ListSkeleton({ items = 5, hasAvatar = true, lines = 2 }: { items?: number; hasAvatar?: boolean; lines?: number }) {
  return (
    <div className="space-y-gutter-sm">
      {Array.from({ length: items }).map((_, i) => (
        <div key={i} className="card-elevated p-gutter-md animate-pulse flex items-start gap-gutter-md">
          {hasAvatar && <SkeletonLoader variant="avatar" />}
          <div className="flex-1 min-w-0 space-y-gutter-xs">
            <SkeletonLoader variant="title" width="40%" />
            {Array.from({ length: lines - 1 }).map((_, l) => (
              <SkeletonLoader variant="text" key={l} width={l === lines - 2 ? '60%' : '80%'} />
            ))}
          </div>
          <SkeletonLoader variant="button" />
        </div>
      ))}
    </div>
  );
}