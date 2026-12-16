// Nexus Affiliate Commerce AI - Chart Components

import { useMemo } from 'react';
import {
  LineChart,
  Line,
  AreaChart,
  Area,
  BarChart,
  Bar,
  PieChart,
  Pie,
  Cell,
  XAxis,
  YAxis,
  Tooltip,
  Legend,
  ResponsiveContainer,
  CartesianGrid,
  ComposedChart,
  type TooltipPayloadEntry,
  type TooltipPayload,
} from 'recharts';
import { clsx } from 'clsx';
import type { TimeSeriesData, TimeSeriesPoint } from '../../types';

// Helper para formateadores de tooltip de recharts.
// Tipos correctos según recharts v3:
// formatter: (value, name, item, index, payload) => ReactNode | [ReactNode, ReactNode]
// labelFormatter: (label: ReactNode, payload) => ReactNode
const tooltipFormatter2 = (fn: (value: number | string, name: string) => React.ReactNode): NonNullable<React.ComponentProps<typeof Tooltip>['formatter']> =>
  ((value: number | string, name: string, _item: TooltipPayloadEntry, _index: number, _payload: TooltipPayload) => fn(value, name)) as NonNullable<React.ComponentProps<typeof Tooltip>['formatter']>;

const tooltipFormatter1 = (fn: (value: number | string) => React.ReactNode): NonNullable<React.ComponentProps<typeof Tooltip>['formatter']> =>
  ((value: number | string, _name: string, _item: TooltipPayloadEntry, _index: number, _payload: TooltipPayload) => fn(value)) as NonNullable<React.ComponentProps<typeof Tooltip>['formatter']>;

const labelFormatterDate = (label: React.ReactNode): React.ReactNode => {
  const str = typeof label === 'string' || typeof label === 'number' ? String(label) : '';
  const date = new Date(str);
  return isNaN(date.getTime()) ? label : date.toLocaleDateString('es-MX', { weekday: 'short', day: '2-digit', month: '2-digit' });
};


// Colores del sistema de diseño
const CHART_COLORS = {
  primary: '#D2BBFF',
  secondary: '#4CD7F6',
  success: '#34D399',
  warning: '#FBBF24',
  error: '#FFB4AB',
  surfaceContainer: '#1C2027',
  surfaceContainerHigh: '#262A32',
  outlineVariant: '#2D3038',
  onSurfaceVariant: '#958DA1',
  onSurface: '#DFE2EC',
};

const tooltipStyle = {
  backgroundColor: CHART_COLORS.surfaceContainer,
  border: `1px solid ${CHART_COLORS.outlineVariant}`,
  borderRadius: '10px',
  boxShadow: '0 4px 8px 0 rgb(0 0 0 / 0.3), 0 4px 12px 4px rgb(0 0 0 / 0.15)',
  color: CHART_COLORS.onSurface,
};

const labelStyle = {
  fill: CHART_COLORS.onSurfaceVariant,
  fontSize: '12px',
  fontFamily: '"Instrument Sans", sans-serif',
};

const axisLineStyle = {
  stroke: CHART_COLORS.outlineVariant,
};


// ============================================
// LineChart - Series temporales
// ============================================

export interface LineChartProps extends BaseChartProps {
  series: TimeSeriesData[];
  stacked?: boolean;
  curveType?: 'linear' | 'monotone' | 'natural' | 'step' | 'stepBefore' | 'stepAfter';
  dot?: boolean;
  activeDot?: boolean;
}

interface BaseChartProps {
  data: TimeSeriesPoint[];
  height?: number;
  className?: string;
  showLegend?: boolean;
  showGrid?: boolean;
  showTooltip?: boolean;
  xAxisKey?: string;
  yAxisKey?: string;
}

export function LineChartComponent({
  series,
  data,
  height = 300,
  className,
  showLegend = true,
  showGrid = true,
  showTooltip = true,
  xAxisKey = 'date',
  yAxisKey = 'value',
  stacked = false,
  curveType = 'monotone',
  dot = false,
  activeDot = true,
}: LineChartProps) {
  const allData = useMemo(() => {
    if (!data.length) return [];
    const map = new Map<string, Record<string, unknown>>();
    data.forEach((point) => {
      const key = point[xAxisKey as keyof TimeSeriesPoint] as string;
      if (!map.has(key)) {
        map.set(key, { [xAxisKey]: key });
      }
    });
    series.forEach((s) => {
      s.data.forEach((point) => {
        const key = point[xAxisKey as keyof TimeSeriesPoint] as string;
        const existing = map.get(key) || { [xAxisKey]: key };
        existing[s.label] = point[yAxisKey as keyof TimeSeriesPoint];
        map.set(key, existing);
      });
    });
    return Array.from(map.values()).sort((a, b) =>
      String(a[xAxisKey]).localeCompare(String(b[xAxisKey]))
    );
  }, [data, series, xAxisKey, yAxisKey]);

  const typeColors = {
    income: CHART_COLORS.success,
    expense: CHART_COLORS.error,
    leads: CHART_COLORS.primary,
    conversions: CHART_COLORS.secondary,
    commissions: CHART_COLORS.warning,
  } as const;

  return (
    <div className={clsx('w-full', className)} style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <LineChart data={allData} margin={{ top: 20, right: 30, left: 0, bottom: 0 }}>
          {showGrid && <CartesianGrid vertical={false} horizontal={true} strokeDasharray="4 4" stroke={CHART_COLORS.outlineVariant} />}
          <XAxis
            dataKey={xAxisKey}
            tickFormatter={(value) => new Date(value).toLocaleDateString('es-MX', { day: '2-digit', month: '2-digit' })}
            tickLine={false}
            axisLine={axisLineStyle}
            tick={labelStyle}
            interval="preserveStartEnd"
          />
          <YAxis
            tickFormatter={(value) => {
              if (value >= 1000000) return `${(value / 1000000).toFixed(1)}M`;
              if (value >= 1000) return `${(value / 1000).toFixed(1)}K`;
              return value.toLocaleString('es-MX');
            }}
            tickLine={false}
            axisLine={axisLineStyle}
            tick={labelStyle}
          />
          {showTooltip && (
            <Tooltip
              contentStyle={tooltipStyle}
              labelFormatter={labelFormatterDate}
              formatter={tooltipFormatter2((value, name) => `${(value ?? 0).toLocaleString('es-MX')} ${name}`)}
            />
          )}
          {showLegend && (
            <Legend
              layout="horizontal"
              align="center"
              verticalAlign="top"
              iconType="circle"
              iconSize={8}
              wrapperStyle={{ paddingTop: '10px' }}
              formatter={(label) => label}
            />
          )}
          {series.map((s, index) => (
            <Line
              key={s.label}
              type={curveType}
              dataKey={s.label}
              stroke={typeColors[s.type as keyof typeof typeColors] || s.color || CHART_COLORS.primary}
              strokeWidth={2}
              dot={dot ? { r: 4, strokeWidth: 2 } : false}
              activeDot={activeDot ? { r: 6, strokeWidth: 2 } : false}
              isAnimationActive={true}
              animationDuration={800}
              animationEasing="ease-out"
            />
          ))}
        </LineChart>
      </ResponsiveContainer>
    </div>
  );
}

// ============================================
// AreaChart - Series temporales apiladas
// ============================================

export interface AreaChartProps extends BaseChartProps {
  series: TimeSeriesData[];
  stacked?: boolean;
  opacity?: number;
}

export function AreaChartComponent({
  series,
  data,
  height = 300,
  className,
  showLegend = true,
  showGrid = true,
  showTooltip = true,
  xAxisKey = 'date',
  yAxisKey = 'value',
  stacked = true,
  opacity = 0.3,
}: AreaChartProps) {
  const allData = useMemo(() => {
    if (!data.length) return [];
    const map = new Map<string, Record<string, unknown>>();
    data.forEach((point) => {
      const key = point[xAxisKey as keyof TimeSeriesPoint] as string;
      if (!map.has(key)) {
        map.set(key, { [xAxisKey]: key });
      }
    });
    series.forEach((s) => {
      s.data.forEach((point) => {
        const key = point[xAxisKey as keyof TimeSeriesPoint] as string;
        const existing = map.get(key) || { [xAxisKey]: key };
        existing[s.label] = point[yAxisKey as keyof TimeSeriesPoint];
        map.set(key, existing);
      });
    });
    return Array.from(map.values()).sort((a, b) =>
      String(a[xAxisKey]).localeCompare(String(b[xAxisKey]))
    );
  }, [data, series, xAxisKey, yAxisKey]);

  const typeColors = {
    income: CHART_COLORS.success,
    expense: CHART_COLORS.error,
    leads: CHART_COLORS.primary,
    conversions: CHART_COLORS.secondary,
    commissions: CHART_COLORS.warning,
  } as const;

  return (
    <div className={clsx('w-full', className)} style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <AreaChart data={allData} margin={{ top: 20, right: 30, left: 0, bottom: 0 }}>
          {showGrid && <CartesianGrid vertical={false} horizontal={true} strokeDasharray="4 4" stroke={CHART_COLORS.outlineVariant} />}
          <XAxis
            dataKey={xAxisKey}
            tickFormatter={(value) => new Date(value).toLocaleDateString('es-MX', { day: '2-digit', month: '2-digit' })}
            tickLine={false}
            axisLine={axisLineStyle}
            tick={labelStyle}
            interval="preserveStartEnd"
          />
          <YAxis
            tickFormatter={(value) => {
              if (value >= 1000000) return `${(value / 1000000).toFixed(1)}M`;
              if (value >= 1000) return `${(value / 1000).toFixed(1)}K`;
              return value.toLocaleString('es-MX');
            }}
            tickLine={false}
            axisLine={axisLineStyle}
            tick={labelStyle}
            orientation="left"
          />
          {showTooltip && (
            <Tooltip
              contentStyle={tooltipStyle}
              labelFormatter={labelFormatterDate}
              formatter={tooltipFormatter2((value, name) => `${(value ?? 0).toLocaleString('es-MX')} ${name}`)}
            />
          )}
          {showLegend && (
            <Legend
              layout="horizontal"
              align="center"
              verticalAlign="top"
              iconType="circle"
              iconSize={8}
              wrapperStyle={{ paddingTop: '10px' }}
            />
          )}
          {series.map((s, index) => (
            <Area
              key={s.label}
              type="monotone"
              dataKey={s.label}
              stroke={typeColors[s.type as keyof typeof typeColors] || s.color || CHART_COLORS.primary}
              fill={typeColors[s.type as keyof typeof typeColors] || s.color || CHART_COLORS.primary}
              fillOpacity={opacity}
              strokeWidth={2}
              isAnimationActive={true}
              animationDuration={800}
              animationEasing="ease-out"
              stackId={stacked ? 'stack' : undefined}
            />
          ))}
        </AreaChart>
      </ResponsiveContainer>
    </div>
  );
}

// ============================================
// BarChart - Gráficas de barras
// ============================================

export interface BarChartDataItem {
  label: string;
  value: number;
  color?: string;
}

export interface BarChartProps {
  data: BarChartDataItem[];
  height?: number;
  className?: string;
  showTooltip?: boolean;
  showGrid?: boolean;
  horizontal?: boolean;
  stacked?: boolean;
  maxBarSize?: number;
}

export function BarChartComponent({
  data,
  height = 300,
  className,
  showTooltip = true,
  showGrid = true,
  horizontal = false,
  stacked = false,
  maxBarSize = 40,
}: BarChartProps) {
  if (horizontal) {
    return (
      <div className={clsx('w-full', className)} style={{ height }}>
        <ResponsiveContainer width="100%" height="100%">
          <BarChart
            layout="horizontal"
            data={data}
            margin={{ top: 20, right: 30, left: 0, bottom: 60 }}
          >
            <CartesianGrid vertical={false} horizontal={true} strokeDasharray="4 4" stroke={CHART_COLORS.outlineVariant} />
            <XAxis
              dataKey="label"
              tickLine={false}
              axisLine={axisLineStyle}
              tick={labelStyle}
              tickFormatter={(value) => String(value).length > 15 ? String(value).slice(0, 15) + '…' : String(value)}
            />
            <YAxis
              tickFormatter={(value) => {
                if (value >= 1000000) return `${(value / 1000000).toFixed(1)}M`;
                if (value >= 1000) return `${(value / 1000).toFixed(1)}K`;
                return value.toLocaleString('es-MX');
              }}
              tickLine={false}
              axisLine={axisLineStyle}
              tick={labelStyle}
              orientation="left"
            />
            {showTooltip && (
              <Tooltip
                contentStyle={tooltipStyle}
                formatter={tooltipFormatter1((value) => (value ?? 0).toLocaleString('es-MX'))}
              />
            )}
            {data.map((item, index) => (
              <Bar
                key={item.label}
                dataKey="value"
                fill={item.color || CHART_COLORS.primary}
                maxBarSize={maxBarSize}
                radius={[0, 6, 6, 0]}
                isAnimationActive={true}
                animationDuration={800}
                animationEasing="ease-out"
                stackId={stacked ? 'stack' : undefined}
              />
            ))}
          </BarChart>
        </ResponsiveContainer>
      </div>
    );
  }

  return (
    <div className={clsx('w-full', className)} style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <BarChart
          layout="vertical"
          data={data}
          margin={{ top: 20, right: 30, left: 60, bottom: 60 }}
        >
          <CartesianGrid vertical={false} horizontal={true} strokeDasharray="4 4" stroke={CHART_COLORS.outlineVariant} />
          <XAxis
            type="category"
            dataKey="label"
            width={100}
            tickLine={false}
            axisLine={axisLineStyle}
            tick={labelStyle}
          />
          <YAxis
            tickFormatter={(value) => {
              if (value >= 1000000) return `${(value / 1000000).toFixed(1)}M`;
              if (value >= 1000) return `${(value / 1000).toFixed(1)}K`;
              return value.toLocaleString('es-MX');
            }}
            tickLine={false}
            axisLine={axisLineStyle}
            tick={labelStyle}
          />
          {showTooltip && (
            <Tooltip
              contentStyle={tooltipStyle}
              formatter={tooltipFormatter1((value) => (value ?? 0).toLocaleString('es-MX'))}
            />
          )}
          {data.map((item, index) => (
            <Bar
              key={item.label}
              dataKey="value"
              fill={item.color || CHART_COLORS.primary}
              maxBarSize={maxBarSize}
              radius={[6, 6, 0, 0]}
              isAnimationActive={true}
              animationDuration={800}
              animationEasing="ease-out"
              stackId={stacked ? 'stack' : undefined}
            />
          ))}
        </BarChart>
      </ResponsiveContainer>
    </div>
  );
}

// ============================================
// PieChart - Gráficas de pastel/donut
// ============================================

export interface PieChartDataItem {
  name: string;
  value: number;
  color?: string;
}

export interface PieChartProps {
  data: PieChartDataItem[];
  height?: number;
  className?: string;
  showTooltip?: boolean;
  showLegend?: boolean;
  innerRadius?: number;
  outerRadius?: number;
  labelFormatter?: (value: number, name: string) => string;
}

const COLORS = [CHART_COLORS.primary, CHART_COLORS.secondary, CHART_COLORS.success, CHART_COLORS.warning, CHART_COLORS.error];

export function PieChartComponent({
  data,
  height = 300,
  className,
  showTooltip = true,
  showLegend = true,
  innerRadius = 60,
  outerRadius = 100,
  labelFormatter,
}: PieChartProps) {
  return (
    <div className={clsx('w-full', className)} style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <PieChart>
          <Pie
            data={data}
            cx="50%"
            cy="50%"
            innerRadius={innerRadius}
            outerRadius={outerRadius}
            paddingAngle={2}
            dataKey="value"
            nameKey="name"
            label={({ name, value, percent }) => `${name} ${((percent ?? 0) * 100).toFixed(1)}%`}
            labelLine={false}
            animationDuration={800}
            animationEasing="ease-out"
          >
            {data.map((item, index) => (
              <Cell key={item.name} fill={item.color || COLORS[index % COLORS.length]} />
            ))}
          </Pie>
          {showTooltip && (
            <Tooltip
              contentStyle={tooltipStyle}
              formatter={tooltipFormatter2((value, name) => `${(value ?? 0).toLocaleString('es-MX')} ${labelFormatter ? labelFormatter(value as number, name) : name}`)}
            />
          )}
          {showLegend && (
            <Legend
              layout="vertical"
              align="right"
              verticalAlign="middle"
              iconType="circle"
              iconSize={8}
              wrapperStyle={{ paddingRight: '20px' }}
            />
          )}
        </PieChart>
      </ResponsiveContainer>
    </div>
  );
}

// ============================================
// FunnelChart - Embudo de conversión
// ============================================

export interface FunnelStep {
  label: string;
  value: number;
  percentage?: number;
  color?: string;
}

export interface FunnelChartProps {
  steps: FunnelStep[];
  height?: number;
  className?: string;
  showValues?: boolean;
  showPercentages?: boolean;
}

export function FunnelChartComponent({
  steps,
  height = 300,
  className,
  showValues = true,
  showPercentages = true,
}: FunnelChartProps) {
  const maxValue = Math.max(...steps.map(s => s.value));

  return (
    <div className={clsx('w-full', className)} style={{ height }}>
      <div className="flex flex-col items-center gap-gutter-sm p-gutter-md">
        {steps.map((step, index) => {
          const widthPercent = (step.value / maxValue) * 100;
          const percentage = step.percentage ?? (step.value / maxValue) * 100;
          return (
            <div key={step.label} className="w-full flex items-center gap-gutter-sm">
              <div className="w-32 text-right font-label text-label-sm text-on-surface-variant">{step.label}</div>
              <div className="relative flex-1 h-12 max-w-md">
                <div
                  className="absolute inset-0 flex items-center justify-center"
                  style={{
                    clipPath: `polygon(0 0, ${widthPercent}% 0, ${Math.max(0, widthPercent - 2)}% 100%, 0 100%)`,
                    backgroundColor: step.color || CHART_COLORS.primary,
                  }}
                />
                <div className="relative z-10 w-full h-full flex items-center justify-between px-gutter-sm">
                  {showValues && <span className="font-body text-body-sm text-on-surface">{step.value.toLocaleString('es-MX')}</span>}
                  {showPercentages && <span className="font-body text-body-sm text-on-surface-variant">{percentage.toFixed(1)}%</span>}
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

// ============================================
// ComposedChart - Gráficas combinadas (barras + líneas)
// ============================================

export interface ComposedChartSeries {
  name: string;
  data: TimeSeriesPoint[];
  type: 'bar' | 'line';
  color?: string;
  yAxisId?: 'left' | 'right';
}

export interface ComposedChartProps {
  series: ComposedChartSeries[];
  height?: number;
  className?: string;
  showLegend?: boolean;
  showTooltip?: boolean;
  xAxisKey?: string;
  yAxisKey?: string;
}

export function ComposedChartComponent({
  series,
  height = 300,
  className,
  showLegend = true,
  showTooltip = true,
  xAxisKey = 'date',
  yAxisKey = 'value',
}: ComposedChartProps) {
  const allData = useMemo(() => {
    const map = new Map<string, Record<string, unknown>>();
    series.forEach((s) => {
      s.data.forEach((point) => {
        const key = point[xAxisKey as keyof TimeSeriesPoint] as string;
        if (!map.has(key)) {
          map.set(key, { [xAxisKey]: key });
        }
        const existing = map.get(key)!;
        existing[s.name] = point[yAxisKey as keyof TimeSeriesPoint];
      });
    });
    return Array.from(map.values()).sort((a, b) =>
      String(a[xAxisKey]).localeCompare(String(b[xAxisKey]))
    );
  }, [series, xAxisKey, yAxisKey]);

  return (
    <div className={clsx('w-full', className)} style={{ height }}>
      <ResponsiveContainer width="100%" height="100%">
        <ComposedChart data={allData} margin={{ top: 20, right: 30, left: 0, bottom: 0 }}>
          <CartesianGrid vertical={false} horizontal={true} strokeDasharray="4 4" stroke={CHART_COLORS.outlineVariant} />
          <XAxis
            dataKey={xAxisKey}
            tickFormatter={(value) => new Date(value).toLocaleDateString('es-MX', { day: '2-digit', month: '2-digit' })}
            tickLine={false}
            axisLine={axisLineStyle}
            tick={labelStyle}
            interval="preserveStartEnd"
          />
          <YAxis
            yAxisId="left"
            orientation="left"
            tickFormatter={(value) => value >= 1000 ? `${(value / 1000).toFixed(1)}K` : value}
            tickLine={false}
            axisLine={axisLineStyle}
            tick={labelStyle}
          />
          <YAxis
            yAxisId="right"
            orientation="right"
            tickFormatter={(value) => `${value}%`}
            tickLine={false}
            axisLine={axisLineStyle}
            tick={labelStyle}
            hide={!series.some(s => s.yAxisId === 'right')}
          />
          {showTooltip && (
            <Tooltip
              contentStyle={tooltipStyle}
              labelFormatter={labelFormatterDate}
              formatter={tooltipFormatter2((value, name) => `${(value ?? 0).toLocaleString('es-MX')} ${name}`)}
            />
          )}
          {showLegend && (
            <Legend layout="horizontal" align="center" verticalAlign="top" iconType="circle" iconSize={8} wrapperStyle={{ paddingTop: '10px' }} />
          )}
          {series.map((s) => (
            s.type === 'bar' ? (
              <Bar
                key={s.name}
                dataKey={s.name}
                yAxisId={s.yAxisId || 'left'}
                fill={s.color || CHART_COLORS.primary}
                maxBarSize={30}
                radius={[6, 6, 0, 0]}
                isAnimationActive={true}
                animationDuration={800}
              />
            ) : (
              <Line
                key={s.name}
                type="monotone"
                dataKey={s.name}
                yAxisId={s.yAxisId || 'left'}
                stroke={s.color || CHART_COLORS.secondary}
                strokeWidth={2}
                dot={false}
                activeDot={{ r: 6 }}
                isAnimationActive={true}
                animationDuration={800}
              />
            )
          ))}
        </ComposedChart>
      </ResponsiveContainer>
    </div>
  );
}