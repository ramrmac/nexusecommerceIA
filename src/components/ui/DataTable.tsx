// Nexus Affiliate Commerce AI - Data Table Component

import React, { useState, useMemo, forwardRef } from 'react';
import { clsx } from 'clsx';
import { Button } from './Button';
import { StatusBadge } from './StatusBadge';
import { useTableSort, usePagination } from '../../hooks';
import type { PaginationParams } from '../../types';

export interface Column<T> {
  key: string;
  header: string;
  render?: (value: unknown, row: T, index: number) => React.ReactNode;
  sortable?: boolean;
  width?: string;
  align?: 'left' | 'center' | 'right';
  className?: string;
}

export interface DataTableProps<T> {
  data: T[];
  columns: Column<T>[];
  variant?: 'standard' | 'interactive' | 'selectable';
  keyExtractor: (row: T) => string;
  onRowClick?: (row: T) => void;
  onSelectionChange?: (selectedKeys: string[]) => void;
  initialSelectedKeys?: string[];
  loading?: boolean;
  emptyMessage?: string;
  errorMessage?: string;
  onRetry?: () => void;
  pagination?: {
    enabled: boolean;
    pageSize?: number;
    serverSide?: boolean;
    total?: number;
    onPageChange?: (params: PaginationParams) => void;
  };
  sort?: {
    serverSide?: boolean;
    initialSortBy?: string;
    initialSortOrder?: 'asc' | 'desc';
  };
  className?: string;
  rowClassName?: (row: T, index: number) => string;
}

function TableSkeleton({ columns, rows = 5 }: { columns: Column<any>[]; rows?: number }) {
  return (
    <div className="table-container">
      <table className="table-base" role="table">
        <thead>
          <tr>
            {columns.map((col) => (
              <th key={col.key} className={clsx(col.align && `text-${col.align}`, col.width && `w-[${col.width}]`)}>
                <div className="skeleton skeleton-text h-4 w-full" />
              </th>
            ))}
          </tr>
        </thead>
        <tbody>
          {Array.from({ length: rows }).map((_, i) => (
            <tr key={i}>
              {columns.map((col) => (
                <td key={col.key} className={clsx(col.align && `text-${col.align}`)}>
                  <div className="skeleton skeleton-text h-4 w-3/4" />
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}

function EmptyState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="empty-state">
      <span className="material-symbols-outlined empty-state-icon" aria-hidden="true">inbox</span>
      <h3 className="empty-state-title">Sin resultados</h3>
      <p className="empty-state-description">{message}</p>
      {onRetry && (
        <Button variant="secondary" size="sm" leftIcon={<span className="material-symbols-outlined">refresh</span>} onClick={onRetry}>
          Reintentar
        </Button>
      )}
    </div>
  );
}

function ErrorState({ message, onRetry }: { message: string; onRetry?: () => void }) {
  return (
    <div className="error-state">
      <span className="material-symbols-outlined error-state-icon" aria-hidden="true">error_outline</span>
      <h3 className="error-state-title">Error al cargar datos</h3>
      <p className="error-state-description">{message}</p>
      {onRetry && (
        <Button variant="primary" size="sm" leftIcon={<span className="material-symbols-outlined">refresh</span>} onClick={onRetry}>
          Reintentar
      </Button>
      )}
    </div>
  );
}

export function DataTable<T>({
  data,
  columns,
  variant = 'standard',
  keyExtractor,
  onRowClick,
  onSelectionChange,
  initialSelectedKeys = [],
  loading = false,
  emptyMessage = 'No hay datos disponibles',
  errorMessage,
  onRetry,
  pagination,
  sort,
  className,
  rowClassName,
}: DataTableProps<T>) {
  const [selectedKeys, setSelectedKeys] = useState<Set<string>>(new Set(initialSelectedKeys));

  const { sortedData, sortState, handleSort, getSortIndicator } = useTableSort(data, sort ? {
    sortBy: sort.initialSortBy || null,
    sortOrder: sort.initialSortOrder || 'asc',
  } : undefined);

  const { page, pageSize, total, totalPages, setPage, setPageSize, setTotal, hasNext, hasPrev } = usePagination(
    pagination?.pageSize
  );

  const displayData = pagination?.serverSide ? data : sortedData.slice((page - 1) * pageSize, page * pageSize);

  const handleSelectAll = (checked: boolean) => {
    if (checked) {
      const newKeys = new Set(displayData.map(keyExtractor));
      setSelectedKeys(newKeys);
      onSelectionChange?.(Array.from(newKeys));
    } else {
      setSelectedKeys(new Set());
      onSelectionChange?.([]);
    }
  };

  const handleSelectRow = (key: string, checked: boolean) => {
    const newKeys = new Set(selectedKeys);
    if (checked) {
      newKeys.add(key);
    } else {
      newKeys.delete(key);
    }
    setSelectedKeys(newKeys);
    onSelectionChange?.(Array.from(newKeys));
  };

  const isRowSelected = (key: string) => selectedKeys.has(key);
  const isAllSelected = displayData.length > 0 && displayData.every(row => isRowSelected(keyExtractor(row)));

  if (loading) {
    return <TableSkeleton columns={columns} />;
  }

  if (errorMessage) {
    return <ErrorState message={errorMessage} onRetry={onRetry} />;
  }

  if (displayData.length === 0) {
    return <EmptyState message={emptyMessage} onRetry={onRetry} />;
  }

  return (
    <div className={clsx('overflow-hidden rounded-md border border-outline-variant', className)}>
      <div className="table-container">
        <table className="table-base" role={variant === 'interactive' || variant === 'selectable' ? 'grid' : 'table'}>
          <thead>
            <tr>
              {variant === 'selectable' && (
                <th className="w-12 text-center">
                  <input
                    type="checkbox"
                    checked={isAllSelected}
                    onChange={(e) => handleSelectAll(e.target.checked)}
                    aria-label="Seleccionar todo"
                    className="w-4 h-4 rounded border-outline-variant text-primary focus:ring-primary"
                  />
                </th>
              )}
              {columns.map((col) => (
                <th
                  key={col.key}
                  className={clsx(
                    col.align && `text-${col.align}`,
                    col.width && `w-[${col.width}]`,
                    col.sortable && 'cursor-pointer select-none hover:bg-surface-container-highest'
                  )}
                  style={{ width: col.width }}
                  onClick={col.sortable && !sort?.serverSide ? () => handleSort(col.key) : undefined}
                  aria-sort={col.sortable && sortState.sortBy === col.key ? (sortState.sortOrder === 'asc' ? 'ascending' : 'descending') : 'none'}
                >
                  <div className="flex items-center gap-gutter-xs">
                    <span>{col.header}</span>
                    {col.sortable && (
                      <span className="material-symbols-outlined text-xs text-on-surface-variant" aria-hidden="true">
                        {getSortIndicator(col.key) === '↑' ? 'arrow_upward' : getSortIndicator(col.key) === '↓' ? 'arrow_downward' : 'unfold_more'}
                      </span>
                    )}
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody>
            {displayData.map((row, index) => {
              const key = keyExtractor(row);
              const isSelected = isRowSelected(key);

              return (
                <tr
                  key={key}
                  className={clsx(
                    isSelected && 'selected',
                    onRowClick && 'cursor-pointer',
                    rowClassName?.(row, index)
                  )}
                  onClick={onRowClick ? () => onRowClick(row) : undefined}
                  onDoubleClick={variant === 'selectable' ? () => handleSelectRow(key, !isSelected) : undefined}
                  role={variant === 'interactive' || variant === 'selectable' ? 'row' : undefined}
                  aria-selected={variant === 'selectable' ? isSelected : undefined}
                >
                  {variant === 'selectable' && (
                    <td className="w-12 text-center">
                      <input
                        type="checkbox"
                        checked={isSelected}
                        onChange={(e) => {
                          e.stopPropagation();
                          handleSelectRow(key, e.target.checked);
                        }}
                        aria-label={`Seleccionar fila ${index + 1}`}
                        className="w-4 h-4 rounded border-outline-variant text-primary focus:ring-primary"
                      />
                    </td>
                  )}
                  {columns.map((col) => (
                    <td
                      key={col.key}
                      className={clsx(
                        col.align && `text-${col.align}`,
                        col.className
                      )}
                    >
                      {col.render
                        ? col.render((row as Record<string, unknown>)[col.key], row, index)
                        : String((row as Record<string, unknown>)[col.key] ?? '')}
                    </td>
                  ))}
                </tr>
              );
            })}
          </tbody>
        </table>
      </div>

      {pagination?.enabled && !pagination?.serverSide && totalPages > 1 && (
        <div className="flex items-center justify-between px-gutter-md py-gutter-sm border-t border-outline-variant bg-surface-container-low">
          <div className="font-body text-body-sm text-on-surface-variant">
            Mostrando {((page - 1) * pageSize) + 1} - {Math.min(page * pageSize, total)} de {total} resultados
          </div>
          <div className="flex items-center gap-gutter-sm">
            <select
              value={pageSize}
              onChange={(e) => setPageSize(Number(e.target.value))}
              className="input-base w-auto px-gutter-sm py-gutter-xs text-body-sm"
              aria-label="Resultados por página"
            >
              {[10, 20, 50, 100].map((size) => (
                <option key={size} value={size}>{size} por página</option>
              ))}
            </select>
            <Button
              variant="icon"
              size="sm"
              leftIcon={<span className="material-symbols-outlined">chevron_left</span>}
              onClick={() => setPage(page - 1)}
              disabled={!hasPrev}
              aria-label="Página anterior"
            />
            <span className="font-body text-body-sm text-on-surface-variant w-16 text-center">
              {page} / {totalPages}
            </span>
            <Button
              variant="icon"
              size="sm"
              rightIcon={<span className="material-symbols-outlined">chevron_right</span>}
              onClick={() => setPage(page + 1)}
              disabled={!hasNext}
              aria-label="Página siguiente"
            />
          </div>
        </div>
      )}

      {pagination?.enabled && pagination?.serverSide && (
        <div className="flex items-center justify-between px-gutter-md py-gutter-sm border-t border-outline-variant bg-surface-container-low">
          <div className="font-body text-body-sm text-on-surface-variant">
            Total: {pagination.total ?? total} resultados
          </div>
          <div className="flex items-center gap-gutter-sm">
            <Button
              variant="icon"
              size="sm"
              leftIcon={<span className="material-symbols-outlined">chevron_left</span>}
              onClick={() => pagination.onPageChange?.({ ...{ page: page - 1, pageSize, sortBy: sortState.sortBy || undefined, sortOrder: sortState.sortOrder }, page: page - 1 })}
              disabled={!hasPrev}
              aria-label="Página anterior"
            />
            <span className="font-body text-body-sm text-on-surface-variant w-16 text-center">
              {page}
            </span>
            <Button
              variant="icon"
              size="sm"
              rightIcon={<span className="material-symbols-outlined">chevron_right</span>}
              onClick={() => pagination.onPageChange?.({ ...{ page: page + 1, pageSize, sortBy: sortState.sortBy || undefined, sortOrder: sortState.sortOrder }, page: page + 1 })}
              disabled={!hasNext}
              aria-label="Página siguiente"
            />
          </div>
        </div>
      )}
    </div>
  );
}