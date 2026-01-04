-- ModelScope AI Database Schema (PostgreSQL)

-- Enable UUID extension
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Organizations (Tenants)
CREATE TABLE organizations (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    plan_tier VARCHAR(50) DEFAULT 'starter', -- starter, growth, pro, enterprise
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Users
CREATE TABLE users (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID REFERENCES organizations(id),
    email VARCHAR(255) UNIQUE NOT NULL,
    full_name VARCHAR(255),
    role VARCHAR(50) DEFAULT 'member', -- admin, member, viewer
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Brands (The entity being tracked)
CREATE TABLE brands (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID REFERENCES organizations(id),
    name VARCHAR(255) NOT NULL,
    domain VARCHAR(255),
    industry VARCHAR(100),
    is_competitor BOOLEAN DEFAULT FALSE, -- If true, this is a competitor tracked by the org
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Prompts (The questions asked to AI models)
CREATE TABLE prompts (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID REFERENCES organizations(id),
    query_text TEXT NOT NULL,
    industry VARCHAR(100), -- Tagging for categorization
    persona VARCHAR(100), -- e.g., "CTO", "Marketing Manager"
    funnel_stage VARCHAR(50), -- e.g., "Discovery", "Comparison", "Decision"
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Scan Jobs (A batch of scans)
CREATE TABLE scan_jobs (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    organization_id UUID REFERENCES organizations(id),
    status VARCHAR(50) DEFAULT 'pending', -- pending, running, completed, failed
    started_at TIMESTAMP WITH TIME ZONE,
    completed_at TIMESTAMP WITH TIME ZONE,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Scan Results (Raw output from a single model for a single prompt)
CREATE TABLE scan_results (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    scan_job_id UUID REFERENCES scan_jobs(id),
    prompt_id UUID REFERENCES prompts(id),
    model_name VARCHAR(50) NOT NULL, -- e.g., 'gpt-4', 'claude-3-opus'
    model_provider VARCHAR(50) NOT NULL, -- e.g., 'openai', 'anthropic'
    region VARCHAR(50), -- e.g., 'us-east', 'eu-west', 'in'
    raw_response TEXT, -- The full JSON or text response
    status VARCHAR(50) DEFAULT 'success',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Mentions/Rankings (Extracted data from the scan result)
CREATE TABLE mentions (
    id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    scan_result_id UUID REFERENCES scan_results(id),
    brand_id UUID REFERENCES brands(id), -- Nullable if it's an unknown brand
    extracted_name VARCHAR(255), -- The name as it appeared in the text
    rank_position INTEGER, -- 1st, 2nd, etc. (Null if not ranked list)
    mention_type VARCHAR(50), -- 'primary_recommendation', 'list_item', 'passing_mention'
    sentiment_score FLOAT, -- -1.0 to 1.0
    context_snippet TEXT, -- The surrounding text
    created_at TIMESTAMP WITH TIME ZONE DEFAULT CURRENT_TIMESTAMP
);

-- Aggregated Stats (Optional, for performance, could be views)
-- CREATE VIEW share_of_model_daily AS ...
