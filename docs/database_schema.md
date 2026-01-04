# Database Schema Documentation
**Project:** ModelScope AI
**Date:** 2026-01-04

## Overview
The database is designed for PostgreSQL. It centers around `Organizations` (Tenants) tracking `Brands` and `Competitors` via `Prompts` sent to `ScanJobs`.

## Tables

### 1. `organizations`
- **Purpose**: Multi-tenancy root.
- **Key Columns**: `id` (UUID), `plan_tier`.

### 2. `users`
- **Purpose**: Auth and access.
- **Key Columns**: `email`, `role`, `organization_id`.

### 3. `brands`
- **Purpose**: The entity being analyzed.
- **Key Columns**: `domain`, `is_competitor` (boolean).
- **Note**: A "Competitor" is just a brand with `is_competitor=true` linked to the same org.

### 4. `prompts`
- **Purpose**: The input queries for the LLMs.
- **Key Columns**: `query_text`, `industry`, `persona`, `funnel_stage`.

### 5. `scan_jobs`
- **Purpose**: Orchestration unit. A job runs multiple prompts across multiple models.
- **Key Columns**: `status` (pending/running/completed).

### 6. `scan_results`
- **Purpose**: The raw output. ONE row per Prompt x Model execution.
- **Key Columns**: `raw_response`, `model_name`, `region`.
- **Note**: This stores the valuable raw text for parsing.

### 7. `mentions`
- **Purpose**: Structured data extracted from `scan_results`.
- **Key Columns**: `rank_position`, `mention_type`, `sentiment_score`.
- **Logic**: If an LLM lists 5 tools, there are 5 `mentions` rows linked to one `scan_result`.

## Relationships
- `Organization` -> 1:N -> `Brands`
- `Organization` -> 1:N -> `Prompts`
- `ScanJob` -> 1:N -> `ScanResults` -> 1:N -> `Mentions`
