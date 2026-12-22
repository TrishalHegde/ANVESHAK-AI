-- ANVESHAK AI — Supabase PostgreSQL Schema
-- Optional: SQLAlchemy creates these automatically on backend startup,
-- or you can run this script directly in the Supabase SQL Editor.

CREATE TABLE IF NOT EXISTS investigations (
    id VARCHAR(36) PRIMARY KEY,
    original_message TEXT NOT NULL,
    detected_language VARCHAR(16),
    report_language VARCHAR(16) NOT NULL DEFAULT 'en',
    overall_verdict VARCHAR(32),
    summary TEXT,
    status VARCHAR(32) NOT NULL DEFAULT 'processing',
    created_at TIMESTAMPTZ NOT NULL DEFAULT NOW(),
    recommendation TEXT,
    interpretation JSONB,
    model_name VARCHAR(128),
    prompt_version VARCHAR(32),
    error_message TEXT,
    current_stage VARCHAR(64)
);

CREATE TABLE IF NOT EXISTS statements (
    id VARCHAR(36) PRIMARY KEY,
    investigation_id VARCHAR(36) NOT NULL REFERENCES investigations(id) ON DELETE CASCADE,
    statement_code VARCHAR(16),
    statement_text TEXT NOT NULL,
    statement_type VARCHAR(32) NOT NULL,
    attributed_entity VARCHAR(256),
    attribution_status VARCHAR(32),
    verdict VARCHAR(32),
    explanation TEXT,
    evidence_status VARCHAR(64)
);

CREATE INDEX IF NOT EXISTS idx_statements_investigation_id ON statements(investigation_id);

CREATE TABLE IF NOT EXISTS evidence (
    id VARCHAR(36) PRIMARY KEY,
    statement_id VARCHAR(36) NOT NULL REFERENCES statements(id) ON DELETE CASCADE,
    source_title VARCHAR(512) NOT NULL,
    source_url TEXT NOT NULL,
    publisher VARCHAR(256),
    publication_date VARCHAR(64),
    relevant_excerpt TEXT,
    evidence_direction VARCHAR(32) NOT NULL DEFAULT 'contextual',
    source_type VARCHAR(64) NOT NULL DEFAULT 'news'
);

CREATE INDEX IF NOT EXISTS idx_evidence_statement_id ON evidence(statement_id);

CREATE TABLE IF NOT EXISTS linguistic_analysis (
    id VARCHAR(36) PRIMARY KEY,
    investigation_id VARCHAR(36) NOT NULL UNIQUE REFERENCES investigations(id) ON DELETE CASCADE,
    critical_phrases JSONB,
    emotion_analysis JSONB,
    behavioural_patterns JSONB
);

CREATE INDEX IF NOT EXISTS idx_linguistic_analysis_investigation_id ON linguistic_analysis(investigation_id);
