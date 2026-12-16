// Nexus Affiliate Commerce AI - Type Definitions

// ============================================
// Base Types
// ============================================

export type UUID = string & { readonly __brand: unique symbol };
export type ISODateString = string; // Branded type temporarily disabled for mock data compatibility
export type CurrencyCode = 'MXN' | 'USD' | 'EUR';
export type MoneyAmount = number & { readonly __brand: unique symbol };

export interface Money {
  amount: number;
  currency: CurrencyCode;
}

export interface PaginationParams {
  page: number;
  pageSize: number;
  sortBy?: string;
  sortOrder?: 'asc' | 'desc';
}

export interface PaginatedResponse<T> {
  data: T[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}

export interface ApiError {
  code: string;
  message: string;
  details?: Record<string, unknown>;
}

// ============================================
// Dashboard Types
// ============================================

export type DateRangePreset = '7d' | '30d' | '90d' | 'this_quarter' | 'custom';

export interface DateRange {
  preset: DateRangePreset;
  startDate?: ISODateString;
  endDate?: ISODateString;
}

export interface KpiMetric {
  id: string;
  label: string;
  value: number | string;
  formattedValue: string;
  unit?: string;
  changePercent?: number;
  changeLabel?: string;
  trend?: 'up' | 'down' | 'neutral';
  icon?: string;
  source: 'confirmed' | 'reported' | 'estimated' | 'demo';
  isDemo: boolean;
}

export interface InsightCard {
  id: string;
  category: 'opportunity' | 'warning' | 'info' | 'critical';
  agent: string;
  title: string;
  description: string;
  actionLabel: string;
  actionRoute: string;
  actionParams?: Record<string, string>;
  priority: 'high' | 'medium' | 'low';
  isDemo: boolean;
}

export interface CampaignPerformanceRow {
  id: string;
  name: string;
  channel: string;
  spend: Money;
  revenue: Money;
  roas: number;
  conversions: number;
  ctr: number;
  cpc: Money;
  status: 'active' | 'paused' | 'completed' | 'draft';
  isDemo: boolean;
}

export interface AffiliateProductRow {
  id: string;
  name: string;
  network: string;
  category: string;
  price: Money;
  commissionRate: number;
  commissionAmount: Money;
  clicks: number;
  conversions: number;
  epc: Money;
  trend: 'up' | 'down' | 'stable';
  lastUpdated: ISODateString;
  source: 'demo' | 'api';
  isDemo: boolean;
}

export interface AutomationStatus {
  id: string;
  name: string;
  type: 'agent' | 'workflow' | 'scheduled_task';
  status: 'active' | 'idle' | 'paused' | 'error';
  lastRun: ISODateString;
  nextRun?: ISODateString;
  successRate: number;
  isDemo: boolean;
}

export interface RecentActivityItem {
  id: string;
  type: 'sale' | 'lead' | 'conversation' | 'payment' | 'insight' | 'system';
  title: string;
  description: string;
  timestamp: ISODateString;
  metadata?: Record<string, unknown>;
  isDemo: boolean;
}

export interface IntegrationHealth {
  id: string;
  name: string;
  type: 'payment' | 'affiliate_network' | 'whatsapp' | 'analytics' | 'ai' | 'crm';
  status: 'connected' | 'degraded' | 'disconnected' | 'sandbox' | 'demo';
  lastSync: ISODateString;
  details?: string;
  isDemo: boolean;
}

export interface DashboardSummary {
  kpis: KpiMetric[];
  insights: InsightCard[];
  campaigns: CampaignPerformanceRow[];
  affiliateProducts: AffiliateProductRow[];
  automations: AutomationStatus[];
  recentActivity: RecentActivityItem[];
  integrations: IntegrationHealth[];
  dateRange: DateRange;
  isDemo: boolean;
}

// ============================================
// Market Intelligence Types
// ============================================

export interface NicheOpportunity {
  id: string;
  name: string;
  category: string;
  estimatedDemand: number;
  competitionLevel: 'low' | 'medium' | 'high';
  commercialPotential: 'high' | 'medium' | 'low';
  trend: 'rising' | 'stable' | 'declining';
  researchStatus: 'not_started' | 'in_progress' | 'completed' | 'archived';
  keywords: string[];
  seasonality: number; // 0-100
  entryRecommendation: 'recommended' | 'caution' | 'not_recommended';
  lastAnalyzed: ISODateString;
  isDemo: boolean;
}

export interface MarketAnalysis {
  nicheId: string;
  nicheName: string;
  keywords: MarketKeyword[];
  seasonalityChart: SeasonalityPoint[];
  competitorAnalysis: CompetitorInsight[];
  entryBarriers: string[];
  recommendations: string[];
  generatedBy: string; // Agent name
  generatedAt: ISODateString;
  isDemo: boolean;
}

export interface MarketKeyword {
  keyword: string;
  searchVolume: number;
  difficulty: number;
  cpc: Money;
  intent: 'informational' | 'commercial' | 'transactional' | 'navigational';
}

export interface SeasonalityPoint {
  month: string;
  index: number; // 0-100
}

export interface CompetitorInsight {
  name: string;
  domain: string;
  estimatedTraffic: number;
  topKeywords: string[];
  affiliateNetworks: string[];
  strengthScore: number; // 0-100
}

// ============================================
// Product Types
// ============================================

export interface AffiliateProduct {
  id: string;
  name: string;
  description: string;
  shortDescription: string;
  images: string[];
  price: Money;
  originalPrice?: Money;
  commissionRate: number; // percentage
  commissionAmount: Money;
  network: AffiliateNetwork;
  category: string;
  subcategory?: string;
  tags: string[];
  targetAudience: string;
  niche: string;
  competitors: string[];
  advantages: string[];
  disadvantages: string[];
  promotionalRestrictions: string[];
  aiRecommendations: string[];
  affiliateLink: string;
  trackingParameters: Record<string, string>;
  trend: 'rising' | 'stable' | 'declining';
  opportunityScore: number; // 0-100
  epc: Money; // Earnings per click
  conversionRate: number;
  gravity?: number; // For ClickBank-style networks
  lastUpdated: ISODateString;
  source: 'demo' | 'api' | 'manual';
  isDemo: boolean;
}

export interface AffiliateNetwork {
  id: string;
  name: string;
  logo: string;
  website: string;
  commissionType: 'cpa' | 'cps' | 'cpl' | 'hybrid';
  paymentThreshold: Money;
  paymentFrequency: 'weekly' | 'biweekly' | 'monthly' | 'net30' | 'net60';
  trackingCookieDays: number;
  supportedCountries: string[];
  apiStatus: 'connected' | 'disconnected' | 'sandbox' | 'demo';
  isDemo: boolean;
}

export interface ProductComparison {
  productIds: string[];
  metrics: ComparisonMetric[];
}

export interface ComparisonMetric {
  key: keyof AffiliateProduct | string;
  label: string;
  format?: 'currency' | 'percentage' | 'number' | 'text';
}

// ============================================
// Sales Pipeline Types
// ============================================

export type PipelineStage =
  | 'new_leads'
  | 'contacted'
  | 'interested'
  | 'in_purchase_process'
  | 'converted'
  | 'lost';

export const PIPELINE_STAGES: { id: PipelineStage; label: string; order: number }[] = [
  { id: 'new_leads', label: 'Nuevos prospectos', order: 1 },
  { id: 'contacted', label: 'Contactados', order: 2 },
  { id: 'interested', label: 'Interesados', order: 3 },
  { id: 'in_purchase_process', label: 'En proceso de compra', order: 4 },
  { id: 'converted', label: 'Convertidos', order: 5 },
  { id: 'lost', label: 'Perdidos', order: 6 },
];

export interface PipelineLead {
  id: string;
  name: string;
  email?: string;
  phone?: string;
  channel: 'whatsapp' | 'web_chat' | 'landing_page' | 'email' | 'phone' | 'referral' | 'organic';
  productInterest: string; // Product ID
  productName: string;
  stage: PipelineStage;
  assignedTo: string; // User ID
  assignedToName: string;
  lastInteraction: ISODateString;
  nextAction?: string;
  nextActionDate?: ISODateString;
  value: Money;
  probability: number; // 0-100
  tags: string[];
  notes: LeadNote[];
  interactions: LeadInteraction[];
  consentStatus: 'opted_in' | 'opted_out' | 'pending' | 'unknown';
  whatsappWindowExpiry?: ISODateString;
  createdAt: ISODateString;
  updatedAt: ISODateString;
  isDemo: boolean;
}

export interface LeadNote {
  id: string;
  content: string;
  author: string;
  authorName: string;
  createdAt: ISODateString;
}

export interface LeadInteraction {
  id: string;
  type: 'message_sent' | 'message_received' | 'call' | 'email' | 'meeting' | 'note' | 'stage_change' | 'task_completed';
  channel?: 'whatsapp' | 'web_chat' | 'email' | 'phone' | 'in_person';
  content: string;
  direction?: 'inbound' | 'outbound';
  author: string;
  authorName: string;
  timestamp: ISODateString;
  metadata?: Record<string, unknown>;
}

export interface PipelineViewMode {
  mode: 'kanban' | 'table';
}

// ============================================
// AI Agents Types
// ============================================

export type AgentId =
  | 'market_agent'
  | 'affiliate_agent'
  | 'sales_agent'
  | 'chat_agent'
  | 'payment_agent'
  | 'analytics_agent'
  | 'orchestrator';

export const AGENT_DEFINITIONS: Record<AgentId, AgentDefinition> = {
  market_agent: {
    id: 'market_agent',
    name: 'Market Agent',
    description: 'Investigación de mercados, análisis de nichos, detección de tendencias y oportunidades comerciales.',
    icon: 'insights',
    color: 'primary',
  },
  affiliate_agent: {
    id: 'affiliate_agent',
    name: 'Affiliate Agent',
    description: 'Descubrimiento y evaluación de productos con programas de afiliados, análisis de redes y comisiones.',
    icon: 'shopping_cart',
    color: 'secondary',
  },
  sales_agent: {
    id: 'sales_agent',
    name: 'Sales Agent',
    description: 'Gestión de pipeline, calificación de prospectos, seguimiento de oportunidades y cierre de ventas.',
    icon: 'trending_up',
    color: 'success',
  },
  chat_agent: {
    id: 'chat_agent',
    name: 'Chat Agent',
    description: 'Automatización de conversaciones por WhatsApp y chat web, respuestas sugeridas y transferencia a humanos.',
    icon: 'chat',
    color: 'warning',
  },
  payment_agent: {
    id: 'payment_agent',
    name: 'Payment Agent',
    description: 'Supervisión de operaciones Pey/CoDi, conciliación, detección de fallos y reintentos inteligentes.',
    icon: 'account_balance',
    color: 'error',
  },
  analytics_agent: {
    id: 'analytics_agent',
    name: 'Analytics Agent',
    description: 'Análisis de conversiones, atribución, rendimiento por canal/producto/nicho y generación de informes.',
    icon: 'analytics',
    color: 'primary',
  },
  orchestrator: {
    id: 'orchestrator',
    name: 'Orchestrator',
    description: 'Coordinación centralizada de agentes, enrutamiento de tareas, resolución de conflictos y optimización global.',
    icon: 'auto_awesome',
    color: 'secondary',
  },
};

export interface AgentDefinition {
  id: AgentId;
  name: string;
  description: string;
  icon: string;
  color: 'primary' | 'secondary' | 'success' | 'warning' | 'error';
}

export type AgentStatus = 'active' | 'idle' | 'paused' | 'error';

export interface Agent {
  id: AgentId;
  name: string;
  description: string;
  icon: string;
  color: string;
  status: AgentStatus;
  tasksAssigned: number;
  tasksCompleted: number;
  lastExecution: ISODateString;
  nextScheduledExecution?: ISODateString;
  successRate: number;
  averageExecutionTimeMs: number;
  configuration: AgentConfiguration;
  permissions: AgentPermission[];
  recentResults: AgentExecutionResult[];
  isDemo: boolean;
}

export interface AgentConfiguration {
  enabled: boolean;
  schedule?: string; // Cron expression
  triggers: AgentTrigger[];
  parameters: Record<string, unknown>;
  resourceLimits: {
    maxConcurrentExecutions: number;
    maxExecutionTimeMs: number;
    maxRetries: number;
  };
  notificationSettings: {
    onSuccess: boolean;
    onError: boolean;
    onWarning: boolean;
  };
}

export interface AgentTrigger {
  type: 'schedule' | 'webhook' | 'event' | 'manual';
  config: Record<string, unknown>;
}

export interface AgentPermission {
  resource: string;
  actions: string[];
  scope: 'own' | 'team' | 'global';
}

export interface AgentExecutionResult {
  id: string;
  startedAt: ISODateString;
  completedAt?: ISODateString;
  status: 'success' | 'partial' | 'failed' | 'running';
  output?: Record<string, unknown>;
  error?: string;
  durationMs?: number;
  triggeredBy: 'schedule' | 'webhook' | 'event' | 'manual' | 'orchestrator';
}

export interface AgentCollaborationEdge {
  from: AgentId;
  to: AgentId;
  type: 'data' | 'command' | 'notification' | 'query';
  label: string;
  frequency: 'real_time' | 'periodic' | 'on_demand';
}

// ============================================
// Workflow Types
// ============================================

export type WorkflowNodeType = 'trigger' | 'condition' | 'ai_action' | 'system_action' | 'delay' | 'webhook';

export interface WorkflowNode {
  id: string;
  type: WorkflowNodeType;
  name: string;
  description: string;
  position: { x: number; y: number };
  config: WorkflowNodeConfig;
  status: 'idle' | 'running' | 'completed' | 'failed' | 'waiting';
  lastExecution?: ISODateString;
  executionCount: number;
  successCount: number;
  errorCount: number;
}

export interface WorkflowNodeConfig {
  // Trigger config
  triggerType?: 'new_lead' | 'webhook' | 'schedule' | 'manual' | 'stage_change' | 'message_received';
  triggerFilters?: Record<string, unknown>;

  // Condition config
  conditionField?: string;
  conditionOperator?: 'equals' | 'not_equals' | 'contains' | 'greater_than' | 'less_than' | 'in' | 'not_in';
  conditionValue?: unknown;

  // AI Action config
  aiAgent?: AgentId;
  aiPrompt?: string;
  aiOutputSchema?: Record<string, unknown>;
  aiTemperature?: number;

  // System Action config
  systemAction?: 'send_whatsapp' | 'send_email' | 'create_task' | 'update_lead' | 'call_api' | 'create_record';
  systemActionConfig?: Record<string, unknown>;

  // Delay config
  delayMs?: number;
  delayUnit?: 'minutes' | 'hours' | 'days';

  // Webhook config
  webhookUrl?: string;
  webhookMethod?: 'GET' | 'POST' | 'PUT' | 'PATCH';
  webhookHeaders?: Record<string, string>;
  webhookPayload?: Record<string, unknown>;
}

export interface WorkflowEdge {
  id: string;
  source: string;
  target: string;
  sourceHandle?: string;
  targetHandle?: string;
  label?: string;
  condition?: string; // For conditional edges
}

export interface Workflow {
  id: string;
  name: string;
  description: string;
  version: number;
  isActive: boolean;
  nodes: WorkflowNode[];
  edges: WorkflowEdge[];
  createdAt: ISODateString;
  updatedAt: ISODateString;
  createdBy: string;
  executionStats: WorkflowExecutionStats;
  isDemo: boolean;
}

export interface WorkflowExecutionStats {
  totalExecutions: number;
  successfulExecutions: number;
  failedExecutions: number;
  averageDurationMs: number;
  lastExecution?: ISODateString;
}

export interface WorkflowExecution {
  id: string;
  workflowId: string;
  status: 'running' | 'completed' | 'failed' | 'cancelled';
  startedAt: ISODateString;
  completedAt?: ISODateString;
  triggeredBy: string;
  inputData: Record<string, unknown>;
  outputData?: Record<string, unknown>;
  nodeExecutions: WorkflowNodeExecution[];
  error?: string;
}

export interface WorkflowNodeExecution {
  nodeId: string;
  status: 'pending' | 'running' | 'completed' | 'failed' | 'skipped';
  startedAt?: ISODateString;
  completedAt?: ISODateString;
  inputData?: Record<string, unknown>;
  outputData?: Record<string, unknown>;
  error?: string;
  retryCount: number;
}

// ============================================
// Conversations Types
// ============================================

export type ConversationChannel = 'whatsapp' | 'web_chat' | 'email' | 'phone';

export type ConversationStatus = 'open' | 'pending' | 'closed' | 'transferred' | 'bot_active';

export interface Conversation {
  id: string;
  contactId: string;
  contactName: string;
  contactAvatar?: string;
  channel: ConversationChannel;
  status: ConversationStatus;
  assignedTo?: string;
  assignedToName?: string;
  tags: string[];
  lastMessage: Message;
  unreadCount: number;
  optInStatus: 'opted_in' | 'opted_out' | 'pending' | 'unknown';
  whatsappWindowExpiry?: ISODateString;
  productRecommendations: string[]; // Product IDs
  createdAt: ISODateString;
  updatedAt: ISODateString;
  isDemo: boolean;
}

export interface Message {
  id: string;
  conversationId: string;
  type: 'text' | 'image' | 'document' | 'audio' | 'video' | 'location' | 'contact' | 'template' | 'interactive' | 'system';
  content: string;
  direction: 'inbound' | 'outbound';
  senderId: string;
  senderName: string;
  senderType: 'contact' | 'agent' | 'bot' | 'system';
  status: 'sending' | 'sent' | 'delivered' | 'read' | 'failed';
  timestamp: ISODateString;
  metadata?: Record<string, unknown>;
  suggestedReplies?: SuggestedReply[];
}

export interface SuggestedReply {
  id: string;
  text: string;
  confidence: number;
  agentId: AgentId;
  actionType: 'reply' | 'transfer' | 'escalate' | 'create_task' | 'update_lead';
}

export interface Contact {
  id: string;
  name: string;
  email?: string;
  phone?: string;
  whatsappNumber?: string;
  avatar?: string;
  channel: ConversationChannel;
  tags: string[];
  customFields: Record<string, unknown>;
  optInStatus: 'opted_in' | 'opted_out' | 'pending' | 'unknown';
  whatsappWindowExpiry?: ISODateString;
  assignedTo?: string;
  assignedToName?: string;
  leadId?: string;
  createdAt: ISODateString;
  updatedAt: ISODateString;
  isDemo: boolean;
}

export interface Chatbot {
  id: string;
  name: string;
  description: string;
  channel: ConversationChannel;
  isActive: boolean;
  flowId?: string; // Workflow ID
  welcomeMessage: string;
  fallbackMessage: string;
  supportedLanguages: string[];
  businessHours: BusinessHours;
  configuration: ChatbotConfiguration;
  stats: ChatbotStats;
  isDemo: boolean;
}

export interface BusinessHours {
  timezone: string;
  schedule: Record<string, { open: string; close: string; isClosed: boolean }>;
}

export interface ChatbotConfiguration {
  maxConversationLength: number;
  escalationThreshold: number; // confidence threshold
  humanHandoffEnabled: boolean;
  humanHandoffMessage: string;
  collectContactInfo: boolean;
  contactInfoFields: string[];
  gdprCompliant: boolean;
  dataRetentionDays: number;
}

export interface ChatbotStats {
  totalConversations: number;
  activeConversations: number;
  resolvedByBot: number;
  escalatedToHuman: number;
  averageResolutionTimeMinutes: number;
  satisfactionScore: number; // 0-100
}

// ============================================
// Payments Types
// ============================================

export type PaymentProvider = 'pey' | 'codi' | 'affiliate_network' | 'stripe' | 'paypal' | 'mercadopago' | 'manual';

export type TransactionStatus =
  | 'pending'
  | 'processing'
  | 'confirmed'
  | 'failed'
  | 'cancelled'
  | 'refunded'
  | 'partially_refunded'
  | 'disputed'
  | 'expired';

export type TransactionOrigin = 'direct_sale' | 'affiliate_commission' | 'subscription' | 'refund' | 'chargeback';

export interface Transaction {
  id: string;
  externalId?: string;
  provider: PaymentProvider;
  amount: Money;
  netAmount?: Money;
  fees?: Money;
  status: TransactionStatus;
  origin: TransactionOrigin;
  reference: string; // Commercial reference (order ID, lead ID, etc.)
  description: string;
  customerEmail?: string;
  customerName?: string;
  productId?: string;
  productName?: string;
  affiliateNetworkId?: string;
  affiliateNetworkName?: string;
  commissionRate?: number;
  metadata: Record<string, unknown>;
  webhookEvents: WebhookEvent[];
  reconciliationStatus: 'pending' | 'matched' | 'unmatched' | 'disputed' | 'manual_review';
  reconciledAt?: ISODateString;
  reconciledBy?: string;
  createdAt: ISODateString;
  updatedAt: ISODateString;
  processedAt?: ISODateString;
  isDemo: boolean;
  isSimulated: boolean;
}

export interface CobroResponse {
  id: string;
  reference: string;
  external_id?: string;
  amount: number;
  currency: string;
  status: TransactionStatus;
  payment_method?: string;
  qr_code_url?: string;
  qr_code_data?: string;
  payment_url?: string;
  expires_at?: string;
  created_at: string;
  updated_at: string;
  isSimulated?: boolean;
}

export interface CobroListResponse {
  items: CobroResponse[];
  total: number;
  page: number;
  page_size: number;
  total_pages: number;
}

export interface WebhookEvent {
  id: string;
  provider: PaymentProvider;
  eventType: string;
  payload: Record<string, unknown>;
  receivedAt: ISODateString;
  processedAt?: ISODateString;
  status: 'received' | 'processing' | 'processed' | 'failed' | 'ignored';
  error?: string;
  transactionId?: string;
}

export interface ReconciliationRecord {
  id: string;
  transactionId: string;
  internalRecordId: string;
  internalRecordType: 'sale' | 'commission' | 'payout' | 'expense';
  matchType: 'automatic' | 'manual' | 'rule_based';
  confidence: number; // 0-100
  discrepancies: ReconciliationDiscrepancy[];
  status: 'pending' | 'approved' | 'rejected' | 'escalated';
  reviewedBy?: string;
  reviewedAt?: ISODateString;
  notes?: string;
  createdAt: ISODateString;
  isDemo: boolean;
}

export interface ReconciliationDiscrepancy {
  field: string;
  internalValue: unknown;
  externalValue: unknown;
  severity: 'low' | 'medium' | 'high';
  description: string;
}

export interface PaymentConnection {
  id: string;
  provider: PaymentProvider;
  name: string;
  status: 'connected' | 'disconnected' | 'sandbox' | 'error' | 'demo';
  environment: 'production' | 'sandbox' | 'demo';
  credentialsConfigured: boolean;
  lastSync: ISODateString;
  webhookUrl?: string;
  webhookSecret?: string;
  supportedFeatures: string[];
  isDemo: boolean;
}

// ============================================
// Analytics Types
// ============================================

export interface AnalyticsFilters {
  dateRange: DateRange;
  campaignIds?: string[];
  productIds?: string[];
  channelIds?: string[];
  nicheIds?: string[];
  agentIds?: AgentId[];
}

export interface TimeSeriesPoint {
  date: ISODateString;
  value: number;
  label?: string;
}

export interface TimeSeriesData {
  label: string;
  data: TimeSeriesPoint[];
  color: string;
  type: 'confirmed' | 'reported' | 'estimated';
}

export interface ConversionFunnelStep {
  step: string;
  label: string;
  count: number;
  conversionRate: number; // from previous step
  dropOffRate: number;
}

export interface ConversionFunnel {
  steps: ConversionFunnelStep[];
  totalEntries: number;
  totalConversions: number;
  overallConversionRate: number;
}

export interface PerformanceBreakdown {
  dimension: 'product' | 'niche' | 'channel' | 'campaign' | 'agent' | 'affiliate_network';
  items: PerformanceItem[];
}

export interface PerformanceItem {
  id: string;
  label: string;
  confirmedRevenue: Money;
  reportedCommissions: Money;
  estimatedCommissions: Money;
  conversions: number;
  leads: number;
  conversionRate: number;
  roas?: number;
  cpa?: Money;
  trend: 'up' | 'down' | 'stable';
}

export interface ChatbotPerformance {
  chatbotId: string;
  chatbotName: string;
  totalConversations: number;
  resolvedByBot: number;
  escalatedToHuman: number;
  averageResolutionTimeMinutes: number;
  satisfactionScore: number;
  conversationsByHour: TimeSeriesPoint[];
  topIntents: { intent: string; count: number }[];
  fallbackRate: number;
}

export interface AnalyticsOverview {
  revenueTimeSeries: TimeSeriesData[];
  commissionsTimeSeries: TimeSeriesData[];
  leadsTimeSeries: TimeSeriesData[];
  conversionRateTimeSeries: TimeSeriesData[];
  funnel: ConversionFunnel;
  productPerformance: PerformanceBreakdown;
  nichePerformance: PerformanceBreakdown;
  channelPerformance: PerformanceBreakdown;
  campaignPerformance: PerformanceBreakdown;
  chatbotPerformance: ChatbotPerformance[];
  generatedAt: ISODateString;
  isDemo: boolean;
}

// ============================================
// Admin/Integration Types
// ============================================

export interface Integration {
  id: string;
  name: string;
  type: 'payment' | 'affiliate_network' | 'whatsapp' | 'analytics' | 'ai' | 'crm' | 'email' | 'webhook';
  provider: string;
  status: 'connected' | 'disconnected' | 'sandbox' | 'error' | 'demo';
  configuration: Record<string, unknown>;
  credentials?: Record<string, string>; // Masked
  lastSync: ISODateString;
  syncFrequency: string;
  healthScore: number; // 0-100
  errorMessage?: string;
  isDemo: boolean;
}

export interface User {
  id: string;
  name: string;
  email: string;
  avatar?: string;
  role: 'admin' | 'manager' | 'operator' | 'viewer' | 'developer';
  permissions: string[];
  teamId?: string;
  teamName?: string;
  isActive: boolean;
  lastLogin: ISODateString;
  createdAt: ISODateString;
  isDemo: boolean;
}

export interface AuditLogEntry {
  id: string;
  userId: string;
  userName: string;
  action: string;
  resource: string;
  resourceId: string;
  changes?: Record<string, { from: unknown; to: unknown }>;
  ipAddress?: string;
  userAgent?: string;
  timestamp: ISODateString;
  severity: 'info' | 'warning' | 'critical';
  isDemo: boolean;
}

// ============================================
// UI State Types
// ============================================

export interface SidebarGroup {
  id: string;
  label: string;
  items: SidebarItem[];
}

export interface SidebarItem {
  id: string;
  label: string;
  route: string;
  icon: string;
  badge?: number | string;
  badgeColor?: 'primary' | 'secondary' | 'success' | 'warning' | 'error';
  children?: SidebarItem[];
}

export interface Notification {
  id: string;
  type: 'info' | 'success' | 'warning' | 'error' | 'insight';
  title: string;
  message: string;
  timestamp: ISODateString;
  read: boolean;
  actionUrl?: string;
  actionLabel?: string;
  metadata?: Record<string, unknown>;
}

export interface UserProfile {
  id: string;
  initials: string;
  name: string;
  email: string;
  role: string;
  avatar?: string;
}