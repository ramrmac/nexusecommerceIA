// Nexus Affiliate Commerce AI - Formatters

import type { Money, CurrencyCode, ISODateString } from '../types';

/**
 * Formatea un objeto Money como string de moneda
 */
export function formatMoney(money: Money, options: Intl.NumberFormatOptions = {}): string {
  const { amount, currency } = money;

  const defaultOptions: Intl.NumberFormatOptions = {
    style: 'currency',
    currency,
    minimumFractionDigits: currency === 'MXN' ? 2 : 2,
    maximumFractionDigits: 2,
    ...options,
  };

  // Locale basado en moneda
  const locale = currency === 'USD' ? 'en-US' : currency === 'EUR' ? 'de-DE' : 'es-MX';

  try {
    return new Intl.NumberFormat(locale, defaultOptions).format(amount);
  } catch {
    // Fallback simple
    const symbol = currency === 'USD' ? '$' : currency === 'EUR' ? '€' : '$';
    return `${symbol}${amount.toLocaleString(locale, { minimumFractionDigits: 2, maximumFractionDigits: 2 })}`;
  }
}

/**
 * Formatea un número con separadores de miles
 */
export function formatNumber(num: number, decimals = 0): string {
  return new Intl.NumberFormat('es-MX', {
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(num);
}

/**
 * Formatea un porcentaje
 */
export function formatPercent(value: number, decimals = 1): string {
  return new Intl.NumberFormat('es-MX', {
    style: 'percent',
    minimumFractionDigits: decimals,
    maximumFractionDigits: decimals,
  }).format(value / 100);
}

/**
 * Formatea una fecha relativa (hace X tiempo)
 */
export function formatRelativeTime(date: ISODateString | Date): string {
  const now = new Date();
  const then = typeof date === 'string' ? new Date(date) : date;
  const diffMs = now.getTime() - then.getTime();
  const diffSeconds = Math.floor(diffMs / 1000);
  const diffMinutes = Math.floor(diffSeconds / 60);
  const diffHours = Math.floor(diffMinutes / 60);
  const diffDays = Math.floor(diffHours / 24);
  const diffWeeks = Math.floor(diffDays / 7);
  const diffMonths = Math.floor(diffDays / 30);

  if (diffSeconds < 60) return 'hace un momento';
  if (diffMinutes < 60) return `hace ${diffMinutes} min`;
  if (diffHours < 24) return `hace ${diffHours} h`;
  if (diffDays < 7) return `hace ${diffDays} día${diffDays !== 1 ? 's' : ''}`;
  if (diffWeeks < 4) return `hace ${diffWeeks} semana${diffWeeks !== 1 ? 's' : ''}`;
  if (diffMonths < 12) return `hace ${diffMonths} mes${diffMonths !== 1 ? 'es' : ''}`;

  return formatDate(then);
}

/**
 * Formatea una fecha completa
 */
export function formatDate(date: ISODateString | Date, options: Intl.DateTimeFormatOptions = {}): string {
  const d = typeof date === 'string' ? new Date(date) : date;

  const defaultOptions: Intl.DateTimeFormatOptions = {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    ...options,
  };

  return new Intl.DateTimeFormat('es-MX', defaultOptions).format(d);
}

/**
 * Formatea fecha y hora
 */
export function formatDateTime(date: ISODateString | Date): string {
  return formatDate(date, {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
    hour: '2-digit',
    minute: '2-digit',
  });
}

/**
 * Formatea solo hora
 */
export function formatTime(date: ISODateString | Date): string {
  const d = typeof date === 'string' ? new Date(date) : date;
  return new Intl.DateTimeFormat('es-MX', {
    hour: '2-digit',
    minute: '2-digit',
  }).format(d);
}

/**
 * Formatea un número compacto (1.2K, 1.5M, etc.)
 */
export function formatCompactNumber(num: number): string {
  return new Intl.NumberFormat('es-MX', {
    notation: 'compact',
    compactDisplay: 'short',
    maximumFractionDigits: 1,
  }).format(num);
}

/**
 * Obtiene el color de tendencia
 */
export function getTrendColor(trend: 'up' | 'down' | 'stable' | 'neutral'): string {
  switch (trend) {
    case 'up':
      return 'text-success';
    case 'down':
      return 'text-error';
    default:
      return 'text-on-surface-variant';
  }
}

/**
 * Obtiene el icono de tendencia
 */
export function getTrendIcon(trend: 'up' | 'down' | 'stable' | 'neutral'): string {
  switch (trend) {
    case 'up':
      return 'trending_up';
    case 'down':
      return 'trending_down';
    default:
      return 'remove';
  }
}

/**
 * Clase CSS para números tabulares
 */
export const TABULAR_NUMS = 'tabular-nums font-mono';

/**
 * Trunca texto con elipsis
 */
export function truncate(text: string, maxLength: number): string {
  if (text.length <= maxLength) return text;
  return text.slice(0, maxLength - 1) + '…';
}

/**
 * Genera iniciales a partir de un nombre
 */
export function getInitials(name: string, maxLength = 2): string {
  return name
    .split(' ')
    .map((part) => part[0])
    .join('')
    .toUpperCase()
    .slice(0, maxLength);
}

/**
 * Formata un ID corto para mostrar
 */
export function formatShortId(id: string, length = 8): string {
  if (id.length <= length) return id;
  return `${id.slice(0, length)}…`;
}

/**
 * Parsea string de moneda a número
 */
export function parseMoneyString(str: string): number {
  return Number(str.replace(/[^\d.,-]/g, '').replace(',', '.'));
}