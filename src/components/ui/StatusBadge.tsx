// Nexus Affiliate Commerce AI - Status Badge Component

import React from 'react';
import { clsx } from 'clsx';

export interface StatusBadgeProps {
  variant: 'success' | 'warning' | 'error' | 'status' | 'numeric' | 'dot';
  children: React.ReactNode;
  className?: string;
  dotColor?: 'success' | 'warning' | 'error' | 'status';
  showDot?: boolean;
}

const variantClasses = {
  success: 'badge-success',
  warning: 'badge-warning',
  error: 'badge-error',
  status: 'badge-status',
  numeric: 'badge-numeric',
  dot: 'badge-dot',
};

const dotColorClasses = {
  success: 'badge-dot-success',
  warning: 'badge-dot-warning',
  error: 'badge-dot-error',
  status: 'badge-dot-status',
};

export function StatusBadge({ variant, children, className, dotColor = 'status', showDot = true }: StatusBadgeProps) {
  const baseClass = variantClasses[variant];

  if (variant === 'dot') {
    const dotClass = dotColorClasses[dotColor];
    return (
      <span className={clsx(baseClass, dotClass, className)}>
        {showDot && <span className="w-1.5 h-1.5 rounded-full" aria-hidden="true" />}
        {children}
      </span>
    );
  }

  return (
    <span className={clsx(baseClass, className)}>
      {children}
    </span>
  );
}

// Badges de estado predefinidos para uso común
export const PipelineStageBadges: Record<string, { label: string; variant: StatusBadgeProps['variant']; dotColor?: StatusBadgeProps['dotColor'] }> = {
  new_leads: { label: 'Nuevos', variant: 'status', dotColor: 'status' },
  contacted: { label: 'Contactados', variant: 'dot', dotColor: 'status' },
  interested: { label: 'Interesados', variant: 'dot', dotColor: 'warning' },
  in_purchase_process: { label: 'En proceso', variant: 'dot', dotColor: 'warning' },
  converted: { label: 'Convertidos', variant: 'success', dotColor: 'success' },
  lost: { label: 'Perdidos', variant: 'error', dotColor: 'error' },
};

export const TransactionStatusBadges: Record<string, { label: string; variant: StatusBadgeProps['variant']; dotColor?: StatusBadgeProps['dotColor'] }> = {
  pending: { label: 'Pendiente', variant: 'dot', dotColor: 'status' },
  processing: { label: 'Procesando', variant: 'dot', dotColor: 'warning' },
  completed: { label: 'Completado', variant: 'success', dotColor: 'success' },
  failed: { label: 'Fallido', variant: 'error', dotColor: 'error' },
  cancelled: { label: 'Cancelado', variant: 'error', dotColor: 'error' },
  refunded: { label: 'Reembolsado', variant: 'warning', dotColor: 'warning' },
  partially_refunded: { label: 'Parcialmente reemb.', variant: 'warning', dotColor: 'warning' },
  disputed: { label: 'En disputa', variant: 'error', dotColor: 'error' },
  expired: { label: 'Expirado', variant: 'error', dotColor: 'error' },
};

export const AgentStatusBadges: Record<string, { label: string; variant: StatusBadgeProps['variant']; dotColor?: StatusBadgeProps['dotColor'] }> = {
  active: { label: 'Activo', variant: 'success', dotColor: 'success' },
  idle: { label: 'En espera', variant: 'status', dotColor: 'status' },
  paused: { label: 'Pausado', variant: 'warning', dotColor: 'warning' },
  error: { label: 'Error', variant: 'error', dotColor: 'error' },
};

export const IntegrationStatusBadges: Record<string, { label: string; variant: StatusBadgeProps['variant']; dotColor?: StatusBadgeProps['dotColor'] }> = {
  connected: { label: 'Conectado', variant: 'success', dotColor: 'success' },
  degraded: { label: 'Degradado', variant: 'warning', dotColor: 'warning' },
  disconnected: { label: 'Desconectado', variant: 'error', dotColor: 'error' },
  sandbox: { label: 'Sandbox', variant: 'status', dotColor: 'status' },
  demo: { label: 'Demo', variant: 'dot', dotColor: 'warning' },
};

export const ConversationStatusBadges: Record<string, { label: string; variant: StatusBadgeProps['variant']; dotColor?: StatusBadgeProps['dotColor'] }> = {
  open: { label: 'Abierta', variant: 'success', dotColor: 'success' },
  pending: { label: 'Pendiente', variant: 'warning', dotColor: 'warning' },
  closed: { label: 'Cerrada', variant: 'error', dotColor: 'error' },
  transferred: { label: 'Transferida', variant: 'status', dotColor: 'status' },
  bot_active: { label: 'Bot activo', variant: 'dot', dotColor: 'status' },
};

export const ConsentStatusBadges: Record<string, { label: string; variant: StatusBadgeProps['variant']; dotColor?: StatusBadgeProps['dotColor'] }> = {
  opted_in: { label: 'Opt-in', variant: 'success', dotColor: 'success' },
  opted_out: { label: 'Opt-out', variant: 'error', dotColor: 'error' },
  pending: { label: 'Pendiente', variant: 'warning', dotColor: 'warning' },
  unknown: { label: 'Desconocido', variant: 'status', dotColor: 'status' },
};

export const ReconciliationStatusBadges: Record<string, { label: string; variant: StatusBadgeProps['variant']; dotColor?: StatusBadgeProps['dotColor'] }> = {
  pending: { label: 'Pendiente', variant: 'dot', dotColor: 'status' },
  matched: { label: 'Conciliado', variant: 'success', dotColor: 'success' },
  unmatched: { label: 'Sin conciliar', variant: 'error', dotColor: 'error' },
  disputed: { label: 'En disputa', variant: 'error', dotColor: 'error' },
  manual_review: { label: 'Revisión manual', variant: 'warning', dotColor: 'warning' },
};