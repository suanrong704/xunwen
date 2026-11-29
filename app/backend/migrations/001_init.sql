CREATE TABLE tenants (
  id TEXT PRIMARY KEY,
  name TEXT,
  plan TEXT NOT NULL DEFAULT 'free',
  status TEXT NOT NULL DEFAULT 'active',
  created_at TEXT NOT NULL
);

CREATE TABLE users (
  id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL REFERENCES tenants(id),
  email TEXT NOT NULL UNIQUE,
  password_hash TEXT NOT NULL,
  role TEXT NOT NULL DEFAULT 'owner',
  created_at TEXT NOT NULL
);

CREATE TABLE workspaces (
  id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL REFERENCES tenants(id),
  name TEXT NOT NULL,
  scenario TEXT NOT NULL CHECK (scenario IN ('study', 'job', 'create')),
  style_json TEXT NOT NULL DEFAULT '{}',
  params_json TEXT NOT NULL DEFAULT '{}',
  created_at TEXT NOT NULL
);

CREATE TABLE documents (
  id TEXT PRIMARY KEY,
  workspace_id TEXT NOT NULL REFERENCES workspaces(id),
  filename TEXT NOT NULL,
  mime TEXT NOT NULL,
  size INTEGER NOT NULL,
  path TEXT NOT NULL,
  status TEXT NOT NULL CHECK (
    status IN ('pending', 'parsing', 'chunking', 'ready', 'failed')
  ),
  page_count INTEGER NOT NULL DEFAULT 0,
  err TEXT,
  created_at TEXT NOT NULL
);

CREATE TABLE jobs (
  id TEXT PRIMARY KEY,
  workspace_id TEXT NOT NULL REFERENCES workspaces(id),
  document_id TEXT NOT NULL REFERENCES documents(id),
  status TEXT NOT NULL CHECK (
    status IN ('pending', 'parsing', 'chunking', 'ready', 'failed')
  ),
  progress INTEGER NOT NULL DEFAULT 0,
  err TEXT,
  created_at TEXT NOT NULL,
  started_at TEXT,
  finished_at TEXT
);

CREATE TABLE chunks (
  id TEXT PRIMARY KEY,
  document_id TEXT NOT NULL REFERENCES documents(id),
  workspace_id TEXT NOT NULL REFERENCES workspaces(id),
  seq INTEGER NOT NULL,
  text TEXT NOT NULL,
  page_no INTEGER NOT NULL CHECK (page_no >= 1),
  section TEXT,
  char_start INTEGER NOT NULL,
  char_end INTEGER NOT NULL,
  tokens INTEGER NOT NULL,
  CHECK (char_end > char_start),
  CHECK (length(trim(text)) > 0)
);

CREATE VIRTUAL TABLE chunks_fts USING fts5(
  text_tokens,
  tokenize='unicode61'
);

CREATE TABLE messages (
  id TEXT PRIMARY KEY,
  workspace_id TEXT NOT NULL REFERENCES workspaces(id),
  user_id TEXT NOT NULL REFERENCES users(id),
  role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
  content TEXT NOT NULL,
  state TEXT CHECK (state IS NULL OR state IN ('kb', 'web', 'none')),
  created_at TEXT NOT NULL
);

CREATE TABLE citations (
  id TEXT PRIMARY KEY,
  message_id TEXT NOT NULL REFERENCES messages(id),
  chunk_id TEXT NOT NULL REFERENCES chunks(id),
  score REAL NOT NULL,
  page_no INTEGER NOT NULL CHECK (page_no >= 1),
  section TEXT,
  quote TEXT NOT NULL
);

CREATE TABLE web_sources (
  id TEXT PRIMARY KEY,
  message_id TEXT NOT NULL REFERENCES messages(id),
  ordinal INTEGER NOT NULL,
  title TEXT NOT NULL,
  url TEXT NOT NULL,
  quote TEXT,
  UNIQUE (message_id, ordinal)
);

CREATE TABLE summaries (
  id TEXT PRIMARY KEY,
  workspace_id TEXT NOT NULL REFERENCES workspaces(id),
  document_id TEXT NOT NULL REFERENCES documents(id),
  text TEXT,
  status TEXT NOT NULL CHECK (
    status IN ('pending', 'generating', 'ready', 'failed')
  ),
  edited INTEGER NOT NULL DEFAULT 0,
  err TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL
);

CREATE TABLE usage_events (
  id TEXT PRIMARY KEY,
  ts TEXT NOT NULL,
  tenant_id TEXT NOT NULL REFERENCES tenants(id),
  user_id TEXT REFERENCES users(id),
  workspace_id TEXT REFERENCES workspaces(id),
  action TEXT NOT NULL,
  units REAL NOT NULL,
  model_source TEXT,
  cost_est REAL
);

CREATE TABLE feature_flags (
  key TEXT PRIMARY KEY,
  plan_free INTEGER NOT NULL DEFAULT 1,
  plan_pro INTEGER NOT NULL DEFAULT 1,
  plan_ent INTEGER NOT NULL DEFAULT 1,
  enabled INTEGER NOT NULL DEFAULT 1
);

CREATE TABLE quotas (
  tenant_id TEXT PRIMARY KEY REFERENCES tenants(id),
  storage_bytes INTEGER NOT NULL,
  credits_daily INTEGER NOT NULL,
  seats INTEGER NOT NULL
);

CREATE TABLE provider_keys (
  id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL REFERENCES tenants(id),
  kind TEXT NOT NULL,
  base_url TEXT NOT NULL,
  key_enc TEXT NOT NULL,
  model TEXT NOT NULL,
  is_default INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE shares (
  id TEXT PRIMARY KEY,
  workspace_id TEXT NOT NULL REFERENCES workspaces(id),
  slug TEXT NOT NULL UNIQUE,
  expires_at TEXT NOT NULL,
  enabled INTEGER NOT NULL DEFAULT 1,
  created_at TEXT NOT NULL
);

CREATE TABLE api_tokens (
  id TEXT PRIMARY KEY,
  tenant_id TEXT NOT NULL REFERENCES tenants(id),
  workspace_id TEXT NOT NULL REFERENCES workspaces(id),
  name TEXT NOT NULL,
  hash TEXT NOT NULL UNIQUE,
  last_used TEXT,
  created_at TEXT NOT NULL
);

CREATE TABLE redemption_codes (
  code TEXT PRIMARY KEY,
  plan TEXT NOT NULL,
  credits INTEGER NOT NULL,
  days INTEGER NOT NULL,
  used_by TEXT REFERENCES users(id)
);

CREATE INDEX idx_workspaces_tenant ON workspaces(tenant_id);
CREATE INDEX idx_documents_workspace ON documents(workspace_id);
CREATE INDEX idx_jobs_document ON jobs(document_id);
CREATE UNIQUE INDEX idx_chunks_document_seq ON chunks(document_id, seq);
CREATE INDEX idx_messages_workspace_created ON messages(workspace_id, created_at);
CREATE INDEX idx_citations_message ON citations(message_id);
CREATE INDEX idx_web_sources_message ON web_sources(message_id);
CREATE INDEX idx_summaries_document ON summaries(document_id);
CREATE INDEX idx_shares_workspace ON shares(workspace_id);
CREATE INDEX idx_api_tokens_workspace ON api_tokens(workspace_id);
