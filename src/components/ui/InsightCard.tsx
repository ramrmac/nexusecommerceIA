// Nexus Affiliate Commerce AI - Insight Card Component


import { clsx } from 'clsx';
import { Button } from './Button';
import { Icon } from './Icon';
import type { InsightCard as InsightCardType } from '../../types';

export interface InsightCardProps {
  insight: InsightCardType;
  onActionClick?: () => void;
  className?: string;
}

const categoryStyles = {
  opportunity: {
    border: 'border-primary',
    badge: 'badge-primary',
    icon: 'insights',
    iconColor: 'text-primary',
  },
  warning: {
    border: 'border-warning',
    badge: 'badge-warning',
    icon: 'warning_amber',
    iconColor: 'text-warning',
  },
  info: {
    border: 'border-secondary',
    badge: 'badge-status',
    icon: 'info_outline',
    iconColor: 'text-secondary',
  },
  critical: {
    border: 'border-error',
    badge: 'badge-error',
    icon: 'error_outline',
    iconColor: 'text-error',
  },
};

const priorityStyles = {
  high: 'ring-2 ring-error/30',
  medium: 'ring-1 ring-warning/30',
  low: '',
};

export function InsightCard({ insight, onActionClick, className }: InsightCardProps) {
  const { category, agent, title, description, actionLabel, actionRoute, priority, isDemo } = insight;
  const styles = categoryStyles[category];
  const priorityStyle = priorityStyles[priority];

  return (
    <article
      className={clsx(
        'card-action',
        'border-l-4',
        styles.border,
        priorityStyle,
        className
      )}
    >
      <div className="flex items-start gap-gutter-md">
        <div className={clsx('flex-shrink-0 w-10 h-10 rounded-md flex items-center justify-center', styles.iconColor)}>
          <Icon name={styles.icon} className="text-xl" aria-hidden="true" size={20} />
        </div>

        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-gutter-xs mb-gutter-xs">
            <span className={clsx('badge-base font-label text-label-sm', styles.badge)}>
              {category === 'opportunity' && 'Oportunidad'}
              {category === 'warning' && 'Advertencia'}
              {category === 'info' && 'Información'}
              {category === 'critical' && 'Crítico'}
            </span>
            <span className="font-mono text-mono-sm text-on-surface-variant">{agent}</span>
            {isDemo && (
              <span className="badge-warning ml-auto">Demo</span>
            )}
          </div>

          <h4 className="font-headline text-headline-md text-on-surface text-balance mb-gutter-xs">
            {title}
          </h4>

          <p className="font-body text-body-md text-on-surface-variant text-pretty mb-gutter-md">
            {description}
          </p>

          <div className="flex items-center gap-gutter-sm">
            {actionLabel && (
              <Button
                variant="primary"
                size="sm"
                leftIcon={
                  <Icon
                    name={
                      actionRoute?.includes('market')
                        ? 'insights'
                        : actionRoute?.includes('product')
                          ? 'shopping_cart'
                          : actionRoute?.includes('campaign')
                            ? 'analytics'
                            : actionRoute?.includes('conversation')
                              ? 'chat'
                              : actionRoute?.includes('payment')
                                ? 'account_balance'
                                : 'arrow_forward'
                    }
                    className="text-sm"
                    size={16}
                  />
                }
                onClick={onActionClick}
              >
                {actionLabel}
              </Button>
            )}

            {priority === 'high' && (
              <span className="badge-error ml-auto">Prioridad alta</span>
            )}
            {priority === 'medium' && (
              <span className="badge-warning ml-auto">Prioridad media</span>
            )}
            {priority === 'low' && (
              <span className="badge-status ml-auto">Prioridad baja</span>
            )}
          </div>
        </div>
      </div>
    </article>
  );
}