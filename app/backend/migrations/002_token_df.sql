CREATE TABLE token_df (
  workspace_id TEXT NOT NULL REFERENCES workspaces(id),
  token TEXT NOT NULL,
  df INTEGER NOT NULL CHECK (df >= 0),
  updated_at TEXT NOT NULL,
  PRIMARY KEY (workspace_id, token)
);

CREATE INDEX idx_token_df_workspace_df ON token_df(workspace_id, df);
