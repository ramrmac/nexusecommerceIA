-- Nexus Affiliate Commerce AI - Initial D1 Schema
-- Migration: 0001_initial
-- Description: Create all tables for the Nexus backend

-- ============================================
-- CORE TABLES
-- ============================================

-- Users table
CREATE TABLE IF NOT EXISTS users (
    id BLOB PRIMARY KEY,
    email TEXT UNIQUE NOT NULL,
    hashed_password TEXT NOT NULL,
    full_name TEXT NOT NULL,
    avatar_url TEXT,
    role TEXT NOT NULL DEFAULT 'operator' CHECK (role IN ('admin','manager','operator','viewer','developer')),
    status TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive','suspended','pending_verification')),
    permissions TEXT DEFAULT '[]',
    last_login TEXT,
    email_verified INTEGER DEFAULT 0,
    is_deleted INTEGER DEFAULT 0,
    deleted_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_status ON users(status);

-- Workspaces table
CREATE TABLE IF NOT EXISTS workspaces (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    description TEXT,
    logo_url TEXT,
    settings TEXT DEFAULT '{}',
    is_active INTEGER DEFAULT 1,
    owner_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (owner_id) REFERENCES users(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_workspaces_slug ON workspaces(slug);
CREATE INDEX IF NOT EXISTS idx_workspaces_owner ON workspaces(owner_id);

-- User-Workspace many-to-many
CREATE TABLE IF NOT EXISTS user_workspace (
    user_id BLOB NOT NULL,
    workspace_id BLOB NOT NULL,
    PRIMARY KEY (user_id, workspace_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_user_workspace_user ON user_workspace(user_id);
CREATE INDEX IF NOT EXISTS idx_user_workspace_workspace ON user_workspace(workspace_id);

-- API Keys
CREATE TABLE IF NOT EXISTS api_keys (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    key_hash TEXT UNIQUE NOT NULL,
    key_prefix TEXT NOT NULL,
    scopes TEXT DEFAULT '[]',
    expires_at TEXT,
    last_used_at TEXT,
    is_active INTEGER DEFAULT 1,
    user_id BLOB NOT NULL,
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_api_keys_hash ON api_keys(key_hash);
CREATE INDEX IF NOT EXISTS idx_api_keys_user ON api_keys(user_id);
CREATE INDEX IF NOT EXISTS idx_api_keys_workspace ON api_keys(workspace_id);

-- ============================================
-- APPROVALS
-- ============================================

CREATE TABLE IF NOT EXISTS approvals (
    id BLOB PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending','approved','rejected','cancelled')),
    requester_id BLOB NOT NULL,
    approver_id BLOB,
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
    FOREIGN KEY (requester_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (approver_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_approvals_workspace ON approvals(workspace_id);
CREATE INDEX IF NOT EXISTS idx_approvals_status ON approvals(status);

-- ============================================
-- MARKET INTELLIGENCE
-- ============================================

CREATE TABLE IF NOT EXISTS market_niches (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    score REAL,
    competition TEXT,
    trend TEXT,
    metadata TEXT DEFAULT '{}',
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_market_niches_workspace ON market_niches(workspace_id);

CREATE TABLE IF NOT EXISTS research_tasks (
    id BLOB PRIMARY KEY,
    query TEXT NOT NULL,
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending','in_progress','completed','failed')),
    result TEXT,
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_research_tasks_workspace ON research_tasks(workspace_id);

-- ============================================
-- PRODUCTS (AFFILIATE)
-- ============================================

CREATE TABLE IF NOT EXISTS products (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    price REAL,
    currency TEXT DEFAULT 'MXN',
    affiliate_url TEXT,
    affiliate_network TEXT,
    metadata TEXT DEFAULT '{}',
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_products_workspace ON products(workspace_id);

-- ============================================
-- OFFERS
-- ============================================

CREATE TABLE IF NOT EXISTS offers (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    config TEXT DEFAULT '{}',
    status TEXT DEFAULT 'draft' CHECK (status IN ('draft','active','paused','archived')),
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_offers_workspace ON offers(workspace_id);

-- ============================================
-- AUDIT LOGS
-- ============================================

CREATE TABLE IF NOT EXISTS audit_logs (
    id BLOB PRIMARY KEY,
    action TEXT NOT NULL,
    entity_type TEXT NOT NULL,
    entity_id BLOB,
    user_id BLOB,
    workspace_id BLOB NOT NULL,
    changes TEXT DEFAULT '{}',
    ip_address TEXT,
    user_agent TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_audit_logs_workspace ON audit_logs(workspace_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_entity ON audit_logs(entity_type, entity_id);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created ON audit_logs(created_at);

-- ============================================
-- SALES CRM
-- ============================================

CREATE TABLE IF NOT EXISTS leads (
    id BLOB PRIMARY KEY,
    workspace_id BLOB NOT NULL,
    campaign_id BLOB,
    assigned_to BLOB,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    company TEXT,
    source TEXT,
    status TEXT DEFAULT 'new' CHECK (status IN ('new','contacted','qualified','proposal','negotiation','closed_won','closed_lost')),
    score INTEGER DEFAULT 0,
    notes TEXT,
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
    FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE SET NULL,
    FOREIGN KEY (assigned_to) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_leads_workspace ON leads(workspace_id);
CREATE INDEX IF NOT EXISTS idx_leads_status ON leads(status);
CREATE INDEX IF NOT EXISTS idx_leads_campaign ON leads(campaign_id);
CREATE INDEX IF NOT EXISTS idx_leads_assigned ON leads(assigned_to);

CREATE TABLE IF NOT EXISTS campaigns (
    id BLOB PRIMARY KEY,
    workspace_id BLOB NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'draft' CHECK (status IN ('draft','active','paused','completed','cancelled')),
    start_date TEXT,
    end_date TEXT,
    budget REAL,
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_campaigns_workspace ON campaigns(workspace_id);

CREATE TABLE IF NOT EXISTS contacts (
    id BLOB PRIMARY KEY,
    workspace_id BLOB NOT NULL,
    lead_id BLOB,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    company TEXT,
    position TEXT,
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
    FOREIGN KEY (lead_id) REFERENCES leads(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_contacts_workspace ON contacts(workspace_id);
CREATE INDEX IF NOT EXISTS idx_contacts_lead ON contacts(lead_id);

-- ============================================
-- PAYMENTS
-- ============================================

CREATE TABLE IF NOT EXISTS transactions (
    id BLOB PRIMARY KEY,
    reference TEXT UNIQUE NOT NULL,
    external_id TEXT,
    amount REAL NOT NULL,
    currency TEXT NOT NULL DEFAULT 'MXN',
    net_amount REAL,
    fee_amount REAL,
    fee_percentage REAL,
    origin TEXT NOT NULL DEFAULT 'direct_sale' CHECK (origin IN ('direct_sale','affiliate','commission','refund','other')),
    provider TEXT NOT NULL DEFAULT 'pey' CHECK (provider IN ('pey')),
    status TEXT NOT NULL DEFAULT 'pending' CHECK (status IN ('pending','processing','confirmed','failed','refunded','expired','cancelled')),
    payment_method TEXT,
    qr_code_url TEXT,
    qr_code_data TEXT,
    payment_url TEXT,
    expires_at TEXT,
    customer_email TEXT,
    customer_phone TEXT,
    customer_name TEXT,
    merchant_account TEXT,
    merchant_name TEXT,
    affiliate_network TEXT,
    affiliate_product_id TEXT,
    tracking_id TEXT,
    sub_id TEXT,
    confirmed_at TEXT,
    failed_at TEXT,
    failure_reason TEXT,
    refunded_at TEXT,
    refund_reason TEXT,
    idempotency_key TEXT,
    reconciliation_status TEXT DEFAULT 'pending' CHECK (reconciliation_status IN ('pending','matched','discrepancy','resolved')),
    reconciliation_id BLOB,
    provider_response TEXT DEFAULT '{}',
    provider_metadata TEXT DEFAULT '{}',
    workspace_id BLOB NOT NULL,
    is_simulated INTEGER DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
    FOREIGN KEY (reconciliation_id) REFERENCES reconciliations(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_transactions_workspace ON transactions(workspace_id);
CREATE INDEX IF NOT EXISTS idx_transactions_reference ON transactions(reference);
CREATE INDEX IF NOT EXISTS idx_transactions_external ON transactions(external_id);
CREATE INDEX IF NOT EXISTS idx_transactions_status ON transactions(status);
CREATE INDEX IF NOT EXISTS idx_transactions_origin ON transactions(origin);
CREATE INDEX IF NOT EXISTS idx_transactions_created ON transactions(created_at);

CREATE TABLE IF NOT EXISTS webhook_events (
    id BLOB PRIMARY KEY,
    event_id TEXT NOT NULL,
    event_type TEXT NOT NULL,
    provider TEXT NOT NULL DEFAULT 'pey',
    payload TEXT DEFAULT '{}',
    headers TEXT DEFAULT '{}',
    signature TEXT,
    signature_valid INTEGER,
    timestamp_valid INTEGER,
    status TEXT DEFAULT 'received' CHECK (status IN ('received','processing','processed','failed','ignored')),
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    transaction_id BLOB,
    workspace_id BLOB NOT NULL,
    received_at TEXT NOT NULL,
    processed_at TEXT,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
    FOREIGN KEY (transaction_id) REFERENCES transactions(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_webhook_events_workspace ON webhook_events(workspace_id);
CREATE INDEX IF NOT EXISTS idx_webhook_events_transaction ON webhook_events(transaction_id);
CREATE INDEX IF NOT EXISTS idx_webhook_events_status ON webhook_events(status);

CREATE TABLE IF NOT EXISTS reconciliations (
    id BLOB PRIMARY KEY,
    internal_transaction_id BLOB,
    external_transaction_id TEXT,
    internal_amount REAL NOT NULL,
    external_amount REAL NOT NULL,
    difference REAL NOT NULL,
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending','matched','discrepancy','resolved')),
    match_type TEXT,
    confidence REAL,
    resolved_at TEXT,
    resolved_by BLOB,
    resolution_notes TEXT,
    provider TEXT NOT NULL DEFAULT 'pey',
    provider_batch_id TEXT,
    provider_settlement_date TEXT,
    metadata TEXT DEFAULT '{}',
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
    FOREIGN KEY (internal_transaction_id) REFERENCES transactions(id) ON DELETE SET NULL,
    FOREIGN KEY (resolved_by) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_reconciliations_workspace ON reconciliations(workspace_id);
CREATE INDEX IF NOT EXISTS idx_reconciliations_status ON reconciliations(status);
CREATE INDEX IF NOT EXISTS idx_reconciliations_internal_tx ON reconciliations(internal_transaction_id);

-- ============================================
-- ANALYTICS
-- ============================================

CREATE TABLE IF NOT EXISTS analytics_snapshots (
    id BLOB PRIMARY KEY,
    workspace_id BLOB NOT NULL,
    period TEXT NOT NULL CHECK (period IN ('daily','weekly','monthly','quarterly','yearly')),
    metric_type TEXT NOT NULL CHECK (metric_type IN ('revenue','commissions','leads','conversions','traffic','ctr','cpc','roas')),
    value REAL NOT NULL,
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_analytics_snapshots_workspace ON analytics_snapshots(workspace_id);
CREATE INDEX IF NOT EXISTS idx_analytics_snapshots_period ON analytics_snapshots(period);
CREATE INDEX IF NOT EXISTS idx_analytics_snapshots_created ON analytics_snapshots(created_at);

CREATE TABLE IF NOT EXISTS reports (
    id BLOB PRIMARY KEY,
    workspace_id BLOB NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    type TEXT NOT NULL,
    format TEXT DEFAULT 'json' CHECK (format IN ('csv','pdf','xlsx','json')),
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending','generating','completed','failed')),
    filters TEXT DEFAULT '{}',
    file_url TEXT,
    generated_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_reports_workspace ON reports(workspace_id);
CREATE INDEX IF NOT EXISTS idx_reports_status ON reports(status);

-- ============================================
-- AGENTS
-- ============================================

CREATE TABLE IF NOT EXISTS agents (
    id BLOB PRIMARY KEY,
    workspace_id BLOB NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    type TEXT NOT NULL,
    config TEXT DEFAULT '{}',
    is_enabled INTEGER DEFAULT 1,
    is_active INTEGER DEFAULT 1,
    last_run_at TEXT,
    next_run_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_agents_workspace ON agents(workspace_id);

-- ============================================
-- CONVERSATIONS
-- ============================================

CREATE TABLE IF NOT EXISTS conversations (
    id BLOB PRIMARY KEY,
    workspace_id BLOB NOT NULL,
    channel TEXT NOT NULL,
    status TEXT DEFAULT 'open' CHECK (status IN ('open','in_progress','waiting','resolved','closed')),
    contact_id BLOB,
    assigned_to BLOB,
    chatbot_id BLOB,
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
    FOREIGN KEY (contact_id) REFERENCES contacts(id) ON DELETE SET NULL,
    FOREIGN KEY (assigned_to) REFERENCES users(id) ON DELETE SET NULL,
    FOREIGN KEY (chatbot_id) REFERENCES chatbots(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_conversations_workspace ON conversations(workspace_id);
CREATE INDEX IF NOT EXISTS idx_conversations_status ON conversations(status);
CREATE INDEX IF NOT EXISTS idx_conversations_assigned ON conversations(assigned_to);

CREATE TABLE IF NOT EXISTS messages (
    id BLOB PRIMARY KEY,
    conversation_id BLOB NOT NULL,
    user_id BLOB,
    role TEXT NOT NULL CHECK (role IN ('user','assistant','system')),
    content TEXT NOT NULL,
    type TEXT DEFAULT 'text' CHECK (type IN ('text','image','file','location','contact')),
    metadata TEXT DEFAULT '{}',
    created_at TEXT NOT NULL,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_messages_created ON messages(created_at);

CREATE TABLE IF NOT EXISTS chatbots (
    id BLOB PRIMARY KEY,
    workspace_id BLOB NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    config TEXT DEFAULT '{}',
    is_enabled INTEGER DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_chatbots_workspace ON chatbots(workspace_id);

-- ============================================
-- WORKFLOWS
-- ============================================

CREATE TABLE IF NOT EXISTS workflows (
    id BLOB PRIMARY KEY,
    workspace_id BLOB NOT NULL,
    name TEXT NOT NULL,
    description TEXT,
    definition TEXT DEFAULT '{}',
    status TEXT DEFAULT 'draft' CHECK (status IN ('draft','active','paused','archived')),
    trigger_type TEXT NOT NULL,
    trigger_config TEXT DEFAULT '{}',
    is_enabled INTEGER DEFAULT 1,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_workflows_workspace ON workflows(workspace_id);

CREATE TABLE IF NOT EXISTS workflow_executions (
    id BLOB PRIMARY KEY,
    workflow_id BLOB NOT NULL,
    workspace_id BLOB NOT NULL,
    status TEXT DEFAULT 'pending' CHECK (status IN ('pending','running','completed','failed','cancelled')),
    input_data TEXT DEFAULT '{}',
    output_data TEXT,
    error TEXT,
    started_at TEXT NOT NULL,
    completed_at TEXT,
    created_at TEXT NOT NULL,
    FOREIGN KEY (workflow_id) REFERENCES workflows(id) ON DELETE CASCADE,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_workflow_executions_workflow ON workflow_executions(workflow_id);
CREATE INDEX IF NOT EXISTS idx_workflow_executions_workspace ON workflow_executions(workspace_id);
CREATE INDEX IF NOT EXISTS idx_workflow_executions_status ON workflow_executions(status);

-- ============================================
-- WEBHOOK ENDPOINTS
-- ============================================

CREATE TABLE IF NOT EXISTS webhook_endpoints (
    id BLOB PRIMARY KEY,
    workspace_id BLOB NOT NULL,
    name TEXT NOT NULL,
    url TEXT NOT NULL,
    events TEXT DEFAULT '[]',
    secret TEXT,
    is_active INTEGER DEFAULT 1,
    headers TEXT DEFAULT '{}',
    retry_policy TEXT DEFAULT '{}',
    last_triggered_at TEXT,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_webhook_endpoints_workspace ON webhook_endpoints(workspace_id);