// Zod validation schemas for API requests/responses
import { z } from 'zod';

// Common schemas
export const UUIDSchema = z.string().regex(/^[0-9a-f]{32}$/i, 'Invalid UUID format');
export const PaginationParamsSchema = z.object({
  page: z.coerce.number().int().positive().default(1),
  pageSize: z.coerce.number().int().positive().max(100).default(20),
  sortBy: z.string().optional(),
  sortOrder: z.enum(['asc', 'desc']).optional(),
});

export const PaginatedResponseSchema = <T extends z.ZodTypeAny>(itemSchema: T) =>
  z.object({
    items: z.array(itemSchema),
    total: z.number().int().nonnegative(),
    page: z.number().int().positive(),
    pageSize: z.number().int().positive(),
    totalPages: z.number().int().nonnegative(),
  });

// Auth schemas
export const LoginSchema = z.object({
  username: z.string().email('Email inválido'),
  password: z.string().min(1, 'Contraseña requerida'),
});

export const RegisterSchema = z.object({
  email: z.string().email('Email inválido'),
  password: z.string().min(8, 'Mínimo 8 caracteres').max(128),
  fullName: z.string().min(1, 'Nombre requerido').max(255),
  workspaceSlug: z.string().min(1).max(100).optional(),
});

export const DemoLoginSchema = z.object({});

export const TokenResponseSchema = z.object({
  accessToken: z.string(),
  tokenType: z.literal('bearer'),
  expiresIn: z.number().int().positive(),
});

export const DemoUserResponseSchema = TokenResponseSchema.extend({
  user: z.object({
    id: UUIDSchema,
    email: z.string().email(),
    fullName: z.string(),
    role: z.nativeEnum(UserRole),
    status: z.nativeEnum(UserStatus),
    emailVerified: z.boolean(),
    createdAt: z.string(),
  }),
  isDemo: z.boolean(),
});

export const UserResponseSchema = z.object({
  id: UUIDSchema,
  email: z.string().email(),
  fullName: z.string(),
  role: z.string(),
  status: z.string(),
  emailVerified: z.boolean(),
  createdAt: z.string(),
});

export const MeResponseSchema = UserResponseSchema;

// Workspace schemas
export const WorkspaceResponseSchema = z.object({
  id: UUIDSchema,
  name: z.string(),
  slug: z.string(),
  description: z.string().nullable(),
  logoUrl: z.string().nullable(),
  settings: z.record(z.unknown()),
  isActive: z.boolean(),
  ownerId: UUIDSchema,
  createdAt: z.string(),
  updatedAt: z.string(),
});

export const CreateWorkspaceSchema = z.object({
  name: z.string().min(1).max(255),
  slug: z.string().min(1).max(100).regex(/^[a-z0-9-]+$/),
  description: z.string().optional(),
  logoUrl: z.string().url().optional(),
});

export const UpdateWorkspaceSchema = CreateWorkspaceSchema.partial();

export const WorkspaceMemberSchema = z.object({
  userId: UUIDSchema,
  workspaceId: UUIDSchema,
});

// Product schemas
export const ProductResponseSchema = z.object({
  id: UUIDSchema,
  name: z.string(),
  description: z.string().nullable(),
  price: z.number(),
  currency: z.string(),
  affiliateUrl: z.string().nullable(),
  affiliateNetwork: z.string().nullable(),
  metadata: z.record(z.unknown()),
  workspaceId: UUIDSchema,
  createdAt: z.string(),
  updatedAt: z.string(),
});

export const CreateProductSchema = z.object({
  name: z.string().min(1).max(255),
  description: z.string().optional(),
  price: z.number().positive(),
  currency: z.string().length(3).default('MXN'),
  affiliateUrl: z.string().url().optional(),
  affiliateNetwork: z.string().optional(),
  metadata: z.record(z.unknown()).optional(),
});

export const UpdateProductSchema = CreateProductSchema.partial();

// Market schemas
export const MarketNicheResponseSchema = z.object({
  id: UUIDSchema,
  name: z.string(),
  description: z.string().nullable(),
  score: z.number().nullable(),
  competition: z.string().nullable(),
  trend: z.string().nullable(),
  metadata: z.record(z.unknown()),
  workspaceId: UUIDSchema,
  createdAt: z.string(),
  updatedAt: z.string(),
});

export const CreateMarketNicheSchema = z.object({
  name: z.string().min(1).max(255),
  description: z.string().optional(),
  score: z.number().optional(),
  competition: z.string().optional(),
  trend: z.string().optional(),
  metadata: z.record(z.unknown()).optional(),
});

export const UpdateMarketNicheSchema = CreateMarketNicheSchema.partial();

export const ResearchTaskResponseSchema = z.object({
  id: UUIDSchema,
  title: z.string(),
  objective: z.string(),
  nicheCategory: z.string(),
  subcategory: z.string().nullable(),
  sourceType: z.string(),
  sourceName: z.string().nullable(),
  sourceUrl: z.string().nullable(),
  sourceData: z.record(z.unknown()),
  findings: z.record(z.unknown()),
  confidenceScore: z.number(),
  status: z.string(),
  declaredSearchVolume: z.number().nullable(),
  declaredDemandScore: z.number().nullable(),
  createdAt: z.string(),
  updatedAt: z.string().nullable(),
  completedAt: z.string().nullable(),
  workspaceId: UUIDSchema,
  createdById: UUIDSchema,
  relatedOpportunityId: UUIDSchema.nullable(),
});

export const CreateResearchSchema = z.object({
  title: z.string().min(1).max(255),
  objective: z.string().min(1),
  nicheCategory: z.string().min(1),
  subcategory: z.string().optional(),
  sourceType: z.string().default('user'),
  sourceName: z.string().optional(),
  sourceUrl: z.string().url().optional(),
  sourceData: z.record(z.unknown()).default({}),
  findings: z.record(z.unknown()).default({}),
  confidenceScore: z.number().min(0).max(1).default(0),
  declaredSearchVolume: z.number().int().positive().optional(),
  declaredDemandScore: z.number().min(0).max(100).optional(),
});

export const CompleteResearchSchema = z.object({
  findings: z.record(z.unknown()).optional(),
  confidenceScore: z.number().min(0).max(1).optional(),
  status: z.string().default('completed'),
});

export const LinkOpportunitySchema = z.object({
  opportunityId: UUIDSchema,
});

// Offer schemas
export const OfferResponseSchema = z.object({
  id: UUIDSchema,
  name: z.string(),
  description: z.string().nullable(),
  config: z.record(z.unknown()),
  status: z.string(),
  workspaceId: UUIDSchema,
  createdAt: z.string(),
  updatedAt: z.string(),
});

export const CreateOfferSchema = z.object({
  name: z.string().min(1).max(255),
  description: z.string().optional(),
  config: z.record(z.unknown()).default({}),
  status: z.enum(['draft', 'active', 'paused', 'archived']).default('draft'),
});

export const UpdateOfferSchema = CreateOfferSchema.partial();

// Sales schemas
export const LeadResponseSchema = z.object({
  id: UUIDSchema,
  workspaceId: UUIDSchema,
  campaignId: UUIDSchema.nullable(),
  assignedTo: UUIDSchema.nullable(),
  name: z.string(),
  email: z.string().nullable(),
  phone: z.string().nullable(),
  company: z.string().nullable(),
  source: z.string().nullable(),
  status: z.string(),
  score: z.number(),
  notes: z.string().nullable(),
  metadata: z.record(z.unknown()),
  createdAt: z.string(),
  updatedAt: z.string(),
});

export const CreateLeadSchema = z.object({
  name: z.string().min(1).max(255),
  email: z.string().email().optional(),
  phone: z.string().optional(),
  company: z.string().optional(),
  source: z.string().optional(),
  status: z.enum(['new', 'contacted', 'qualified', 'proposal', 'negotiation', 'closed_won', 'closed_lost']).default('new'),
  score: z.number().int().min(0).max(100).default(0),
  notes: z.string().optional(),
  campaignId: UUIDSchema.optional(),
  assignedTo: UUIDSchema.optional(),
  metadata: z.record(z.unknown()).optional(),
});

export const UpdateLeadSchema = CreateLeadSchema.partial();

export const UpdateLeadStageSchema = z.object({
  stage: z.enum(['new', 'contacted', 'qualified', 'proposal', 'negotiation', 'closed_won', 'closed_lost']),
});

export const CampaignResponseSchema = z.object({
  id: UUIDSchema,
  workspaceId: UUIDSchema,
  name: z.string(),
  description: z.string().nullable(),
  status: z.string(),
  startDate: z.string().nullable(),
  endDate: z.string().nullable(),
  budget: z.number().nullable(),
  metadata: z.record(z.unknown()),
  createdAt: z.string(),
  updatedAt: z.string(),
});

export const CreateCampaignSchema = z.object({
  name: z.string().min(1).max(255),
  description: z.string().optional(),
  status: z.enum(['draft', 'active', 'paused', 'completed', 'cancelled']).default('draft'),
  startDate: z.string().datetime().optional(),
  endDate: z.string().datetime().optional(),
  budget: z.number().positive().optional(),
  metadata: z.record(z.unknown()).optional(),
});

export const UpdateCampaignSchema = CreateCampaignSchema.partial();

export const ContactResponseSchema = z.object({
  id: UUIDSchema,
  workspaceId: UUIDSchema,
  leadId: UUIDSchema.nullable(),
  name: z.string(),
  email: z.string().nullable(),
  phone: z.string().nullable(),
  company: z.string().nullable(),
  position: z.string().nullable(),
  metadata: z.record(z.unknown()),
  createdAt: z.string(),
  updatedAt: z.string(),
});

export const CreateContactSchema = z.object({
  name: z.string().min(1).max(255),
  email: z.string().email().optional(),
  phone: z.string().optional(),
  company: z.string().optional(),
  position: z.string().optional(),
  leadId: UUIDSchema.optional(),
  metadata: z.record(z.unknown()).optional(),
});

export const UpdateContactSchema = CreateContactSchema.partial();

// Payment schemas
export const PaymentRequestCreateSchema = z.object({
  amount: z.number().positive().max(999999.99),
  currency: z.string().length(3).default('MXN'),
  origin: z.enum(['direct_sale', 'affiliate', 'commission', 'refund', 'other']).default('direct_sale'),
  provider: z.enum(['pey']).default('pey'),
  paymentMethod: z.string().optional(),
  customerEmail: z.string().email().optional(),
  customerPhone: z.string().optional(),
  customerName: z.string().optional(),
  merchantAccount: z.string().optional(),
  merchantName: z.string().optional(),
  affiliateNetwork: z.string().optional(),
  affiliateProductId: z.string().optional(),
  trackingId: z.string().optional(),
  subId: z.string().optional(),
  expiresInMinutes: z.number().int().positive().max(1440).default(30),
  idempotencyKey: z.string().optional(),
});

export const PaymentRequestResponseSchema = z.object({
  id: UUIDSchema,
  reference: z.string(),
  externalId: z.string().nullable(),
  amount: z.number(),
  currency: z.string(),
  status: z.string(),
  paymentMethod: z.string().nullable(),
  qrCodeUrl: z.string().nullable(),
  qrCodeData: z.string().nullable(),
  paymentUrl: z.string().nullable(),
  expiresAt: z.string().nullable(),
  createdAt: z.string(),
  updatedAt: z.string(),
  isSimulated: z.boolean(),
});

export const TransactionResponseSchema = z.object({
  id: UUIDSchema,
  reference: z.string(),
  externalId: z.string().nullable(),
  amount: z.number(),
  currency: z.string(),
  netAmount: z.number().nullable(),
  feeAmount: z.number().nullable(),
  feePercentage: z.number().nullable(),
  origin: z.string(),
  provider: z.string(),
  status: z.string(),
  paymentMethod: z.string().nullable(),
  qrCodeUrl: z.string().nullable(),
  qrCodeData: z.string().nullable(),
  paymentUrl: z.string().nullable(),
  expiresAt: z.string().nullable(),
  customerEmail: z.string().nullable(),
  customerPhone: z.string().nullable(),
  customerName: z.string().nullable(),
  merchantAccount: z.string().nullable(),
  merchantName: z.string().nullable(),
  affiliateNetwork: z.string().nullable(),
  affiliateProductId: z.string().nullable(),
  trackingId: z.string().nullable(),
  subId: z.string().nullable(),
  confirmedAt: z.string().nullable(),
  failedAt: z.string().nullable(),
  failureReason: z.string().nullable(),
  refundedAt: z.string().nullable(),
  refundReason: z.string().nullable(),
  idempotencyKey: z.string().nullable(),
  reconciliationStatus: z.string(),
  reconciliationId: UUIDSchema.nullable(),
  providerResponse: z.record(z.unknown()),
  providerMetadata: z.record(z.unknown()),
  createdAt: z.string(),
  updatedAt: z.string(),
  isSimulated: z.boolean(),
});

export const PaginatedTransactionsSchema = PaginatedResponseSchema(TransactionResponseSchema);

export const WebhookEventResponseSchema = z.object({
  id: UUIDSchema,
  eventId: z.string(),
  eventType: z.string(),
  provider: z.string(),
  payload: z.record(z.unknown()),
  headers: z.record(z.unknown()),
  signature: z.string().nullable(),
  signatureValid: z.boolean().nullable(),
  timestampValid: z.boolean().nullable(),
  status: z.string(),
  errorMessage: z.string().nullable(),
  retryCount: z.number().int(),
  transactionId: UUIDSchema.nullable(),
  receivedAt: z.string(),
  processedAt: z.string().nullable(),
});

export const ReconciliationResponseSchema = z.object({
  id: UUIDSchema,
  internalTransactionId: UUIDSchema.nullable(),
  externalTransactionId: z.string().nullable(),
  internalAmount: z.number(),
  externalAmount: z.number(),
  difference: z.number(),
  status: z.string(),
  matchType: z.string(),
  confidence: z.number(),
  resolvedAt: z.string().nullable(),
  resolvedBy: UUIDSchema.nullable(),
  resolutionNotes: z.string().nullable(),
  provider: z.string(),
  providerBatchId: z.string().nullable(),
  providerSettlementDate: z.string().nullable(),
  metadata: z.record(z.unknown()),
  createdAt: z.string(),
  updatedAt: z.string(),
});

// Analytics schemas
export const DashboardSummarySchema = z.object({
  kpis: z.array(z.record(z.unknown())),
  insights: z.array(z.record(z.unknown())),
  campaigns: z.array(z.record(z.unknown())),
  affiliateProducts: z.array(z.record(z.unknown())),
  automations: z.array(z.record(z.unknown())),
  recentActivity: z.array(z.record(z.unknown())),
  integrations: z.array(z.record(z.unknown())),
  payments: z.record(z.unknown()),
  conversions: z.record(z.unknown()),
  products: z.record(z.unknown()),
  orders: z.record(z.unknown()),
  dateRange: z.record(z.unknown()),
});

export const AnalyticsFiltersSchema = z.object({
  startDate: z.string().datetime().optional(),
  endDate: z.string().datetime().optional(),
  workspaceId: UUIDSchema.optional(),
  campaignId: UUIDSchema.optional(),
  productId: UUIDSchema.optional(),
  channel: z.string().optional(),
  segment: z.string().optional(),
});

export const AnalyticsOverviewResponseSchema = z.object({
  summary: z.record(z.unknown()),
  charts: z.array(z.record(z.unknown())),
  period: z.object({
    start: z.string(),
    end: z.string(),
  }),
});

export const ConversionFunnelResponseSchema = z.object({
  steps: z.array(z.object({
    name: z.string(),
    count: z.number(),
    conversionRate: z.number(),
  })),
  overallConversionRate: z.number(),
});

export const PerformanceBreakdownResponseSchema = z.object({
  dimension: z.string(),
  breakdown: z.array(z.object({
    value: z.string(),
    count: z.number(),
    revenue: z.number().optional(),
    conversionRate: z.number().optional(),
  })),
});

// Agent schemas
export const AgentResponseSchema = z.object({
  id: UUIDSchema,
  workspaceId: UUIDSchema,
  name: z.string(),
  description: z.string().nullable(),
  type: z.string(),
  config: z.record(z.unknown()),
  isEnabled: z.boolean(),
  isActive: z.boolean(),
  lastRunAt: z.string().nullable(),
  nextRunAt: z.string().nullable(),
  createdAt: z.string(),
  updatedAt: z.string(),
});

export const CreateAgentSchema = z.object({
  name: z.string().min(1).max(255),
  description: z.string().optional(),
  type: z.string(),
  config: z.record(z.unknown()).default({}),
  isEnabled: z.boolean().default(true),
});

export const UpdateAgentSchema = CreateAgentSchema.partial();

export const AgentCollaborationEdgeSchema = z.object({
  source: UUIDSchema,
  target: UUIDSchema,
  type: z.string(),
  weight: z.number(),
});

// Workflow schemas
export const WorkflowResponseSchema = z.object({
  id: UUIDSchema,
  workspaceId: UUIDSchema,
  name: z.string(),
  description: z.string().nullable(),
  definition: z.record(z.unknown()),
  status: z.string(),
  triggerType: z.string(),
  triggerConfig: z.record(z.unknown()),
  isEnabled: z.boolean(),
  createdAt: z.string(),
  updatedAt: z.string(),
});

export const CreateWorkflowSchema = z.object({
  name: z.string().min(1).max(255),
  description: z.string().optional(),
  definition: z.record(z.unknown()),
  triggerType: z.string(),
  triggerConfig: z.record(z.unknown()),
  isEnabled: z.boolean().default(true),
});

export const UpdateWorkflowSchema = CreateWorkflowSchema.partial();

export const WorkflowExecutionResponseSchema = z.object({
  id: UUIDSchema,
  workflowId: UUIDSchema,
  workspaceId: UUIDSchema,
  status: z.string(),
  inputData: z.record(z.unknown()),
  outputData: z.record(z.unknown()).nullable(),
  error: z.string().nullable(),
  startedAt: z.string(),
  completedAt: z.string().nullable(),
  createdAt: z.string(),
});

export const ExecuteWorkflowSchema = z.object({
  inputData: z.record(z.unknown()),
});

// Conversation schemas
export const ConversationResponseSchema = z.object({
  id: UUIDSchema,
  workspaceId: UUIDSchema,
  channel: z.string(),
  status: z.string(),
  contactId: UUIDSchema.nullable(),
  assignedTo: UUIDSchema.nullable(),
  chatbotId: UUIDSchema.nullable(),
  metadata: z.record(z.unknown()),
  createdAt: z.string(),
  updatedAt: z.string(),
});

export const CreateConversationSchema = z.object({
  channel: z.string(),
  contactId: UUIDSchema.optional(),
  assignedTo: UUIDSchema.optional(),
  chatbotId: UUIDSchema.optional(),
  metadata: z.record(z.unknown()).optional(),
});

export const UpdateConversationSchema = CreateConversationSchema.partial();

export const MessageResponseSchema = z.object({
  id: UUIDSchema,
  conversationId: UUIDSchema,
  userId: UUIDSchema.nullable(),
  role: z.enum(['user', 'assistant', 'system']),
  content: z.string(),
  type: z.string(),
  metadata: z.record(z.unknown()),
  createdAt: z.string(),
});

export const SendMessageSchema = z.object({
  content: z.string().min(1),
  type: z.enum(['text', 'image', 'file', 'location', 'contact']).default('text'),
});

export const TransferConversationSchema = z.object({
  userId: UUIDSchema,
});

export const ContactResponseSchema = z.object({
  id: UUIDSchema,
  workspaceId: UUIDSchema,
  leadId: UUIDSchema.nullable(),
  name: z.string(),
  email: z.string().nullable(),
  phone: z.string().nullable(),
  company: z.string().nullable(),
  position: z.string().nullable(),
  metadata: z.record(z.unknown()),
  createdAt: z.string(),
  updatedAt: z.string(),
});

export const ChatbotResponseSchema = z.object({
  id: UUIDSchema,
  workspaceId: UUIDSchema,
  name: z.string(),
  description: z.string().nullable(),
  config: z.record(z.unknown()),
  isEnabled: z.boolean(),
  createdAt: z.string(),
  updatedAt: z.string(),
});

// Approval schemas
export const ApprovalResponseSchema = z.object({
  id: UUIDSchema,
  title: z.string(),
  description: z.string().nullable(),
  status: z.string(),
  requesterId: UUIDSchema,
  approverId: UUIDSchema.nullable(),
  workspaceId: UUIDSchema,
  createdAt: z.string(),
  updatedAt: z.string(),
});

export const CreateApprovalSchema = z.object({
  title: z.string().min(1).max(255),
  description: z.string().optional(),
  approverId: UUIDSchema.optional(),
});

export const UpdateApprovalSchema = z.object({
  status: z.enum(['approved', 'rejected', 'cancelled']),
});

// Webhook schemas
export const WebhookEndpointResponseSchema = z.object({
  id: UUIDSchema,
  workspaceId: UUIDSchema,
  name: z.string(),
  url: z.string().url(),
  events: z.array(z.string()),
  secret: z.string().nullable(),
  isActive: z.boolean(),
  headers: z.record(z.string()),
  retryPolicy: z.record(z.unknown()),
  lastTriggeredAt: z.string().nullable(),
  createdAt: z.string(),
  updatedAt: z.string(),
});

export const CreateWebhookEndpointSchema = z.object({
  name: z.string().min(1).max(255),
  url: z.string().url(),
  events: z.array(z.string()).min(1),
  secret: z.string().optional(),
  isActive: z.boolean().default(true),
  headers: z.record(z.string()).default({}),
  retryPolicy: z.record(z.unknown()).default({}),
});

export const UpdateWebhookEndpointSchema = CreateWebhookEndpointSchema.partial();

export const TestWebhookEndpointSchema = z.object({
  eventType: z.string(),
  payload: z.record(z.unknown()).default({}),
});

// Health schemas
export const HealthResponseSchema = z.object({
  status: z.literal('healthy'),
  app: z.string(),
  version: z.string(),
  environment: z.string(),
});

export const HealthDbResponseSchema = z.object({
  status: z.enum(['healthy', 'unhealthy']),
  database: z.string(),
  error: z.string().optional(),
});

export const ReadinessResponseSchema = z.object({
  ready: z.boolean(),
  checks: z.record(z.string()),
});

export const OllamaHealthResponseSchema = z.object({
  available: z.boolean(),
  defaultModel: z.string(),
  models: z.array(z.string()),
});

// Import enums from models
import { UserRole, UserStatus } from './models';