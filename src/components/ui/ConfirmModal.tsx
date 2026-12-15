// Nexus Affiliate Commerce AI - Confirm Modal Component

import React, { useEffect, useRef, Fragment } from 'react';
import { createPortal } from 'react-dom';
import { clsx } from 'clsx';
import { Button } from './Button';

export interface ConfirmModalProps {
  isOpen: boolean;
  onClose: () => void;
  onConfirm: () => void | Promise<void>;
  title: string;
  message: string;
  confirmLabel?: string;
  cancelLabel?: string;
  variant?: 'destructive' | 'primary' | 'warning';
  loading?: boolean;
  children?: React.ReactNode; // Para contenido adicional (formularios, etc.)
  size?: 'sm' | 'md' | 'lg';
}

const variantStyles = {
  destructive: {
    confirm: 'btn-destructive',
    icon: 'error_outline',
    iconColor: 'text-error',
  },
  primary: {
    confirm: 'btn-primary',
    icon: 'warning_amber',
    iconColor: 'text-warning',
  },
  warning: {
    confirm: 'btn-primary',
    icon: 'warning_amber',
    iconColor: 'text-warning',
  },
};

const sizeStyles = {
  sm: 'max-w-md',
  md: 'max-w-lg',
  lg: 'max-w-xl',
};

export function ConfirmModal({
  isOpen,
  onClose,
  onConfirm,
  title,
  message,
  confirmLabel = 'Confirmar',
  cancelLabel = 'Cancelar',
  variant = 'destructive',
  loading = false,
  children,
  size = 'md',
}: ConfirmModalProps) {
  const modalRef = useRef<HTMLDivElement>(null);
  const previousActiveElement = useRef<HTMLElement | null>(null);
  const styles = variantStyles[variant];

  // Focus trap
  useEffect(() => {
    if (isOpen) {
      previousActiveElement.current = document.activeElement as HTMLElement;
      document.body.style.overflow = 'hidden';
      // Focus first focusable element
      setTimeout(() => {
        const focusable = modalRef.current?.querySelector<HTMLElement>(
          'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
        );
        focusable?.focus();
      }, 0);
    } else {
      document.body.style.overflow = '';
      previousActiveElement.current?.focus();
    }

    return () => {
      document.body.style.overflow = '';
    };
  }, [isOpen]);

  // Handle Escape key
  useEffect(() => {
    const handleKeyDown = (event: KeyboardEvent) => {
      if (!isOpen) return;
      if (event.key === 'Escape') {
        event.preventDefault();
        onClose();
      }
      if (event.key === 'Tab') {
        trapFocus(event);
      }
    };

    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [isOpen, onClose]);

  const trapFocus = (event: KeyboardEvent) => {
    const focusableElements = modalRef.current?.querySelectorAll<HTMLElement>(
      'button, [href], input, select, textarea, [tabindex]:not([tabindex="-1"])'
    );

    if (!focusableElements || focusableElements.length === 0) return;

    const firstElement = focusableElements[0];
    const lastElement = focusableElements[focusableElements.length - 1];

    if (event.shiftKey && document.activeElement === firstElement) {
      event.preventDefault();
      lastElement.focus();
    } else if (!event.shiftKey && document.activeElement === lastElement) {
      event.preventDefault();
      firstElement.focus();
    }
  };

  if (!isOpen) return null;

  const modalContent = (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-gutter-md animate-fade-in"
      role="dialog"
      aria-modal="true"
      aria-labelledby="confirm-modal-title"
      aria-describedby="confirm-modal-message"
    >
      {/* Backdrop */}
      <div
        className="absolute inset-0 bg-surface-dim/80 backdrop-blur-sm animate-fade-in"
        onClick={onClose}
        aria-hidden="true"
      />

      {/* Modal */}
      <div
        ref={modalRef}
        className={clsx(
          'surface-elevated-2 rounded-lg shadow-elevation-3 w-full animate-slide-in-right',
          sizeStyles[size]
        )}
      >
        <div className="p-gutter-lg">
          {/* Header */}
          <div className="flex items-start gap-gutter-md mb-gutter-md">
            <div className={clsx('flex-shrink-0 w-10 h-10 rounded-full flex items-center justify-center', styles.iconColor)}>
              <span className="material-symbols-outlined text-xl" aria-hidden="true">{styles.icon}</span>
            </div>
            <div className="flex-1">
              <h2 id="confirm-modal-title" className="font-headline text-headline-lg text-on-surface">
                {title}
              </h2>
            </div>
            <button
              type="button"
              onClick={onClose}
              className="btn-icon surface-elevated hover:surface-elevated-2 text-on-surface-variant hover:text-on-surface"
              aria-label="Cerrar"
            >
              <span className="material-symbols-outlined">close</span>
            </button>
          </div>

          {/* Message */}
          <p id="confirm-modal-message" className="font-body text-body-md text-on-surface-variant mb-gutter-lg text-pretty">
            {message}
          </p>

          {/* Additional content */}
          {children && (
            <div className="mb-gutter-lg p-gutter-md bg-surface-container-low rounded-md border border-outline-variant">
              {children}
            </div>
          )}

          {/* Actions */}
          <div className="flex items-center justify-end gap-gutter-sm">
            <Button
              variant="secondary"
              onClick={onClose}
              disabled={loading}
            >
              {cancelLabel}
            </Button>
            <Button
              variant={styles.confirm as 'primary' | 'secondary' | 'destructive'}
              onClick={onConfirm}
              disabled={loading}
              isLoading={loading}
            >
              {confirmLabel}
            </Button>
          </div>
        </div>
      </div>
    </div>
  );

  // Portal to body
  return createPortal(modalContent, document.body);
}