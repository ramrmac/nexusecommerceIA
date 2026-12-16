-- Esquema completo para Cloudflare D1 (SQLite compatible)
-- Ejecutar: wrangler d1 execute nexus-db --remote --file=scripts/d1_schema.sql

-- ============================================
-- USUARIOS Y AUTENTICACIÓN
-- ============================================

CREATE TABLE IF NOT EXISTS users (
    id BLOB PRIMARY KEY,  -- UUID as 16 bytes
    email TEXT UNIQUE NOT NULL,
    hashed_password TEXT NOT NULL,
    full_name TEXT NOT NULL,
    avatar_url TEXT,
    role TEXT DEFAULT 'operator',
    status TEXT DEFAULT 'active',
    permissions TEXT DEFAULT '[]',  -- JSON array
    last_login TEXT,
    email_verified INTEGER DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    deleted_at TEXT,
    is_deleted INTEGER DEFAULT 0
);

CREATE INDEX IF NOT EXISTS idx_users_email ON users(email);
CREATE INDEX IF NOT EXISTS idx_users_workspace ON users(created_at);

CREATE TABLE IF NOT EXISTS workspaces (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    description TEXT,
    logo_url TEXT,
    settings TEXT DEFAULT '{}',  -- JSON
    is_active INTEGER DEFAULT 1,
    owner_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (owner_id) REFERENCES users(id)
);

CREATE INDEX IF NOT EXISTS idx_workspaces_slug ON workspaces(slug);
CREATE INDEX IF NOT EXISTS idx_workspaces_owner ON workspaces(owner_id);

CREATE TABLE IF NOT EXISTS user_workspace (
    user_id BLOB NOT NULL,
    workspace_id BLOB NOT NULL,
    PRIMARY KEY (user_id, workspace_id),
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS api_keys (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    key_hash TEXT UNIQUE NOT NULL,
    key_prefix TEXT NOT NULL,
    scopes TEXT DEFAULT '[]',  -- JSON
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

CREATE INDEX IF NOT EXISTS idx_api_keys_workspace ON api_keys(workspace_id);
CREATE INDEX IF NOT EXISTS idx_api_keys_key_hash ON api_keys(key_hash);

-- ============================================
-- PAGOS Y TRANSACCIONES
-- ============================================

CREATE TABLE IF NOT EXISTS transactions (
    id BLOB PRIMARY KEY,
    reference TEXT UNIQUE NOT NULL,
    external_id TEXT,
    amount REAL NOT NULL,
    currency TEXT DEFAULT 'MXN',
    net_amount REAL,
    fee_amount REAL,
    fee_percentage REAL,
    origin TEXT DEFAULT 'direct_sale',
    provider TEXT DEFAULT 'pey',
    status TEXT DEFAULT 'pending',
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
    subid TEXT,
    confirmed_at TEXT,
    failed_at TEXT,
    failure_reason TEXT,
    refunded_at TEXT,
    refund_reason TEXT,
    idempotency_key TEXT UNIQUE,
    reconciliation_status TEXT DEFAULT 'pending',
    reconciliation_id BLOB,
    provider_response TEXT DEFAULT '{}',
    provider_metadata TEXT DEFAULT '{}',
    provider_transaction_id TEXT,
    provider_payment_link_id TEXT,
    provider_codi_id TEXT,
    client_reference_id TEXT,
    is_simulated INTEGER DEFAULT 0,
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id),
    FOREIGN KEY (reconciliation_id) REFERENCES reconciliations(id)
);

CREATE INDEX IF NOT EXISTS idx_transactions_workspace_status ON transactions(workspace_id, status);
CREATE INDEX IF NOT EXISTS idx_transactions_workspace_origin ON transactions(workspace_id, origin);
CREATE INDEX IF NOT EXISTS idx_transactions_reference_provider ON transactions(reference, provider);
CREATE INDEX IF NOT EXISTS idx_transactions_provider_transaction_id ON transactions(provider_transaction_id);
CREATE INDEX IF NOT EXISTS idx_transactions_provider_payment_link_id ON transactions(provider_payment_link_id);
CREATE INDEX IF NOT EXISTS idx_transactions_provider_codi_id ON transactions(provider_codi_id);
CREATE INDEX IF NOT EXISTS idx_transactions_client_reference_id ON transactions(client_reference_id);
CREATE INDEX IF NOT EXISTS idx_transactions_workspace_created ON transactions(workspace_id, created_at);
CREATE INDEX IF NOT EXISTS idx_transactions_status ON transactions(status);

CREATE TABLE IF NOT EXISTS webhook_events (
    id BLOB PRIMARY KEY,
    event_id TEXT UNIQUE NOT NULL,
    event_type TEXT NOT NULL,
    provider TEXT DEFAULT 'pey',
    payload TEXT DEFAULT '{}',  -- JSON
    headers TEXT DEFAULT '{}',  -- JSON
    signature TEXT,
    signature_valid INTEGER,
    timestamp_valid INTEGER,
    status TEXT DEFAULT 'received',
    error_message TEXT,
    retry_count INTEGER DEFAULT 0,
    max_retries INTEGER DEFAULT 3,
    transaction_id BLOB,
    workspace_id BLOB NOT NULL,
    received_at TEXT NOT NULL,
    processed_at TEXT,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
    FOREIGN KEY (transaction_id) REFERENCES transactions(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_webhook_events_workspace_status ON webhook_events(workspace_id, status);
CREATE INDEX IF NOT EXISTS idx_webhook_events_provider_type ON webhook_events(provider, event_type);
CREATE INDEX IF NOT EXISTS idx_webhook_events_received_at ON webhook_events(received_at);
CREATE INDEX IF NOT EXISTS idx_webhook_events_event_id ON webhook_events(event_id);

CREATE TABLE IF NOT EXISTS reconciliations (
    id BLOB PRIMARY KEY,
    internal_transaction_id BLOB,
    external_transaction_id TEXT,
    internal_amount REAL NOT NULL,
    external_amount REAL NOT NULL,
    difference REAL DEFAULT 0.0,
    status TEXT DEFAULT 'pending',
    match_type TEXT NOT NULL,
    confidence REAL DEFAULT 0.0,
    resolved_at TEXT,
    resolved_by BLOB,
    resolution_notes TEXT,
    provider TEXT DEFAULT 'pey',
    provider_batch_id TEXT,
    provider_settlement_date TEXT,
    meta TEXT DEFAULT '{}',  -- JSON
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE,
    FOREIGN KEY (internal_transaction_id) REFERENCES transactions(id) ON DELETE SET NULL
);

CREATE INDEX IF NOT EXISTS idx_reconciliations_workspace ON reconciliations(workspace_id);
CREATE INDEX IF NOT EXISTS idx_reconciliations_status ON reconciliations(status);

-- ============================================
-- AGENTES E IA
-- ============================================

CREATE TABLE IF NOT EXISTS agents (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    type TEXT NOT NULL,
    config TEXT DEFAULT '{}',  -- JSON
    status TEXT DEFAULT 'active',
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_agents_workspace ON agents(workspace_id);
CREATE INDEX IF NOT EXISTS idx_agents_status ON agents(status);

CREATE TABLE IF NOT EXISTS agent_collaboration_edges (
    id BLOB PRIMARY KEY,
    source_agent_id BLOB NOT NULL,
    target_agent_id BLOB NOT NULL,
    relationship_type TEXT NOT NULL,
    config TEXT DEFAULT '{}',  -- JSON
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (source_agent_id) REFERENCES agents(id) ON DELETE CASCADE,
    FOREIGN KEY (target_agent_id) REFERENCES agents(id) ON DELETE CASCADE,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_agent_edges_source ON agent_collaboration_edges(source_agent_id);
CREATE INDEX IF NOT EXISTS idx_agent_edges_target ON agent_collaboration_edges(target_agent_id);
CREATE INDEX IF NOT EXISTS idx_agent_edges_workspace ON agent_collaboration_edges(workspace_id);

-- ============================================
-- WORKFLOWS
-- ============================================

CREATE TABLE IF NOT EXISTS workflows (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    definition TEXT DEFAULT '{}',  -- JSON
    status TEXT DEFAULT 'draft',
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_workflows_workspace ON workflows(workspace_id);
CREATE INDEX IF NOT EXISTS idx_workflows_status ON workflows(status);

CREATE TABLE IF NOT EXISTS workflow_nodes (
    id BLOB PRIMARY KEY,
    workflow_id BLOB NOT NULL,
    node_type TEXT NOT NULL,
    config TEXT DEFAULT '{}',  -- JSON
    position_x REAL DEFAULT 0,
    position_y REAL DEFAULT 0,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workflow_id) REFERENCES workflows(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_workflow_nodes_workflow ON workflow_nodes(workflow_id);

CREATE TABLE IF NOT EXISTS workflow_edges (
    id BLOB PRIMARY KEY,
    workflow_id BLOB NOT NULL,
    source_node_id BLOB NOT NULL,
    target_node_id BLOB NOT NULL,
    config TEXT DEFAULT '{}',  -- JSON
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workflow_id) REFERENCES workflows(id) ON DELETE CASCADE,
    FOREIGN KEY (source_node_id) REFERENCES workflow_nodes(id) ON DELETE CASCADE,
    FOREIGN KEY (target_node_id) REFERENCES workflow_nodes(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_workflow_edges_workflow ON workflow_edges(workflow_id);
CREATE INDEX IF NOT EXISTS idx_workflow_edges_source ON workflow_edges(source_node_id);
CREATE INDEX IF NOT EXISTS idx_workflow_edges_target ON workflow_edges(target_node_id);

CREATE TABLE IF NOT EXISTS workflow_executions (
    id BLOB PRIMARY KEY,
    workflow_id BLOB NOT NULL,
    status TEXT DEFAULT 'pending',
    input_data TEXT DEFAULT '{}',  -- JSON
    output_data TEXT,  -- JSON
    error_message TEXT,
    started_at TEXT,
    completed_at TEXT,
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workflow_id) REFERENCES workflows(id) ON DELETE CASCADE,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_workflow_executions_workflow ON workflow_executions(workflow_id);
CREATE INDEX IF NOT EXISTS idx_workflow_executions_status ON workflow_executions(status);

-- ============================================
-- CONVERSACIONES Y CHAT
-- ============================================

CREATE TABLE IF NOT EXISTS conversations (
    id BLOB PRIMARY KEY,
    channel TEXT NOT NULL,
    status TEXT DEFAULT 'open',
    contact_id BLOB,
    assignee_id BLOB,
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_conversations_workspace ON conversations(workspace_id);
CREATE INDEX IF NOT EXISTS idx_conversations_status ON conversations(status);

CREATE TABLE IF NOT EXISTS messages (
    id BLOB PRIMARY KEY,
    conversation_id BLOB NOT NULL,
    content TEXT NOT NULL,
    direction TEXT NOT NULL,  -- 'inbound' | 'outbound'
    message_type TEXT DEFAULT 'text',
    metadata TEXT DEFAULT '{}',  -- JSON
    created_at TEXT NOT NULL,
    FOREIGN KEY (conversation_id) REFERENCES conversations(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_messages_conversation ON messages(conversation_id);
CREATE INDEX IF NOT EXISTS idx_messages_created ON messages(created_at);

CREATE TABLE IF NOT EXISTS contacts (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    metadata TEXT DEFAULT '{}',  -- JSON
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_contacts_workspace ON contacts(workspace_id);

CREATE TABLE IF NOT EXISTS chatbots (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    config TEXT DEFAULT '{}',  -- JSON
    status TEXT DEFAULT 'active',
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

-- ============================================
-- PRODUCTOS Y AFILIADOS
-- ============================================

CREATE TABLE IF NOT EXISTS products (
    id BLOB PRIMARY KEY,
    external_id TEXT UNIQUE,
    name TEXT NOT NULL,
    description TEXT,
    price REAL,
    currency TEXT DEFAULT 'MXN',
    commission_rate REAL,
    network TEXT,
    category TEXT,
    image_url TEXT,
    product_url TEXT,
    metadata TEXT DEFAULT '{}',  -- JSON
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_products_workspace ON products(workspace_id);
CREATE INDEX IF NOT EXISTS idx_products_external ON products(external_id);

CREATE TABLE IF NOT EXISTS affiliate_networks (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    slug TEXT UNIQUE NOT NULL,
    config TEXT DEFAULT '{}',  -- JSON
    status TEXT DEFAULT 'active',
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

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
    metadata TEXT DEFAULT '{}',  -- JSON
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

-- ============================================
-- VENTAS Y CRM
-- ============================================

CREATE TABLE IF NOT EXISTS leads (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    email TEXT,
    phone TEXT,
    company TEXT,
    status TEXT DEFAULT 'new',
    source TEXT,
    assigned_to BLOB,
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_leads_workspace ON leads(workspace_id);
CREATE INDEX IF NOT EXISTS idx_leads_status ON leads(status);
CREATE INDEX IF NOT EXISTS idx_leads_assigned ON leads(assigned_to);

CREATE TABLE IF NOT EXISTS campaigns (
    id BLOB PRIMARY KEY,
    name TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'draft',
    start_date TEXT,
    end_date TEXT,
    budget REAL,
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_campaigns_workspace ON campaigns(workspace_id);
CREATE INDEX IF NOT EXISTS idx_campaigns_status ON campaigns(status);

CREATE TABLE IF NOT EXISTS landing_pages (
    id BLOB PRIMARY KEY,
    campaign_id BLOB,
    slug TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    content TEXT DEFAULT '{}',  -- JSON
    status TEXT DEFAULT 'draft',
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE SET NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

CREATE INDEX IF NOT EXISTS idx_landing_pages_campaign ON landing_pages(campaign_id);
CREATE INDEX IF NOT EXISTS idx_landing_pages_workspace ON landing_pages(workspace_id);

CREATE TABLE IF NOT EXISTS funnels (
    id BLOB PRIMARY KEY,
    campaign_id BLOB,
    name TEXT NOT NULL,
    steps TEXT DEFAULT '[]',  -- JSON array
    workspace_id BLOB NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    FOREIGN KEY (campaign_id) REFERENCES campaigns(id) ON DELETE SET NULL,
    FOREIGN KEY (workspace_id) REFERENCES workspaces(id) ON DELETE CASCADE
);

-- ============================================
-- APROBACIONES
-- ============================================

CREATE TABLE IF NOT EXISTS approvals (
    id BLOB PRIMARY KEY,
    title TEXT NOT NULL,
    description TEXT,
    status TEXT DEFAULT 'pending',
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
-- FUNCIÓN AUXILIAR PARA UUIDs
-- ============================================

-- D1 no tiene UUID nativo, almacenamos como BLOB (16 bytes)
-- Función para generar UUID v4 en SQL:
-- INSERT INTO users (id, ...) VALUES (randomblob(16), ...);

-- Para convertir BLOB a string legible:
-- hex(id) -> 'xxxxxxxx-xxxx-xxxx-xxxx-xxxxxxxxxxxx'

-- Trigger para updated_at automático (D1 no soporta triggers complejos,
-- manejar en aplicación: UPDATE ... SET updated_at = datetime('now'))

-- ============================================
-- DATOS DE EJEMPLO (OPCIONAL)
-- ============================================

-- Usuario demo (para modo invitado)
-- INSERT OR IGNORE INTO users (id, email, hashed_password, full_name, role, status, email_verified, created_at, updated_at)
-- VALUES (randomblob(16), 'demo@nexus.local', 'pbkdf2_sha256$100000$...', 'Usuario Demo', 'viewer', 'active', 1, datetime('now'), datetime('now'));

-- ============================================
-- FIN DEL ESQUEMA
-- ============================================