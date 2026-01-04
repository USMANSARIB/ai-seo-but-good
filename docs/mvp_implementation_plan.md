# ModelScope AI - MVP Implementation Plan
**Date:** 2026-01-04
**Version:** FINALIZED MVP
**Method:** Playwright UI Automation (MVP-only, replaceable)

---

## ARCHITECTURE OVERVIEW

```
┌─────────────────────────────────────────────────────────────┐
│                        USER LAYER                            │
│  Landing Page → Onboarding → Dashboard → Insights           │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                     BUSINESS LOGIC                           │
│  Prompt Engine → Scan Orchestrator → Extraction → SoM       │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    AUTOMATION LAYER                          │
│         Playwright → AI Model UIs → Response Capture        │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                      DATA LAYER                              │
│    SQLite → Prompts → Scans → Mentions → SoM Snapshots      │
└─────────────────────────────────────────────────────────────┘
```

---

## IMPLEMENTATION PHASES

### Phase 1: Foundation (DONE ✅)
- [x] Next.js Frontend
- [x] FastAPI Backend
- [x] Basic Database Schema
- [x] Landing Page + Dashboard skeleton

### Phase 2: Prompt Intelligence Engine
**Goal:** Generate buyer-intent prompts for scanning

**Components:**
1. Prompt templates by industry
2. Permutation logic (simple)
3. Prompt versioning
4. Storage in DB

**Deliverables:**
- `backend/app/services/prompt_generator.py`
- API endpoint: `POST /prompts/generate`
- Tests: Unit tests for template expansion
- Docs: Prompt strategy document

**Acceptance:**
- Generate 50-200 prompts per brand
- Support "Best X", "X alternatives", "X for small teams"
- Store with metadata (industry, region, weight)

---

### Phase 3: Playwright Observation Layer
**Goal:** Automate queries to AI model UIs

**Components:**
1. Playwright session manager
2. Model adapters (GPT, Gemini, Claude)
3. Response capture logic
4. Human-paced rate limiting

**Deliverables:**
- `backend/app/automation/playwright_manager.py`
- `backend/app/automation/models/gpt.py`
- `backend/app/automation/models/gemini.py`
- `backend/app/automation/models/claude.py`
- Tests: Mock browser tests
- Docs: Automation guardrails

**Acceptance:**
- Successfully query each model
- Capture full visible response
- Respect rate limits (no bans)
- Handle errors gracefully

---

### Phase 4: Extraction Engine
**Goal:** Transform raw text → structured brand mentions

**Components:**
1. Brand name detector
2. Ranking extractor
3. Citation parser
4. Strength scorer

**Deliverables:**
- `backend/app/services/extractor.py`
- API endpoint: `POST /extract/analyze`
- Tests: Unit tests with sample responses
- Docs: Extraction logic rules

**Acceptance:**
- Extract brand names with 90%+ accuracy
- Detect rank order
- Score recommendation strength
- Identify citations

---

### Phase 5: SoM Calculator
**Goal:** Compute Share of Model metrics

**Components:**
1. Aggregation logic
2. Per-model breakdown
3. Snapshot storage

**Deliverables:**
- `backend/app/services/som_calculator.py`
- API endpoint: `GET /som/stats`
- Tests: Unit tests for calculations
- Docs: SoM methodology

**Acceptance:**
- Calculate overall SoM %
- Break down by model
- Store historical snapshots

---

### Phase 6: Competitive Reasoning Engine
**Goal:** Explain why competitors win (THE DIFFERENTIATOR)

**Components:**
1. Win/loss analyzer
2. Citation frequency counter
3. Narrative pattern detector
4. Insight generator

**Deliverables:**
- `backend/app/services/competitive_reasoning.py`
- API endpoint: `GET /insights/competitive`
- Tests: Unit tests with mock data
- Docs: Reasoning algorithm

**Acceptance:**
- Identify why competitor wins
- Show what AI cites for them
- Surface missing narratives
- Human-readable output

---

### Phase 7: Enhanced Dashboard
**Goal:** Executive-grade visualization

**Components:**
1. SoM overview cards
2. Model breakdown chart
3. Competitor comparison table
4. Competitive insights panel
5. Prompt coverage view

**Deliverables:**
- `frontend/app/dashboard/insights/page.tsx`
- `frontend/components/dashboard/SoMOverview.tsx`
- `frontend/components/dashboard/CompetitiveInsights.tsx`
- Tests: Playwright e2e tests
- Docs: Dashboard user guide

**Acceptance:**
- Clear SoM visualization
- "Why we lose" insight visible
- Competitor comparison clear
- Real data flows through

---

### Phase 8: Scan Orchestration
**Goal:** End-to-end scan workflow

**Components:**
1. Queue manager
2. Progress tracking
3. Error handling
4. Notification system

**Deliverables:**
- `backend/app/services/scan_orchestrator.py`
- API endpoints: `POST /scan/start`, `GET /scan/status`
- Tests: Integration tests
- Docs: Scan workflow guide

**Acceptance:**
- Sequential prompt execution
- Progress updates
- Graceful error recovery
- Scan completion notification

---

## DATABASE SCHEMA ENHANCEMENTS

### New Tables Needed:
```sql
-- Prompt templates
CREATE TABLE prompt_templates (
    id UUID PRIMARY KEY,
    category VARCHAR(100),  -- "Best X", "Alternatives", etc.
    template TEXT,
    industry VARCHAR(100),
    created_at TIMESTAMP
);

-- Scan execution log
CREATE TABLE scan_executions (
    id UUID PRIMARY KEY,
    scan_job_id UUID REFERENCES scan_jobs(id),
    prompt_id UUID REFERENCES prompts(id),
    model_name VARCHAR(50),
    status VARCHAR(50),  -- pending, running, completed, failed
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT
);

-- Competitive insights
CREATE TABLE competitive_insights (
    id UUID PRIMARY KEY,
    organization_id UUID REFERENCES organizations(id),
    competitor_brand_id UUID REFERENCES brands(id),
    insight_type VARCHAR(100),  -- citation_advantage, feature_gap, etc.
    description TEXT,
    confidence FLOAT,
    created_at TIMESTAMP
);

-- SoM snapshots
CREATE TABLE som_snapshots (
    id UUID PRIMARY KEY,
    brand_id UUID REFERENCES brands(id),
    scan_job_id UUID REFERENCES scan_jobs(id),
    overall_som FLOAT,
    model_breakdown JSONB,
    created_at TIMESTAMP
);
```

---

## TECHNICAL CONSTRAINTS (MVP)

### Rate Limiting
- Max 1 query per 5 seconds per model
- Max 50 prompts per scan
- Max 1 concurrent scan per org

### Session Management
- Single browser session per model
- Logout after scan completion
- Credential rotation support

### Error Handling
- Retry logic: 3 attempts with exponential backoff
- Failure threshold: 10% max failures per scan
- Manual intervention queue for stuck scans

---

## SECURITY & COMPLIANCE

### Data Handling
- No AI response storage beyond 30 days
- Encrypted credential storage
- Audit logs for all scans

### Terms of Service Compliance
- Human-paced automation only
- Respect robots.txt equivalent
- No data resale
- Observational use only

---

## SUCCESS METRICS

### Technical
- [ ] 50-200 prompts generated per brand
- [ ] 90%+ extraction accuracy
- [ ] <10% scan failure rate
- [ ] 1-3 hour scan completion time

### Business
- [ ] SoM calculation working
- [ ] Competitive insights generating
- [ ] Dashboard rendering real data
- [ ] Demo-ready in 48 hours

---

## NEXT ACTIONS

**Immediate (Today):**
1. Implement Prompt Generator
2. Add Playwright automation for 1 model (GPT)
3. Build extraction engine
4. Test end-to-end flow

**Tomorrow:**
1. Add remaining models (Gemini, Claude)
2. Build competitive reasoning
3. Enhance dashboard
4. Full integration test

**Day 3:**
1. Polish UI/UX
2. Add error handling
3. Write documentation
4. Prepare demo

---

## RISK MITIGATION

| Risk | Mitigation |
|------|------------|
| Model UI changes | Adapter pattern, easy to update |
| Account bans | Rate limiting, human pacing, credential rotation |
| Extraction errors | Manual review queue, confidence scores |
| Slow scans | Background processing, progress updates |
| API migration | Clean separation between automation and logic |

---

## MIGRATION PATH (Post-MVP)

When official APIs become available:
1. Replace `playwright_manager.py` with `api_client.py`
2. Keep extraction, SoM, reasoning layers unchanged
3. Delete browser automation code
4. Zero business logic changes

**This is why the separation is critical.**
