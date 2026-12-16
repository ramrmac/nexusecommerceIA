// Nexus Affiliate Commerce AI - Custom Hooks

import { useState, useEffect, useCallback, useMemo } from 'react';

// ============================================
// useSidebar - Manejo del sidebar responsive
// ============================================

export function useSidebar() {
  const [isOpen, setIsOpen] = useState(false);
  const [isMobile, setIsMobile] = useState(false);

  useEffect(() => {
    const checkMobile = () => {
      const mobile = window.innerWidth < 1024;
      setIsMobile(mobile);
      if (!mobile) setIsOpen(false);
    };

    checkMobile();
    window.addEventListener('resize', checkMobile);
    return () => window.removeEventListener('resize', checkMobile);
  }, []);

  const toggle = useCallback(() => setIsOpen(prev => !prev), []);
  const open = useCallback(() => setIsOpen(true), []);
  const close = useCallback(() => setIsOpen(false), []);

  return { isOpen, isMobile, toggle, open, close };
}

// ============================================
// useDebounce - Debounce para búsquedas
// ============================================

export function useDebounce<T>(value: T, delay: number): T {
  const [debouncedValue, setDebouncedValue] = useState(value);

  useEffect(() => {
    const timer = setTimeout(() => setDebouncedValue(value), delay);
    return () => clearTimeout(timer);
  }, [value, delay]);

  return debouncedValue;
}

// ============================================
// useLocalStorage - Persistencia en localStorage
// ============================================

export function useLocalStorage<T>(key: string, initialValue: T) {
  const [storedValue, setStoredValue] = useState<T>(() => {
    try {
      const item = window.localStorage.getItem(key);
      return item ? JSON.parse(item) : initialValue;
    } catch {
      return initialValue;
    }
  });

  const setValue = (value: T | ((val: T) => T)) => {
    try {
      const valueToStore = value instanceof Function ? value(storedValue) : value;
      setStoredValue(valueToStore);
      window.localStorage.setItem(key, JSON.stringify(valueToStore));
    } catch (error) {
      console.error(`Error saving to localStorage key "${key}":`, error);
    }
  };

  return [storedValue, setValue] as const;
}

// ============================================
// useConfirmAction - Modal de confirmación para acciones críticas
// ============================================

export interface ConfirmActionOptions {
  title: string;
  message: string;
  confirmLabel?: string;
  cancelLabel?: string;
  variant?: 'destructive' | 'primary' | 'warning';
  onConfirm: () => void | Promise<void>;
  onCancel?: () => void;
}

export function useConfirmAction() {
  const [isOpen, setIsOpen] = useState(false);
  const [options, setOptions] = useState<ConfirmActionOptions | null>(null);

  const confirm = useCallback((newOptions: ConfirmActionOptions) => {
    setOptions(newOptions);
    setIsOpen(true);
  }, []);

  const handleConfirm = useCallback(async () => {
    if (options?.onConfirm) {
      await options.onConfirm();
    }
    setIsOpen(false);
    setOptions(null);
  }, [options]);

  const handleCancel = useCallback(() => {
    if (options?.onCancel) {
      options.onCancel();
    }
    setIsOpen(false);
    setOptions(null);
  }, [options]);

  return {
    isOpen,
    options,
    confirm,
    handleConfirm,
    handleCancel,
  };
}

// ============================================
// useAsync - Manejo de estados async (loading, error, data)
// ============================================

export interface AsyncState<T> {
  data: T | null;
  loading: boolean;
  error: Error | null;
}

export function useAsync<T, Args extends unknown[]>(
  asyncFn: (...args: Args) => Promise<T>,
  immediate = false
) {
  const [state, setState] = useState<AsyncState<T>>({
    data: null,
    loading: immediate,
    error: null,
  });

  const execute = useCallback(
    async (...args: Args) => {
      setState(prev => ({ ...prev, loading: true, error: null }));
      try {
        const data = await asyncFn(...args);
        setState({ data, loading: false, error: null });
        return data;
      } catch (error) {
        const err = error instanceof Error ? error : new Error(String(error));
        setState({ data: null, loading: false, error: err });
        throw err;
      }
    },
    [asyncFn]
  );

  useEffect(() => {
    if (immediate) {
      // Ejecución inmediata sin argumentos: Args se resuelve en el sitio de llamada.
      void execute(...([] as unknown as Args));
    }
  }, [execute, immediate]);

  return { ...state, execute, setData: (data: T) => setState(prev => ({ ...prev, data })) };
}

// ============================================
// usePagination - Paginación para tablas
// ============================================

export interface PaginationState {
  page: number;
  pageSize: number;
  total: number;
}

export function usePagination(initialPageSize = 20) {
  const [pagination, setPagination] = useState<PaginationState>({
    page: 1,
    pageSize: initialPageSize,
    total: 0,
  });

  const setPage = useCallback((page: number) => {
    setPagination(prev => ({ ...prev, page }));
  }, []);

  const setPageSize = useCallback((pageSize: number) => {
    setPagination(prev => ({ ...prev, pageSize, page: 1 }));
  }, []);

  const setTotal = useCallback((total: number) => {
    setPagination(prev => ({ ...prev, total }));
  }, []);

  const totalPages = Math.ceil(pagination.total / pagination.pageSize);

  return {
    ...pagination,
    totalPages,
    setPage,
    setPageSize,
    setTotal,
    hasNext: pagination.page < totalPages,
    hasPrev: pagination.page > 1,
  };
}

// ============================================
// useTableSort - Ordenamiento para tablas
// ============================================

export interface SortState {
  sortBy: string | null;
  sortOrder: 'asc' | 'desc';
}

export function useTableSort<T>(data: T[], initialSort?: SortState) {
  const [sortState, setSortState] = useState<SortState>(initialSort || { sortBy: null, sortOrder: 'asc' });

  const sortedData = useMemo(() => {
    if (!sortState.sortBy) return data;

    return [...data].sort((a, b) => {
      const aVal = (a as Record<string, unknown>)[sortState.sortBy!];
      const bVal = (b as Record<string, unknown>)[sortState.sortBy!];

      if (aVal == null && bVal == null) return 0;
      if (aVal == null) return 1;
      if (bVal == null) return -1;

      const comparison = aVal < bVal ? -1 : aVal > bVal ? 1 : 0;
      return sortState.sortOrder === 'asc' ? comparison : -comparison;
    });
  }, [data, sortState]);

  const handleSort = useCallback((key: string) => {
    setSortState(prev => ({
      sortBy: key,
      sortOrder: prev.sortBy === key && prev.sortOrder === 'asc' ? 'desc' : 'asc',
    }));
  }, []);

  const getSortIndicator = useCallback((key: string) => {
    if (sortState.sortBy !== key) return null;
    return sortState.sortOrder === 'asc' ? '↑' : '↓';
  }, [sortState]);

  return { sortedData, sortState, handleSort, getSortIndicator };
}

// ============================================
// useMediaQuery - Media queries reactivas
// ============================================

export function useMediaQuery(query: string): boolean {
  const [matches, setMatches] = useState(false);

  useEffect(() => {
    const media = window.matchMedia(query);
    if (media.matches !== matches) {
      setMatches(media.matches);
    }
    const listener = () => setMatches(media.matches);
    media.addEventListener('change', listener);
    return () => media.removeEventListener('change', listener);
  }, [matches, query]);

  return matches;
}

// ============================================
// useClickOutside - Detectar clicks fuera de un elemento
// ============================================

export function useClickOutside(
  ref: React.RefObject<HTMLElement>,
  handler: (event: MouseEvent | TouchEvent) => void
) {
  useEffect(() => {
    const listener = (event: MouseEvent | TouchEvent) => {
      if (!ref.current || ref.current.contains(event.target as Node)) {
        return;
      }
      handler(event);
    };

    document.addEventListener('mousedown', listener);
    document.addEventListener('touchstart', listener);

    return () => {
      document.removeEventListener('mousedown', listener);
      document.removeEventListener('touchstart', listener);
    };
  }, [ref, handler]);
}

// ============================================
// useKeyboardShortcut - Atajos de teclado
// ============================================

export function useKeyboardShortcut(
  key: string,
  callback: () => void,
  options: { ctrl?: boolean; meta?: boolean; shift?: boolean; alt?: boolean } = {}
) {
  useEffect(() => {
    const handler = (event: KeyboardEvent) => {
      if (
        event.key.toLowerCase() === key.toLowerCase() &&
        event.ctrlKey === (options.ctrl ?? false) &&
        event.metaKey === (options.meta ?? false) &&
        event.shiftKey === (options.shift ?? false) &&
        event.altKey === (options.alt ?? false)
      ) {
        event.preventDefault();
        callback();
      }
    };

    window.addEventListener('keydown', handler);
    return () => window.removeEventListener('keydown', handler);
  }, [key, callback, options.ctrl, options.meta, options.shift, options.alt]);
}