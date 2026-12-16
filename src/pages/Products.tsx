// Nexus Affiliate Commerce AI - Product Discovery Page

import React, { useState, useMemo } from 'react';
import { clsx } from 'clsx';
import { Button } from '../components/ui/Button';
import { StatusBadge } from '../components/ui/StatusBadge';
import { DataTable } from '../components/ui/DataTable';
import { DetailDrawer } from '../components/ui/DetailDrawer';
import { CardSkeleton } from '../components/ui/States';
import { getMockAffiliateProducts, getMockAffiliateNetworks } from '../services/mockData';
import { formatMoney } from '../utils/formatters';
import { apiClient } from '../services/apiClient';
import type { AffiliateProduct, AffiliateNetwork } from '../types';
import type { Column } from '../components/ui/DataTable';

type BackendProduct = {
  id: string;
  name: string;
  description: string;
  price: number;
  currency: string;
  commission_rate: number;
  category: string;
  status: string;
  network: string;
};

type DataOrigin = 'real' | 'mock';

export function Products() {
  const [products, setProducts] = useState<AffiliateProduct[]>([]);
  const [networks, setNetworks] = useState<AffiliateNetwork[]>([]);
  const [backendProducts, setBackendProducts] = useState<BackendProduct[]>([]);
  const [loading, setLoading] = useState(true);
  const [dataOrigin, setDataOrigin] = useState<DataOrigin>('mock');
  const [backendError, setBackendError] = useState<string | null>(null);
  const [selectedProduct, setSelectedProduct] = useState<AffiliateProduct | null>(null);
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [viewMode, setViewMode] = useState<'grid' | 'table' | 'comparison'>('grid');
  const [comparisonProducts, setComparisonProducts] = useState<AffiliateProduct[]>([]);
  const [searchTerm, setSearchTerm] = useState('');
  const [categoryFilter, setCategoryFilter] = useState('');
  const [networkFilter, setNetworkFilter] = useState('');
  const [minCommission, setMinCommission] = useState(0);
  const [maxPrice, setMaxPrice] = useState(10000);

  React.useEffect(() => {
    let cancelled = false;
    const load = async () => {
      setLoading(true);
      setBackendError(null);
      if (apiClient.isMockMode()) {
        setDataOrigin('mock');
        setProducts(getMockAffiliateProducts());
        setNetworks(getMockAffiliateNetworks());
        setLoading(false);
        return;
      }
      setDataOrigin('real');
      try {
        const response = await apiClient.get<{ products: BackendProduct[]; total: number }>('/products');
        if (!cancelled) {
          setBackendProducts(response.products || []);
          setLoading(false);
        }
      } catch (error) {
        if (!cancelled) {
          setBackendError(error instanceof Error ? error.message : 'Error cargando productos');
          setLoading(false);
        }
      }
    };
    load();
    return () => { cancelled = true; };
  }, []);

  const filteredProducts = useMemo(() => {
    return products.filter((product) => {
      const matchesSearch = product.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
        product.description.toLowerCase().includes(searchTerm.toLowerCase());
      const matchesCategory = !categoryFilter || product.category === categoryFilter;
      const matchesNetwork = !networkFilter || product.network.id === networkFilter;
      const matchesCommission = product.commissionRate >= minCommission;
      const matchesPrice = product.price.amount <= maxPrice;
      return matchesSearch && matchesCategory && matchesNetwork && matchesCommission && matchesPrice;
    });
  }, [products, searchTerm, categoryFilter, networkFilter, minCommission, maxPrice]);

  const categories = useMemo(() => [...new Set(products.map(p => p.category))], [products]);

  const handleProductClick = (product: AffiliateProduct) => {
    setSelectedProduct(product);
    setDrawerOpen(true);
  };

  const toggleComparison = (product: AffiliateProduct) => {
    setComparisonProducts(prev => {
      const exists = prev.find(p => p.id === product.id);
      if (exists) {
        return prev.filter(p => p.id !== product.id);
      }
      if (prev.length >= 3) {
        return [...prev.slice(1), product];
      }
      return [...prev, product];
    });
  };

  const isInComparison = (product: AffiliateProduct) => comparisonProducts.some(p => p.id === product.id);

  const columns: Column<AffiliateProduct>[] = [
    { key: 'name', header: 'Producto', render: (_v: unknown, row: AffiliateProduct) => (
      <div>
        <p className="font-label text-label-md text-on-surface truncate max-w-xs">{row.name}</p>
        <p className="font-body text-body-sm text-on-surface-variant">{row.network.name} · {row.category}</p>
      </div>
    )},
    { key: 'price', header: 'Precio', render: (_v: unknown, row: AffiliateProduct) => formatMoney(row.price), align: 'right' },
    { key: 'commissionRate', header: 'Comisión', render: (_v: unknown, row: AffiliateProduct) => `${row.commissionRate}%`, align: 'right' },
    { key: 'commissionAmount', header: 'Monto', render: (_v: unknown, row: AffiliateProduct) => formatMoney(row.commissionAmount), align: 'right' },
    { key: 'epc', header: 'EPC', render: (_v: unknown, row: AffiliateProduct) => formatMoney(row.epc), align: 'right' },
    { key: 'conversionRate', header: 'Conv. %', render: (_v: unknown, row: AffiliateProduct) => `${row.conversionRate.toFixed(1)}%`, align: 'right' },
    { key: 'trend', header: 'Tendencia', render: (_v: unknown, row: AffiliateProduct) => (
      <span className={clsx('font-label text-label-sm', row.trend === 'rising' ? 'text-success' : row.trend === 'declining' ? 'text-error' : 'text-on-surface-variant')}>        {row.trend === 'rising' && '↑'}{row.trend === 'declining' && '↓'}{row.trend === 'stable' && '→'}      </span>
    ), align: 'center' },
    { key: 'actions', header: 'Acciones', render: (_v: unknown, row: AffiliateProduct) => (
      <div className="flex items-center gap-gutter-xs justify-center">
        <button className={clsx('btn-icon p-gutter-xs', isInComparison(row) ? 'bg-primary-container text-on-primary-container' : '')}
          onClick={() => toggleComparison(row)}
          aria-label={isInComparison(row) ? 'Quitar de comparación' : 'Añadir a comparación'}
        >
          <span className="material-symbols-outlined">{isInComparison(row) ? 'check' : 'add'}</span>
        </button>
        <button className="btn-icon p-gutter-xs" onClick={() => handleProductClick(row)} aria-label="Ver detalles">
          <span className="material-symbols-outlined">visibility</span>
        </button>
      </div>
    ), width: '100px', align: 'center' },
  ];

  const productCard = (product: AffiliateProduct) => (
    <article
      key={product.id}
      className={clsx('card-action relative', isInComparison(product) && 'ring-2 ring-primary')}
      onClick={() => handleProductClick(product)}
    >
      {isInComparison(product) && (
        <div className="absolute top-gutter-sm right-gutter-sm z-10">
          <StatusBadge variant="dot" dotColor="success">En comparación</StatusBadge>
        </div>
      )}
      <div className="aspect-video bg-surface-container flex items-center justify-center mb-gutter-md relative overflow-hidden">
        {product.images[0] && (
          <img src={product.images[0]} alt={product.name} className="w-full h-full object-cover opacity-60" />
        )}
        <span className="material-symbols-outlined text-on-surface-variant text-4xl" aria-hidden="true">image</span>
      </div>
      <div className="space-y-gutter-xs">
        <div className="flex items-start justify-between gap-gutter-sm">
          <span className="font-label text-label-sm text-primary">{product.network.name}</span>
          <StatusBadge variant={product.trend === 'rising' ? 'success' : product.trend === 'declining' ? 'error' : 'status'} dotColor={product.trend === 'rising' ? 'success' : product.trend === 'declining' ? 'error' : 'status'} showDot>
            {product.trend === 'rising' && 'Subiendo'}{product.trend === 'declining' && 'Bajando'}{product.trend === 'stable' && 'Estable'}
          </StatusBadge>
        </div>
        <h3 className="font-headline text-headline-md text-on-surface line-clamp-2">{product.name}</h3>
        <p className="font-body text-body-sm text-on-surface-variant line-clamp-2">{product.shortDescription}</p>
        <div className="flex items-center gap-gutter-md mt-gutter-sm pt-gutter-sm border-t border-outline-variant">
          <div className="flex-1">
            <p className="font-headline text-headline-md text-on-surface tabular-nums">{formatMoney(product.price)}</p>
            <p className="font-body text-body-sm text-success">Comisión: {product.commissionRate}% ({formatMoney(product.commissionAmount)})</p>
          </div>
          <div className="text-right">
            <p className="font-body text-body-sm text-on-surface-variant">EPC</p>
            <p className="font-mono text-mono-sm text-on-surface">{formatMoney(product.epc)}</p>
          </div>
        </div>
        <div className="flex items-center gap-gutter-sm pt-gutter-sm">
          <Button variant="secondary" size="sm" className="flex-1" leftIcon={<span className="material-symbols-outlined">visibility</span>} onClick={(e) => { e.stopPropagation(); handleProductClick(product); }}>
            Ver detalles
          </Button>
          <button
            className={clsx('btn-icon p-gutter-xs', isInComparison(product) ? 'bg-primary-container text-on-primary-container' : '')}
            onClick={(e) => { e.stopPropagation(); toggleComparison(product); }}
            aria-label={isInComparison(product) ? 'Quitar de comparación' : 'Añadir a comparación'}
          >
            <span className="material-symbols-outlined">{isInComparison(product) ? 'check' : 'add'}</span>
          </button>
        </div>
      </div>
    </article>
  );

  if (loading && products.length === 0) {
    return (
      <div className="space-y-gutter-lg">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="font-headline text-display-lg text-on-surface">Product Discovery</h1>
            <p className="font-body text-body-md text-on-surface-variant mt-gutter-xs">Descubrimiento y evaluación de productos afiliados</p>
          </div>
        </div>
        <CardSkeleton count={6} />
      </div>
    );
  }

  return (
    <div className="space-y-gutter-lg">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-gutter-md">
        <div>
          <h1 className="font-headline text-display-lg text-on-surface">Product Discovery</h1>
          <p className="font-body text-body-md text-on-surface-variant mt-gutter-xs">Descubrimiento y evaluación de productos afiliados</p>
        </div>
        <div className="flex items-center gap-gutter-sm">
          <Button variant="secondary" leftIcon={<span className="material-symbols-outlined">filter_list</span>}>
            Filtros avanzados
          </Button>
          <Button variant="primary" leftIcon={<span className="material-symbols-outlined">add</span>}>
            Importar productos
          </Button>
        </div>
      </div>

      {/* Origen de datos */}
      <div className={`flex items-center gap-gutter-sm px-gutter-md py-gutter-sm rounded-md ${
        dataOrigin === 'real'
          ? 'bg-success-container/10 border border-success text-success'
          : 'bg-surface-container-high border border-outline-variant text-on-surface-variant'
      }`}>
        <span className="material-symbols-outlined text-sm">
          {dataOrigin === 'real' ? 'public' : 'description'}
        </span>
        <span className="font-body text-body-sm font-medium">
          {dataOrigin === 'real'
            ? 'Datos reales del backend (API)'
            : 'Datos simulados (modo demo)'}
        </span>
      </div>

      {/* View Mode Toggle & Comparison Bar */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-gutter-md">
        <div className="flex items-center gap-gutter-sm border border-outline-variant rounded-md overflow-hidden">
          {(['grid', 'table', 'comparison'] as const).map((mode) => (
            <button
              key={mode}
              onClick={() => { setViewMode(mode); setComparisonProducts([]); }}
              className={clsx(
                'px-gutter-md py-gutter-sm font-label text-label-sm transition-colors',
                viewMode === mode
                  ? 'bg-primary-container text-on-primary-container'
                  : 'text-on-surface-variant hover:text-on-surface hover:bg-surface-container-high'
              )}
            >
              {mode === 'grid' && <span className="material-symbols-outlined">grid_view</span>}
              {mode === 'table' && <span className="material-symbols-outlined">view_list</span>}
              {mode === 'comparison' && <span className="material-symbols-outlined">compare_arrows</span>}
            </button>
          ))}
        </div>

        {comparisonProducts.length > 0 && (
          <div className="flex items-center gap-gutter-sm bg-primary-container/10 border border-primary rounded-md p-gutter-sm">
            <span className="font-label text-label-sm text-primary">Comparando {comparisonProducts.length}/3 productos</span>
            {comparisonProducts.map(p => (
              <span key={p.id} className="px-gutter-sm py-gutter-xs bg-primary-container text-on-primary-container rounded-sm font-body text-body-sm flex items-center gap-gutter-xs">
                {p.name}
                <button onClick={() => setComparisonProducts(prev => prev.filter(x => x.id !== p.id))} aria-label="Quitar">
                  <span className="material-symbols-outlined text-sm">close</span>
                </button>
              </span>
            ))}
            <Button variant="primary" size="sm" disabled={comparisonProducts.length < 2}>
              Comparar
            </Button>
          </div>
        )}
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
              placeholder="Buscar productos…"
              className="input-base pl-10"
              aria-label="Buscar productos"
            />
          </div>
          <select value={categoryFilter} onChange={(e) => setCategoryFilter(e.target.value)} className="input-base w-auto" aria-label="Categoría">
            <option value="">Todas las categorías</option>
            {categories.map(cat => <option key={cat} value={cat}>{cat}</option>)}
          </select>
          <select value={networkFilter} onChange={(e) => setNetworkFilter(e.target.value)} className="input-base w-auto" aria-label="Red de afiliados">
            <option value="">Todas las redes</option>
            {networks.map(net => <option key={net.id} value={net.id}>{net.name}</option>)}
          </select>
          <div className="flex items-center gap-gutter-sm">
            <label className="font-body text-body-sm text-on-surface-variant">Comisión ≥</label>
            <input type="number" value={minCommission} onChange={(e) => setMinCommission(Number(e.target.value))} min={0} max={100} className="input-base w-20" aria-label="Comisión mínima %" />
            <span className="font-body text-body-sm text-on-surface-variant">%</span>
          </div>
          <div className="flex items-center gap-gutter-sm">
            <label className="font-body text-body-sm text-on-surface-variant">Precio ≤</label>
            <input type="number" value={maxPrice} onChange={(e) => setMaxPrice(Number(e.target.value))} min={0} max={100000} className="input-base w-24" aria-label="Precio máximo" />
          </div>
        </div>
      </div>

      {/* Results */}
      <div className="flex items-center justify-between mb-gutter-md">
        <span className="font-body text-body-sm text-on-surface-variant">
          {dataOrigin === 'real' ? backendProducts.length : filteredProducts.length} productos encontrados
        </span>
      </div>

      {dataOrigin === 'real' ? (
        backendError ? (
          <div className="card-elevated p-gutter-md bg-error-container/10 border border-error text-error rounded-md">
            <p className="font-body text-body-md">{backendError}</p>
          </div>
        ) : (
          <div className="card-elevated p-gutter-md">
            <table className="min-w-full table-auto border-collapse border border-outline-variant">
            <thead>
              <tr className="text-on-surface-variant border-b border-outline-variant">
                <th className="text-left p-gutter-sm">Producto</th>
                <th className="text-right p-gutter-sm">Precio</th>
                <th className="text-left p-gutter-sm">Categoría</th>
                <th className="text-left p-gutter-sm">Red</th>
                <th className="text-right p-gutter-sm">Comisión</th>
              </tr>
            </thead>
            <tbody>
              {backendProducts.map((p) => (
                <tr key={p.id} className="border-b border-outline-variant/50 hover:bg-surface-container-high/50 transition-colors">
                  <td className="p-gutter-sm font-medium truncate max-w-xs">{p.name}</td>
                  <td className="text-right p-gutter-sm">
                    {p.price.toLocaleString('es-MX', { style: 'currency', currency: p.currency })}
                  </td>
                  <td className="p-gutter-sm">{p.category}</td>
                  <td className="p-gutter-sm">{p.network}</td>
                  <td className="text-right p-gutter-sm">{p.commission_rate}%</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )
      ) : (
        <>
          {viewMode === 'grid' ? (
        <div className="grid gap-gutter-md sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4">
          {filteredProducts.map(productCard)}
        </div>
      ) : viewMode === 'table' ? (
        <DataTable
          data={filteredProducts}
          columns={columns}
          variant="interactive"
          keyExtractor={(row) => row.id}
          onRowClick={handleProductClick}
          emptyMessage="No se encontraron productos con los filtros actuales"
        />
      ) : (
        <div className="card-elevated p-gutter-md">
          <h3 className="font-headline text-headline-md text-on-surface mb-gutter-md">Vista de comparación (selecciona hasta 3 productos)</h3>
          <div className="overflow-x-auto">
            <table className="w-full">
              <thead>
                <tr className="border-b border-outline-variant">
                  <th className="text-left p-gutter-sm font-title text-title-md text-on-surface-variant">Métrica</th>
                  {comparisonProducts.map(p => (
                    <th key={p.id} className="text-center p-gutter-sm font-title text-title-md text-on-surface">{p.name}</th>
                  ))}
                </tr>
              </thead>
              <tbody>
                {[
                  { key: 'price', label: 'Precio', format: (p: AffiliateProduct) => formatMoney(p.price) },
                  { key: 'commissionRate', label: 'Comisión %', format: (p: AffiliateProduct) => `${p.commissionRate}%` },
                  { key: 'commissionAmount', label: 'Comisión $', format: (p: AffiliateProduct) => formatMoney(p.commissionAmount) },
                  { key: 'epc', label: 'EPC', format: (p: AffiliateProduct) => formatMoney(p.epc) },
                  { key: 'conversionRate', label: 'Tasa conversión', format: (p: AffiliateProduct) => `${p.conversionRate.toFixed(1)}%` },
                  { key: 'trend', label: 'Tendencia', format: (p: AffiliateProduct) => p.trend },
                  { key: 'network', label: 'Red', format: (p: AffiliateProduct) => p.network.name },
                  { key: 'category', label: 'Categoría', format: (p: AffiliateProduct) => p.category },
                ].map((row) => (
                  <tr key={row.key} className="border-b border-outline-variant/50">
                    <td className="p-gutter-sm font-label text-label-md text-on-surface-variant">{row.label}</td>
                    {comparisonProducts.map(p => (
                      <td key={p.id} className="p-gutter-sm text-center font-body text-body-md text-on-surface">{row.format(p)}</td>
                    ))}
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
      </>)})

      {/* Product Detail Drawer */}
      <DetailDrawer
        isOpen={drawerOpen}
        onClose={() => { setDrawerOpen(false); setSelectedProduct(null); }}
        title={selectedProduct?.name || 'Detalle del producto'}
        subtitle={selectedProduct?.network.name}
        size="xl"
      >
        {selectedProduct && (
          <div className="space-y-gutter-lg">
            {/* Gallery */}
            <div className="aspect-video bg-surface-container rounded-md overflow-hidden relative">
              {selectedProduct.images[0] && (
                <img src={selectedProduct.images[0]} alt={selectedProduct.name} className="w-full h-full object-cover" />
              )}
              <span className="material-symbols-outlined text-on-surface-variant absolute top-gutter-md right-gutter-md" aria-hidden="true">fullscreen</span>
            </div>

            {/* Main Info */}
            <div className="grid gap-gutter-md lg:grid-cols-3">
              <div className="lg:col-span-2 space-y-gutter-md">
                <div>
                  <h3 className="font-headline text-headline-md text-on-surface mb-gutter-sm">Descripción</h3>
                  <p className="font-body text-body-md text-on-surface-variant text-pretty">{selectedProduct.description}</p>
                </div>
                <div className="grid gap-gutter-md sm:grid-cols-2">
                  <div className="card-elevated p-gutter-md">
                    <p className="font-body text-body-sm text-on-surface-variant">Precio</p>
                    <p className="font-headline text-headline-lg text-on-surface tabular-nums">{formatMoney(selectedProduct.price)}</p>
                    {selectedProduct.originalPrice && (
                      <p className="font-body text-body-sm text-on-surface-variant line-through">{formatMoney(selectedProduct.originalPrice)}</p>
                    )}
                  </div>
                  <div className="card-elevated p-gutter-md">
                    <p className="font-body text-body-sm text-on-surface-variant">Comisión</p>
                    <p className="font-headline text-headline-lg text-success tabular-nums">{selectedProduct.commissionRate}%</p>
                    <p className="font-body text-body-sm text-on-surface-variant">{formatMoney(selectedProduct.commissionAmount)} por venta</p>
                  </div>
                  <div className="card-elevated p-gutter-md">
                    <p className="font-body text-body-sm text-on-surface-variant">EPC</p>
                    <p className="font-headline text-headline-lg text-on-surface tabular-nums">{formatMoney(selectedProduct.epc)}</p>
                  </div>
                  <div className="card-elevated p-gutter-md">
                    <p className="font-body text-body-sm text-on-surface-variant">Tasa conversión</p>
                    <p className="font-headline text-headline-lg text-on-surface tabular-nums">{selectedProduct.conversionRate.toFixed(1)}%</p>
                  </div>
                </div>
                <div className="card-elevated p-gutter-md">
                  <h4 className="font-headline text-headline-md text-on-surface mb-gutter-sm">Enlace de afiliado</h4>
                  <div className="flex gap-gutter-sm">
                    <input
                      type="text"
                      value={selectedProduct.affiliateLink}
                      readOnly
                      className="flex-1 input-base font-mono text-mono-sm"
                    />
                    <Button variant="secondary" leftIcon={<span className="material-symbols-outlined">copy_content</span>} onClick={() => navigator.clipboard.writeText(selectedProduct.affiliateLink)}>
                      Copiar
                    </Button>
                  </div>
                </div>
              </div>
              <div className="space-y-gutter-md">
                <div className="card-elevated p-gutter-md">
                  <h4 className="font-headline text-headline-md text-on-surface mb-gutter-sm">Información básica</h4>
                  <dl className="space-y-gutter-sm">
                    <div className="flex justify-between"><dt className="text-on-surface-variant">Red</dt><dd className="font-medium">{selectedProduct.network.name}</dd></div>
                    <div className="flex justify-between"><dt className="text-on-surface-variant">Categoría</dt><dd className="font-medium">{selectedProduct.category}</dd></div>
                    <div className="flex justify-between"><dt className="text-on-surface-variant">Nicho</dt><dd className="font-medium">{selectedProduct.niche}</dd></div>
                    <div className="flex justify-between"><dt className="text-on-surface-variant">Público objetivo</dt><dd className="font-medium truncate max-w-xs">{selectedProduct.targetAudience}</dd></div>
                    <div className="flex justify-between"><dt className="text-on-surface-variant">Cookie</dt><dd className="font-medium">{selectedProduct.network.trackingCookieDays} días</dd></div>
                    <div className="flex justify-between"><dt className="text-on-surface-variant">Pago</dt><dd className="font-medium">{selectedProduct.network.paymentFrequency} (mín. {formatMoney(selectedProduct.network.paymentThreshold)})</dd></div>
                  </dl>
                </div>
                <div className="card-elevated p-gutter-md">
                  <h4 className="font-headline text-headline-md text-on-surface mb-gutter-sm">Ventajas</h4>
                  <ul className="space-y-gutter-xs">
                    {selectedProduct.advantages.map((adv, i) => (
                      <li key={i} className="flex items-start gap-gutter-sm text-body-md text-on-surface">
                        <span className="material-symbols-outlined text-success text-sm flex-shrink-0">check_circle</span>
                        {adv}
                      </li>
                    ))}
                  </ul>
                </div>
                <div className="card-elevated p-gutter-md">
                  <h4 className="font-headline text-headline-md text-on-surface mb-gutter-sm">Desventajas</h4>
                  <ul className="space-y-gutter-xs">
                    {selectedProduct.disadvantages.map((dis, i) => (
                      <li key={i} className="flex items-start gap-gutter-sm text-body-md text-on-surface">
                        <span className="material-symbols-outlined text-error text-sm flex-shrink-0">cancel</span>
                        {dis}
                      </li>
                    ))}
                  </ul>
                </div>
              </div>
            </div>

            {/* AI Recommendations */}
            <div className="card-elevated p-gutter-md border-l-4 border-primary">
              <h4 className="font-headline text-headline-md text-on-surface mb-gutter-sm flex items-center gap-gutter-sm">
                <span className="material-symbols-outlined text-primary">auto_awesome</span>
                Recomendaciones de IA
              </h4>
              <ul className="space-y-gutter-sm">
                {selectedProduct.aiRecommendations.map((rec, i) => (
                  <li key={i} className="font-body text-body-md text-on-surface">{rec}</li>
                ))}
              </ul>
            </div>

            {/* Actions */}
            <div className="flex items-center justify-end gap-gutter-sm pt-gutter-md border-t border-outline-variant">
              <Button variant="secondary" onClick={() => setDrawerOpen(false)}>Cerrar</Button>
              <Button variant="secondary" leftIcon={<span className="material-symbols-outlined">shopping_cart</span>}>
                Añadir al catálogo
              </Button>
              <Button variant="secondary" leftIcon={<span className="material-symbols-outlined">campaign</span>}>
                Crear campaña
              </Button>
              <Button variant="primary" leftIcon={<span className="material-symbols-outlined">web</span>}>
                Generar landing page
              </Button>
            </div>
          </div>
        )}
      </DetailDrawer>
    </div>
  );
}