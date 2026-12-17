// Domain models matching D1 schema

export type UUID = string; // 32-char hex string

export interface JWTPayload {
  sub: string;
  role?: string;
  workspaceId?: string;
  isDemo?: boolean;
  [key: string]: unknown;
}

export interface PaginatedResult<T> {
  items: T[];
  total: number;
  page: number;
  pageSize: number;
  totalPages: number;
}

export interface User {
  id: UUID;
  email: string;
  hashedPassword: string;
  fullName: string;
  avatarUrl?: string;
  role: UserRole;
  status: UserStatus;
  permissions: string[];
  lastLogin?: string;
  emailVerified: boolean;
  isDeleted: boolean;
  deletedAt?: string;
  createdAt: string;
  updatedAt: string;
  workspaceId?: UUID; // Primary workspace
}

export enum UserRole {
  ADMIN = 'admin',
  MANAGER = 'manager',
  OPERATOR = 'operator',
  VIEWER = 'viewer',
  DEVELOPER = 'developer',
}

export enum UserStatus {
  ACTIVE = 'active',
  INACTIVE = 'inactive',
  SUSPENDED = 'suspended',
  PENDING_VERIFICATION = 'pending_verification',
}

export interface Workspace {
  id: UUID;
  name: string;
  slug: string;
  description?: string;
  logoUrl?: string;
  settings: Record<string, unknown>;
  isActive: boolean;
  ownerId: UUID;
  createdAt: string;
  updatedAt: string;
}

export interface UserWorkspace {
  userId: UUID;
  workspaceId: UUID;
}

export interface Approval {
  id: UUID;
  title: string;
  description?: string;
  status: ApprovalStatus;
  requesterId: UUID;
  approverId?: UUID;
  workspaceId: UUID;
  createdAt: string;
  updatedAt: string;
}

export enum ApprovalStatus {
  PENDING = 'pending',
  APPROVED = 'approved',
  REJECTED = 'rejected',
  CANCELLED = 'cancelled',
}

export interface MarketNiche {
  id: UUID;
  name: string;
  description?: string;
  score?: number;
  competition?: string;
  trend?: string;
  metadata: Record<string, unknown>;
  workspaceId: UUID;
  createdAt: string;
  updatedAt: string;
}

export interface Product {
  id: UUID;
  name: string;
  description?: string;
  price: number;
  currency: string;
  affiliateUrl?: string;
  affiliateNetwork?: string;
  metadata: Record<string, unknown>;
  workspaceId: UUID;
  createdAt: string;
  updatedAt: string;
}

export interface Offer {
  id: UUID;
  name: string;
  description?: string;
  config: Record<string, unknown>;
  status: OfferStatus;
  workspaceId: UUID;
  createdAt: string;
  updatedAt: string;
}

export enum OfferStatus {
  DRAFT = 'draft',
  ACTIVE = 'active',
  PAUSED = 'paused',
  ARCHIVED = 'archived',
}

export interface AuditLog {
  id: UUID;
  action: string;
  entityType: string;
  entityId?: UUID;
  userId?: UUID;
  workspaceId: UUID;
  changes: Record<string, unknown>;
  ipAddress?: string;
  userAgent?: string;
  createdAt: string;
}

export interface ResearchTask {
  id: UUID;
  query: string;
  status: ResearchStatus;
  result?: string;
  workspaceId: UUID;
  createdAt: string;
  updatedAt: string;
}

export enum ResearchStatus {
  PENDING = 'pending',
  IN_PROGRESS = 'in_progress',
  COMPLETED = 'completed',
  FAILED = 'failed',
}

// Sales models
export interface Lead {
  id: UUID;
  workspaceId: UUID;
  campaignId?: UUID;
  assignedTo?: UUID;
  name: string;
  email?: string;
  phone?: string;
  company?: string;
  source?: string;
  status: LeadStatus;
  score: number;
  notes?: string;
  metadata: Record<string, unknown>;
  createdAt: string;
  updatedAt: string;
}

export enum LeadStatus {
  NEW = 'new',
  CONTACTED = 'contacted',
  QUALIFIED = 'qualified',
  PROPOSAL = 'proposal',
  NEGOTIATION = 'negotiation',
  CLOSED_WON = 'closed_won',
  CLOSED_LOST = 'closed_lost',
}

export interface Campaign {
  id: UUID;
  workspaceId: UUID;
  name: string;
  description?: string;
  status: CampaignStatus;
  startDate?: string;
  endDate?: string;
  budget?: number;
  metadata: Record<string, unknown>;
  createdAt: string;
  updatedAt: string;
}

export enum CampaignStatus {
  DRAFT = 'draft',
  ACTIVE = 'active',
  PAUSED = 'paused',
  COMPLETED = 'completed',
  CANCELLED = 'cancelled',
}

export interface Contact {
  id: UUID;
  workspaceId: UUID;
  leadId?: UUID;
  name: string;
  email?: string;
  phone?: string;
  company?: string;
  position?: string;
  metadata: Record<string, unknown>;
  createdAt: string;
  updatedAt: string;
}

// Payment models
export interface Transaction {
  id: UUID;
  reference: string;
  externalId?: string;
  amount: number;
  currency: string;
  netAmount?: number;
  feeAmount?: number;
  feePercentage?: number;
  origin: TransactionOrigin;
  provider: PaymentProvider;
  status: TransactionStatus;
  paymentMethod?: string;
  qrCodeUrl?: string;
  qrCodeData?: string;
  paymentUrl?: string;
  expiresAt?: string;
  customerEmail?: string;
  customerPhone?: string;
  customerName?: string;
  merchantAccount?: string;
  merchantName?: string;
  affiliateNetwork?: string;
  affiliateProductId?: string;
  trackingId?: string;
  subId?: string;
  confirmedAt?: string;
  failedAt?: string;
  failureReason?: string;
  refundedAt?: string;
  refundReason?: string;
  idempotencyKey?: string;
  reconciliationStatus: ReconciliationStatus;
  reconciliationId?: UUID;
  providerResponse: Record<string, unknown>;
  providerMetadata: Record<string, unknown>;
  workspaceId: UUID;
  isSimulated: boolean;
  createdAt: string;
  updatedAt: string;
}

export enum TransactionOrigin {
  DIRECT_SALE = 'direct_sale',
  AFFILIATE = 'affiliate',
  COMMISSION = 'commission',
  REFUND = 'refund',
  OTHER = 'other',
}

export enum PaymentProvider {
  PEY = 'pey',
}

export enum TransactionStatus {
  PENDING = 'pending',
  PROCESSING = 'processing',
  CONFIRMED = 'confirmed',
  FAILED = 'failed',
  REFUNDED = 'refunded',
  EXPIRED = 'expired',
  CANCELLED = 'cancelled',
}

export enum ReconciliationStatus {
  PENDING = 'pending',
  MATCHED = 'matched',
  DISCREPANCY = 'discrepancy',
  RESOLVED = 'resolved',
}

export interface WebhookEvent {
  id: UUID;
  eventId: string;
  eventType: string;
  provider: PaymentProvider;
  payload: Record<string, unknown>;
  headers: Record<string, unknown>;
  signature?: string;
  signatureValid?: boolean;
  timestampValid?: boolean;
  status: WebhookEventStatus;
  errorMessage?: string;
  retryCount: number;
  transactionId?: UUID;
  workspaceId: UUID;
  receivedAt: string;
  processedAt?: string;
}

export enum WebhookEventStatus {
  RECEIVED = 'received',
  PROCESSING = 'processing',
  PROCESSED = 'processed',
  FAILED = 'failed',
  IGNORED = 'ignored',
}

export interface Reconciliation {
  id: UUID;
  internalTransactionId?: UUID;
  externalTransactionId?: string;
  internalAmount: number;
  externalAmount: number;
  difference: number;
  status: ReconciliationStatus;
  matchType: string;
  confidence: number;
  resolvedAt?: string;
  resolvedBy?: UUID;
  resolutionNotes?: string;
  provider: PaymentProvider;
  providerBatchId?: string;
  providerSettlementDate?: string;
  metadata: Record<string, unknown>;
  workspaceId: UUID;
  createdAt: string;
  updatedAt: string;
}

// Analytics models
export interface AnalyticsSnapshot {
  id: UUID;
  workspaceId: UUID;
  period: AnalyticsPeriod;
  metricType: MetricType;
  value: number;
  metadata: Record<string, unknown>;
  createdAt: string;
}

export enum AnalyticsPeriod {
  DAILY = 'daily',
  WEEKLY = 'weekly',
  MONTHLY = 'monthly',
  QUARTERLY = 'quarterly',
  YEARLY = 'yearly',
}

export enum MetricType {
  REVENUE = 'revenue',
  COMMISSIONS = 'commissions',
  LEADS = 'leads',
  CONVERSIONS = 'conversions',
  TRAFFIC = 'traffic',
  CTR = 'ctr',
  CPC = 'cpc',
  ROAS = 'roas',
}

export interface Report {
  id: UUID;
  workspaceId: UUID;
  name: string;
  description?: string;
  type: string;
  format: ReportFormat;
  status: ReportStatus;
  filters: Record<string, unknown>;
  fileUrl?: string;
  generatedAt?: string;
  createdAt: string;
  updatedAt: string;
}

export enum ReportFormat {
  CSV = 'csv',
  PDF = 'pdf',
  XLSX = 'xlsx',
  JSON = 'json',
}

export enum ReportStatus {
  PENDING = 'pending',
  GENERATING = 'generating',
  COMPLETED = 'completed',
  FAILED = 'failed',
}

// Agent models
export interface Agent {
  id: UUID;
  workspaceId: UUID;
  name: string;
  description?: string;
  type: string;
  config: Record<string, unknown>;
  isEnabled: boolean;
  isActive: boolean;
  lastRunAt?: string;
  nextRunAt?: string;
  createdAt: string;
  updatedAt: string;
}

export interface Conversation {
  id: UUID;
  workspaceId: UUID;
  channel: string;
  status: ConversationStatus;
  contactId?: UUID;
  assignedTo?: UUID;
  chatbotId?: UUID;
  metadata: Record<string, unknown>;
  createdAt: string;
  updatedAt: string;
}

export enum ConversationStatus {
  OPEN = 'open',
  IN_PROGRESS = 'in_progress',
  WAITING = 'waiting',
  RESOLVED = 'resolved',
  CLOSED = 'closed',
}

export interface Message {
  id: UUID;
  conversationId: UUID;
  userId?: UUID;
  role: 'user' | 'assistant' | 'system';
  content: string;
  type: MessageType;
  metadata: Record<string, unknown>;
  createdAt: string;
}

export enum MessageType {
  TEXT = 'text',
  IMAGE = 'image',
  FILE = 'file',
  LOCATION = 'location',
  CONTACT = 'contact',
}

export interface Chatbot {
  id: UUID;
  workspaceId: UUID;
  name: string;
  description?: string;
  config: Record<string, unknown>;
  isEnabled: boolean;
  createdAt: string;
  updatedAt: string;
}

// Workflow models
export interface Workflow {
  id: UUID;
  workspaceId: UUID;
  name: string;
  description?: string;
  definition: Record<string, unknown>;
  status: WorkflowStatus;
  triggerType: string;
  triggerConfig: Record<string, unknown>;
  isEnabled: boolean;
  createdAt: string;
  updatedAt: string;
}

export enum WorkflowStatus {
  DRAFT = 'draft',
  ACTIVE = 'active',
  PAUSED = 'paused',
  ARCHIVED = 'archived',
}

export interface WorkflowExecution {
  id: UUID;
  workflowId: UUID;
  workspaceId: UUID;
  status: ExecutionStatus;
  inputData: Record<string, unknown>;
  outputData?: Record<string, unknown>;
  error?: string;
  startedAt: string;
  completedAt?: string;
  createdAt: string;
}

export enum ExecutionStatus {
  PENDING = 'pending',
  RUNNING = 'running',
  COMPLETED = 'completed',
  FAILED = 'failed',
  CANCELLED = 'cancelled',
}

// Webhook endpoint config
export interface WebhookEndpoint {
  id: UUID;
  workspaceId: UUID;
  name: string;
  url: string;
  events: string[];
  secret?: string;
  isActive: boolean;
  headers: Record<string, string>;
  retryPolicy: Record<string, unknown>;
  lastTriggeredAt?: string;
  createdAt: string;
  updatedAt: string;
}