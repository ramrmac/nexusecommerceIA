// Nexus Affiliate Commerce AI - Pagos (Pey / CoDi)

import React, { useState, useCallback, useEffect, useMemo } from 'react';
import { useNavigate } from 'react-router-dom';
import { Button } from '../components/ui/Button';
import { StatusBadge, TransactionStatusBadges } from '../components/ui/StatusBadge';
import { DataTable, type Column } from '../components/ui/DataTable';
import { ErrorState } from '../components/ui/States';
import { Icon } from '../components/ui/Icon';
import { api } from '../services/apiClient';
import type { CobroResponse, CobroListResponse } from '../types';
import { formatMoney, formatRelativeTime } from '../utils/formatters';

type View = 'list' | 'create' | 'detail';

const DEFAULT_CURRENCY = 'MXN';
const PAYMENT_METHODS = [
  { value: 'codi_push', label: 'CoDi Push' },
  { value: 'payment_link', label: 'Payment Link' },
] as const;

export function Payments() {
  const navigate = useNavigate();
  const [view, setView] = useState<View>('list');
  const [transactions, setTransactions] = useState<CobroResponse[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | undefined>(undefined);
  const [creating, setCreating] = useState(false);
  const [createError, setCreateError] = useState<string | null>(null);
  const [cobroCreado, setCobroCreado] = useState<CobroResponse | null>(null);

  // Formulario de creación
  const [form, setForm] = useState({
    amount: '',
    currency: DEFAULT_CURRENCY,
    paymentMethod: 'codi_push' as const,
    customerName: '',
    customerEmail: '',
    customerPhone: '',
    expiresInMinutes: 30,
  });

  const loadTransactions = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.payments.getTransactions();
      const data: CobroListResponse = response as unknown as CobroListResponse;
      setTransactions(data.items || []);
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Error cargando transacciones';
      setError(message);
      setTransactions([]);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    loadTransactions();
  }, [loadTransactions]);

  const stats = useMemo(() => {
    const total = transactions.reduce((sum, t) => sum + t.amount, 0);
    const pending = transactions.filter(t => t.status === 'pending').length;
    const confirmed = transactions.filter(t => t.status === 'confirmed').length;
    const failed = transactions.filter(t => t.status === 'failed').length;
    const simulated = transactions.filter(t => t.isSimulated !== false).length;
    return { total, pending, confirmed, failed, simulated };
  }, [transactions]);

  const columns: Column<CobroResponse>[] = [
    { key: 'reference', header: 'Referencia', width: '20%' },
    { key: 'amount', header: 'Importe', align: 'right', width: '15%', render: (_, row) => {
      return formatMoney({ amount: row.amount, currency: row.currency as any });
    }},
    { key: 'status', header: 'Estado', width: '15%', render: (_, row) => {
      const badge = TransactionStatusBadges[row.status];
      const label = badge?.label || row.status;
      const isSimulated = row.isSimulated;
      return (
        <span className="flex items-center gap-gutter-xs">
          <StatusBadge variant={badge?.variant ?? 'status'} dotColor={badge?.dotColor}>
            {label}
          </StatusBadge>
          {isSimulated !== false && (
            <span className="text-xs text-on-surface-variant/60 uppercase tracking-wider">[Simulado]</span>
          )}
        </span>
      );
    }},
    { key: 'payment_method', header: 'Método', width: '15%' },
    { key: 'created_at', header: 'Fecha', width: '15%', render: (_, row) => {
      return row.created_at ? formatRelativeTime(row.created_at) : '-';
    }},
    { key: 'actions', header: '', width: '20%', render: (_, row) => (
      <Button
        variant="secondary"
        size="sm"
        onClick={() => openDetail(row.reference)}
      >
        Ver detalle
      </Button>
    )},
  ];

  const openDetail = (reference: string) => {
    setView('detail');
    navigate(`/payments/cobros/${reference}`);
  };

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    setCreateError(null);
    setCreating(true);

    try {
      const response = await api.payments.createCobro({
        amount: parseFloat(form.amount),
        currency: form.currency,
        payment_method: form.paymentMethod,
        customer_email: form.customerEmail || undefined,
        customer_phone: form.customerPhone || undefined,
        customer_name: form.customerName || undefined,
        expires_in_minutes: form.expiresInMinutes,
      });
      const cobro: CobroResponse = response as unknown as CobroResponse;
      setCobroCreado(cobro);
      setView('create');
      await loadTransactions();
    } catch (err) {
      const message = err instanceof Error ? err.message : 'Error creando cobro';
      setCreateError(message);
    } finally {
      setCreating(false);
    }
  };

  const handleAmountChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const value = e.target.value.replace(/[^0-9.,]/g, '');
    setForm({ ...form, amount: value });
  };

  if (view === 'create' && cobroCreado) {
    return (
      <div className="space-y-gutter-lg">
        <div>
          <h1 className="font-headline text-display-lg text-on-surface">Cobro creado</h1>
          <p className="font-body text-body-md text-on-surface-variant mt-gutter-xs">
            Tu solicitud de cobro ha sido registrada en el sistema.
          </p>
        </div>

        <div className="card-elevated p-gutter-lg">
          <div className="grid grid-cols-1 md:grid-cols-2 gap-gutter-lg">
            <div>
              <h3 className="font-label text-label-md text-on-surface-variant mb-gutter-sm">Referencia</h3>
              <p className="font-mono text-body-lg text-on-surface">{cobroCreado.reference}</p>
            </div>
            <div>
              <h3 className="font-label text-label-md text-on-surface-variant mb-gutter-sm">Importe</h3>
              <p className="font-mono text-body-lg text-on-surface">
                {formatMoney({ amount: cobroCreado.amount, currency: cobroCreado.currency as any })}
              </p>
            </div>
            <div>
              <h3 className="font-label text-label-md text-on-surface-variant mb-gutter-sm">Método de pago</h3>
              <p className="font-body text-body-md text-on-surface">{cobroCreado.payment_method}</p>
            </div>
            <div>
              <h3 className="font-label text-label-md text-on-surface-variant mb-gutter-sm">Estado</h3>
              <StatusBadge variant="dot" dotColor="status">
                {cobroCreado.status}
              </StatusBadge>
            </div>
            {cobroCreado.expires_at && (
              <div>
                <h3 className="font-label text-label-md text-on-surface-variant mb-gutter-sm">Expiración</h3>
                <p className="font-body text-body-md text-on-surface">{formatRelativeTime(cobroCreado.expires_at)}</p>
              </div>
            )}
            <div>
              <h3 className="font-label text-label-md text-on-surface-variant mb-gutter-sm">Tipo de operación</h3>
              <StatusBadge
                variant={cobroCreado.isSimulated !== false ? 'warning' : 'success'}
                dotColor={cobroCreado.isSimulated !== false ? 'warning' : 'success'}
              >
                {cobroCreado.isSimulated !== false ? 'Simulado (sandbox)' : 'Real'}
              </StatusBadge>
            </div>
          </div>

          {cobroCreado.payment_url && (
            <div className="mt-gutter-lg p-gutter-md bg-surface-variant/30 rounded-sm">
              <h3 className="font-label text-label-md text-on-surface-variant mb-gutter-sm">Enlace de pago</h3>
              <p className="font-mono text-body-sm text-on-surface break-all mb-gutter-md">{cobroCreado.payment_url}</p>
              <p className="font-body text-body-sm text-on-surface-variant">
                Comparte este enlace con tu cliente para que complete el pago.
              </p>
            </div>
          )}

          <div className="mt-gutter-lg flex gap-gutter-md">
            <Button variant="secondary" onClick={() => { setView('list'); setCobroCreado(null); navigate('/payments'); }}>
              Volver al listado
            </Button>
            <Button variant="primary" onClick={() => { setView('create'); setCobroCreado(null); }}>
              Crear otro cobro
            </Button>
          </div>
        </div>
      </div>
    );
  }

  if (view === 'detail') {
    return (
      <div className="space-y-gutter-lg">
        <div>
          <h1 className="font-headline text-display-lg text-on-surface">Detalle de cobro</h1>
          <p className="font-body text-body-md text-on-surface-variant mt-gutter-xs">
            Consulta el estado de una solicitud de cobro por su referencia.
          </p>
        </div>

        <div className="card-elevated p-gutter-lg">
          <p className="font-body text-body-sm text-on-surface-variant">
            Selecciona una transacción del listado para ver su detalle completo.
          </p>
        </div>

        <div className="flex gap-gutter-md">
          <Button variant="secondary" onClick={() => { setView('list'); navigate('/payments'); }}>
            Volver al listado
          </Button>
        </div>
      </div>
    );
  }

  // Vista principal: listado
  return (
    <div className="space-y-gutter-lg">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-gutter-md">
        <div>
          <h1 className="font-headline text-display-lg text-on-surface">Pagos — Pey / CoDi</h1>
          <p className="font-body text-body-md text-on-surface-variant mt-gutter-xs">
            Gestiona solicitudes de cobro y consulta el estado de tus transacciones.
          </p>
        </div>
        <Button variant="primary" onClick={() => setView('create')} leftIcon={<Icon name="add" size={18} />}>
          Nuevo cobro
        </Button>
      </div>

      {/* Estadísticas */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-gutter-md">
        <div className="card-elevated p-gutter-md">
          <div className="font-body text-body-sm text-on-surface-variant">Total transacciones</div>
          <div className="font-headline text-display-md text-on-surface">{transactions.length}</div>
          <div className="font-body text-body-xs text-on-surface-variant/60 mt-gutter-xs">
            {formatMoney({ amount: stats.total, currency: DEFAULT_CURRENCY as any })}
          </div>
        </div>
        <div className="card-elevated p-gutter-md">
          <div className="font-body text-body-sm text-on-surface-variant">Pendientes</div>
          <div className="font-headline text-display-md text-on-surface">{stats.pending}</div>
        </div>
        <div className="card-elevated p-gutter-md">
          <div className="font-body text-body-sm text-on-surface-variant">Confirmados</div>
          <div className="font-headline text-display-md text-on-surface">{stats.confirmed}</div>
        </div>
        <div className="card-elevated p-gutter-md">
          <div className="font-body text-body-sm text-on-surface-variant">Fallidos</div>
          <div className="font-headline text-display-md text-on-surface">{stats.failed}</div>
        </div>
        <div className="card-elevated p-gutter-md">
          <div className="font-body text-body-sm text-on-surface-variant">Simulados</div>
          <div className="font-headline text-display-md text-on-surface">{stats.simulated}</div>
        </div>
      </div>

      {/* Error general */}
      {error && (
        <ErrorState
          title="Error al cargar transacciones"
          description={error}
          actionLabel="Reintentar"
          onActionClick={loadTransactions}
        />
      )}

      {/* Formulario de creación */}
      <div className="card-elevated p-gutter-lg">
        <h2 className="font-headline text-headline-lg text-on-surface mb-gutter-md">Crear solicitud de cobro</h2>
        {createError && (
          <div className="mb-gutter-md p-gutter-md bg-error/10 border border-error/20 rounded-sm text-error text-body-sm">
            {createError}
          </div>
        )}
        <form onSubmit={handleCreate} className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-gutter-md">
          <div className="lg:col-span-2">
            <label className="font-label text-label-sm text-on-surface-variant block mb-gutter-xs">
              Importe
            </label>
            <div className="relative">
              <input
                type="text"
                value={form.amount}
                onChange={handleAmountChange}
                placeholder="0.00"
                className="input-base w-full pr-gutter-lg"
              />
              <span className="absolute right-gutter-md top-1/2 -translate-y-1/2 text-on-surface-variant/60">
                {form.currency}
              </span>
            </div>
            <p className="font-body text-body-xs text-on-surface-variant/60 mt-gutter-xs">
              Debe ser mayor que cero.
            </p>
          </div>

          <div className="flex items-end">
            <label className="font-label text-label-sm text-on-surface-variant block mb-gutter-xs">
              Moneda
            </label>
            <select
              value={form.currency}
              onChange={(e) => setForm({ ...form, currency: e.target.value })}
              className="input-base w-full"
            >
              <option value="MXN">MXN</option>
              <option value="USD">USD</option>
            </select>
          </div>

          <div>
            <label className="font-label text-label-sm text-on-surface-variant block mb-gutter-xs">
              Método de pago
            </label>
            <select
              value={form.paymentMethod}
              onChange={(e) => setForm({ ...form, paymentMethod: e.target.value as any })}
              className="input-base w-full"
            >
              {PAYMENT_METHODS.map((m) => (
                <option key={m.value} value={m.value}>{m.label}</option>
              ))}
            </select>
          </div>

          <div className="lg:col-span-2">
            <label className="font-label text-label-sm text-on-surface-variant block mb-gutter-xs">
              Nombre del cliente
            </label>
            <input
              type="text"
              value={form.customerName}
              onChange={(e) => setForm({ ...form, customerName: e.target.value })}
              placeholder="Nombre del cliente"
              className="input-base w-full"
            />
          </div>

          <div className="lg:col-span-2">
            <label className="font-label text-label-sm text-on-surface-variant block mb-gutter-xs">
              Correo electrónico
            </label>
            <input
              type="email"
              value={form.customerEmail}
              onChange={(e) => setForm({ ...form, customerEmail: e.target.value })}
              placeholder="cliente@ejemplo.com"
              className="input-base w-full"
            />
          </div>

          <div className="lg:col-span-2">
            <label className="font-label text-label-sm text-on-surface-variant block mb-gutter-xs">
              Teléfono (CoDi Push)
            </label>
            <input
              type="tel"
              value={form.customerPhone}
              onChange={(e) => setForm({ ...form, customerPhone: e.target.value })}
              placeholder="5512345678"
              className="input-base w-full"
            />
            <p className="font-body text-body-xs text-on-surface-variant/60 mt-gutter-xs">
              Obligatorio para CoDi Push (10 dígitos).
            </p>
          </div>

          <div className="flex items-end">
            <label className="font-label text-label-sm text-on-surface-variant block mb-gutter-xs">
              Expiración (minutos)
            </label>
            <input
              type="number"
              value={form.expiresInMinutes}
              onChange={(e) => setForm({ ...form, expiresInMinutes: parseInt(e.target.value) || 30 })}
              min="1"
              max="43200"
              className="input-base w-full"
            />
          </div>

          <div className="lg:col-span-3 flex items-end">
            <Button
              type="submit"
              variant="primary"
              isLoading={creating}
              disabled={creating}
              fullWidth
            >
              Crear solicitud de cobro
            </Button>
          </div>

          <div className="lg:col-span-3">
            <p className="font-body text-body-sm text-on-surface-variant/60">
              ⚠️ Operación en modo <strong>simulado (sandbox)</strong>. No se realizan cobros reales.
              Los datos se persisten en la base de datos con el indicador de simulación.
            </p>
          </div>
        </form>
      </div>

      {/* Historial de transacciones */}
      <div className="card-elevated">
        <h2 className="font-headline text-headline-lg text-on-surface mb-gutter-md">Historial de transacciones</h2>
        <DataTable
          data={transactions}
          columns={columns}
          keyExtractor={(row) => row.reference}
          loading={loading}
          emptyMessage="No hay transacciones registradas"
          errorMessage={error}
          onRetry={loadTransactions}
        />
      </div>
    </div>
  );
}
