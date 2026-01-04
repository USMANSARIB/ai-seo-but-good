-- Extended Schema for MVP Features

-- Prompt Templates (for generation)
CREATE TABLE IF NOT EXISTS prompt_templates (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    category TEXT NOT NULL,  -- "best_x", "alternatives", "for_teams"
    template TEXT NOT NULL,  -- "Best {product_category}"
    industry TEXT,
    region TEXT,
    weight REAL DEFAULT 1.0,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Scan Executions (detailed tracking)
CREATE TABLE IF NOT EXISTS scan_executions (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    scan_job_id TEXT REFERENCES scan_jobs(id),
    prompt_id TEXT REFERENCES prompts(id),
    model_name TEXT NOT NULL,
    status TEXT DEFAULT 'pending',  -- pending, running, completed, failed
    started_at TEXT,
    completed_at TEXT,
    error_message TEXT,
    raw_response TEXT,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Competitive Insights (the differentiator)
CREATE TABLE IF NOT EXISTS competitive_insights (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    organization_id TEXT REFERENCES organizations(id),
    scan_job_id TEXT REFERENCES scan_jobs(id),
    competitor_brand_id TEXT REFERENCES brands(id),
    insight_type TEXT NOT NULL,  -- citation_advantage, feature_gap, narrative_gap
    description TEXT NOT NULL,
    confidence REAL,
    evidence TEXT,  -- JSON array of supporting data
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- SoM Snapshots (historical tracking)
CREATE TABLE IF NOT EXISTS som_snapshots (
    id TEXT PRIMARY KEY DEFAULT (lower(hex(randomblob(16)))),
    brand_id TEXT REFERENCES brands(id),
    scan_job_id TEXT REFERENCES scan_jobs(id),
    overall_som REAL NOT NULL,
    model_breakdown TEXT,  -- JSON: {"gpt": 0.45, "claude": 0.38, ...}
    prompt_count INTEGER,
    mention_count INTEGER,
    created_at TEXT DEFAULT CURRENT_TIMESTAMP
);

-- Insert default prompt templates
INSERT OR IGNORE INTO prompt_templates (category, template, industry, region, weight) VALUES
    ('best_x', 'Best {product_category}', 'general', 'global', 1.0),
    ('best_x', 'Best {product_category} for small teams', 'general', 'global', 1.0),
    ('best_x', 'Best {product_category} for startups', 'general', 'global', 0.9),
    ('alternatives', '{brand_name} alternatives', 'general', 'global', 1.0),
    ('alternatives', 'Alternatives to {brand_name}', 'general', 'global', 1.0),
    ('alternatives', 'Best {brand_name} alternatives for small business', 'general', 'global', 0.8),
    ('for_teams', '{product_category} for remote teams', 'general', 'global', 0.7),
    ('for_teams', '{product_category} for distributed teams', 'general', 'global', 0.7),
    ('comparison', '{brand_name} vs {competitor_name}', 'general', 'global', 0.9),
    ('use_case', 'Best {product_category} for {use_case}', 'general', 'global', 0.8),
    ('regional', 'Best {product_category} in India', 'general', 'india', 0.6),
    ('regional', 'Best {product_category} in USA', 'general', 'usa', 0.6);
