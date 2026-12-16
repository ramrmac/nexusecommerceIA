// Nexus Affiliate Commerce AI - API Client

import axios from 'axios';
import type { AxiosInstance, AxiosRequestConfig, AxiosError, InternalAxiosRequestConfig } from 'axios';
import type { ApiError, PaginationParams, PaginatedResponse } from '../types';

// Configuración de la API
const API_BASE_URL = import.meta.env.VITE_API_BASE_URL || '/api/v1';
const USE_MOCK_DATA = import.meta.env.VITE_USE_MOCK_DATA !== 'false';
const IS_DEMO_MODE = typeof window !== 'undefined' && localStorage.getItem('nexus_demo_mode') === 'true';

class ApiClient {
  private client: AxiosInstance;
  private mockMode: boolean;
  private demoMode: boolean;

  constructor() {
    this.mockMode = USE_MOCK_DATA;
    this.demoMode = IS_DEMO_MODE;
    this.client = axios.create({
      baseURL: API_BASE_URL,
      timeout: 30000,
      headers: {
        'Content-Type': 'application/json',
      },
    });

    this.setupInterceptors();
  }

  private setupInterceptors(): void {
    // Request interceptor - agregar auth token
    this.client.interceptors.request.use(
      (config: InternalAxiosRequestConfig) => {
        const token = this.getAuthToken();
        if (token && config.headers) {
          config.headers.Authorization = `Bearer ${token}`;
        }
        // Agregar header de demo mode
        if ((this.mockMode || this.demoMode) && config.headers) {
          config.headers['X-Demo-Mode'] = 'true';
        }
        return config;
      },
      (error) => Promise.reject(error)
    );

    // Response interceptor - manejo de errores
    this.client.interceptors.response.use(
      (response) => response,
      (error: AxiosError<ApiError>) => {
        if (error.response?.status === 401) {
          // Token expirado o inválido
          this.clearAuthToken();
          window.location.href = '/login';
        }
        return Promise.reject(this.normalizeError(error));
      }
    );
  }

  private getAuthToken(): string | null {
    // En producción, obtener de secure storage (httpOnly cookie o similar)
    // Por ahora, localStorage para desarrollo
    return localStorage.getItem('nexus_auth_token');
  }

  private clearAuthToken(): void {
    localStorage.removeItem('nexus_auth_token');
    localStorage.removeItem('nexus_user');
  }

  private normalizeError(error: AxiosError<ApiError>): Error & { code?: string; status?: number; details?: Record<string, unknown> } {
    const normalized = new Error(error.response?.data?.message || error.message) as Error & {
      code?: string;
      status?: number;
      details?: Record<string, unknown>;
    };
    normalized.code = error.response?.data?.code || 'UNKNOWN_ERROR';
    normalized.status = error.response?.status;
    normalized.details = error.response?.data?.details;
    return normalized;
  }

  // Métodos HTTP genéricos
  async get<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
    if (this.mockMode) {
      throw new Error('Mock mode enabled - use mockData service instead');
    }
    const response = await this.client.get<T>(url, config);
    return response.data;
  }

  async post<T>(url: string, data?: unknown, config?: AxiosRequestConfig): Promise<T> {
    if (this.mockMode) {
      throw new Error('Mock mode enabled - use mockData service instead');
    }
    if (this.demoMode) {
      throw new Error('Operación no permitida en modo demostración');
    }
    const response = await this.client.post<T>(url, data, config);
    return response.data;
  }

  async put<T>(url: string, data?: unknown, config?: AxiosRequestConfig): Promise<T> {
    if (this.mockMode) {
      throw new Error('Mock mode enabled - use mockData service instead');
    }
    if (this.demoMode) {
      throw new Error('Operación no permitida en modo demostración');
    }
    const response = await this.client.put<T>(url, data, config);
    return response.data;
  }

  async patch<T>(url: string, data?: unknown, config?: AxiosRequestConfig): Promise<T> {
    if (this.mockMode) {
      throw new Error('Mock mode enabled - use mockData service instead');
    }
    if (this.demoMode) {
      throw new Error('Operación no permitida en modo demostración');
    }
    const response = await this.client.patch<T>(url, data, config);
    return response.data;
  }

  async delete<T>(url: string, config?: AxiosRequestConfig): Promise<T> {
    if (this.mockMode) {
      throw new Error('Mock mode enabled - use mockData service instead');
    }
    if (this.demoMode) {
      throw new Error('Operación no permitida en modo demostración');
    }
    const response = await this.client.delete<T>(url, config);
    return response.data;
  }

  // Helper para paginación
  buildPaginationParams(params: PaginationParams): Record<string, string | number> {
    return {
      page: params.page,
      page_size: params.pageSize,
      ...(params.sortBy && { sort_by: params.sortBy }),
      ...(params.sortOrder && { sort_order: params.sortOrder }),
    };
  }

  // Verificar si está en modo mock
  isMockMode(): boolean {
    return this.mockMode;
  }

  // Verificar si está en modo demo
  isDemoMode(): boolean {
    return this.demoMode;
  }

  // Cambiar modo (útil para testing)
  setMockMode(enabled: boolean): void {
    this.mockMode = enabled;
  }
}

// Instancia singleton
export const apiClient = new ApiClient();

// Helpers para endpoints comunes
export const api = {
  // Dashboard
  dashboard: {
    getSummary: (range: string) => apiClient.get<import('../types').DashboardSummary>(`/dashboard/summary?range=${range}`),
  },

  // Market Intelligence
  market: {
    getNiches: (params?: PaginationParams & { category?: string; competition?: string }) =>
      apiClient.get<PaginatedResponse<import('../types').NicheOpportunity>>('/market/niches', { params }),
    analyzeNiche: (nicheId: string) => apiClient.post<import('../types').MarketAnalysis>(`/market/analyze`, { nicheId }),
  },

  // Products
  products: {
    getAll: (params?: PaginationParams & { category?: string; network?: string; minCommission?: number; maxPrice?: number }) =>
      apiClient.get<PaginatedResponse<import('../types').AffiliateProduct>>('/products', { params }),
    getById: (id: string) => apiClient.get<import('../types').AffiliateProduct>(`/products/${id}`),
    getNetworks: () => apiClient.get<import('../types').AffiliateNetwork[]>('/products/networks'),
  },

  // Pipeline
  pipeline: {
    getLeads: (params?: PaginationParams & { stage?: string; assignedTo?: string }) =>
      apiClient.get<PaginatedResponse<import('../types').PipelineLead>>('/pipeline/leads', { params }),
    updateLeadStage: (id: string, stage: import('../types').PipelineStage) =>
      apiClient.patch<import('../types').PipelineLead>(`/pipeline/leads/${id}/stage`, { stage }),
    getLead: (id: string) => apiClient.get<import('../types').PipelineLead>(`/pipeline/leads/${id}`),
  },

  // Agents
  agents: {
    getAll: () => apiClient.get<import('../types').Agent[]>('/agents'),
    getById: (id: string) => apiClient.get<import('../types').Agent>(`/agents/${id}`),
    toggle: (id: string, enabled: boolean) => apiClient.post<import('../types').Agent>(`/agents/${id}/toggle`, { enabled }),
    getCollaborationGraph: () => apiClient.get<import('../types').AgentCollaborationEdge[]>('/agents/collaboration'),
  },

  // Workflows
  workflows: {
    getAll: (params?: PaginationParams) => apiClient.get<PaginatedResponse<import('../types').Workflow>>('/workflows', { params }),
    getById: (id: string) => apiClient.get<import('../types').Workflow>(`/workflows/${id}`),
    create: (data: Partial<import('../types').Workflow>) => apiClient.post<import('../types').Workflow>('/workflows', data),
    update: (id: string, data: Partial<import('../types').Workflow>) => apiClient.put<import('../types').Workflow>(`/workflows/${id}`, data),
    delete: (id: string) => apiClient.delete<void>(`/workflows/${id}`),
    execute: (id: string, inputData: Record<string, unknown>) => apiClient.post<import('../types').WorkflowExecution>(`/workflows/${id}/execute`, inputData),
    getExecution: (id: string) => apiClient.get<import('../types').WorkflowExecution>(`/workflows/executions/${id}`),
  },

  // Conversations
  conversations: {
    getAll: (params?: PaginationParams & { channel?: string; status?: string; assignedTo?: string }) =>
      apiClient.get<PaginatedResponse<import('../types').Conversation>>('/conversations', { params }),
    getById: (id: string) => apiClient.get<import('../types').Conversation>(`/conversations/${id}`),
    sendMessage: (id: string, content: string, type?: string) =>
      apiClient.post<import('../types').Message>(`/conversations/${id}/messages`, { content, type }),
    transfer: (id: string, userId: string) => apiClient.post<void>(`/conversations/${id}/transfer`, { userId }),
    getContacts: (params?: PaginationParams) => apiClient.get<PaginatedResponse<import('../types').Contact>>('/contacts', { params }),
    getChatbots: () => apiClient.get<import('../types').Chatbot[]>('/chatbots'),
  },

  // Payments
  payments: {
    createCobro: (data: {
      amount: number;
      currency?: string;
      payment_method?: string;
      customer_email?: string;
      customer_phone?: string;
      customer_name?: string;
      expires_in_minutes?: number;
      idempotency_key?: string;
    }) =>
      apiClient.post<import('../types').CobroResponse>(
        '/payments/cobros',
        data,
      ),
    getCobro: (reference: string) =>
      apiClient.get<import('../types').CobroResponse>(`/payments/cobros/${reference}`),
    getTransactions: (params?: PaginationParams & { provider?: string; status?: string; origin?: string }) =>
      apiClient.get<import('../types').CobroListResponse>('/payments/transactions', { params }),
    getWebhooks: (params?: PaginationParams) => apiClient.get<import('../types').WebhookEvent[]>('/payments/webhooks', { params }),
    getReconciliations: (params?: PaginationParams) => apiClient.get<import('../types').ReconciliationRecord[]>('/payments/reconciliations', { params }),
  },

  // Analytics
  analytics: {
    getOverview: (filters: import('../types').AnalyticsFilters) =>
      apiClient.post<import('../types').AnalyticsOverview>('/analytics/overview', filters),
    getConversionFunnel: (filters: import('../types').AnalyticsFilters) =>
      apiClient.post<import('../types').ConversionFunnel>('/analytics/funnel', filters),
    getPerformanceBreakdown: (dimension: string, filters: import('../types').AnalyticsFilters) =>
      apiClient.post<import('../types').PerformanceBreakdown>('/analytics/breakdown', { dimension, ...filters }),
    exportReport: (filters: import('../types').AnalyticsFilters, format: 'csv' | 'pdf' | 'xlsx') =>
      apiClient.post<Blob>('/analytics/export', { ...filters, format }, { responseType: 'blob' }),
  },

  // Admin
  admin: {
    getIntegrations: () => apiClient.get<import('../types').Integration[]>('/admin/integrations'),
    testIntegration: (id: string) => apiClient.post<void>(`/admin/integrations/${id}/test`, {}),
    getUsers: (params?: PaginationParams) => apiClient.get<PaginatedResponse<import('../types').User>>('/admin/users', { params }),
    getAuditLogs: (params?: PaginationParams & { userId?: string; resource?: string; severity?: string }) =>
      apiClient.get<PaginatedResponse<import('../types').AuditLogEntry>>('/admin/audit', { params }),
  },
};

export default apiClient;