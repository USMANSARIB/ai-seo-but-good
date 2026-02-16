# 🚀 V8 Implementation Plan
**ModelScope AI - Production-Grade Upgrade**

---

## 📋 **Executive Summary**

**Goal**: Transform from MVP demo → Production-ready SaaS platform
**Timeline**: 6 weeks (Phase 1-2), 14 weeks total
**Success Criteria**: 
- Extraction accuracy >85%
- System handles 50+ concurrent users
- Causal Overlay fully functional
- Ready for 20 beta customers

---

## 🎯 **Phase 1: Data Quality Foundation** (Weeks 1-4)

### **Feature 1.1: ML-Based Extraction Engine** ⭐⭐⭐⭐⭐
**Priority**: CRITICAL
**Effort**: 3 weeks
**Files to Create/Modify**:
- `backend/app/services/extraction_engine_v2.py` (new)
- `backend/app/services/sentiment_analyzer.py` (new)
- `backend/requirements.txt` (add spaCy, transformers)

**Acceptance Criteria**:
- [ ] spaCy NER detects brands with 90%+ accuracy
- [ ] DistilBERT sentiment returns continuous score (0-1)
- [ ] Comparative framing detection ("X is good but Y is better")
- [ ] LLM self-verification layer flags uncertain extractions
- [ ] Confidence score per extraction
- [ ] Backward compatible with existing extraction API

**Implementation Steps**:
1. Install dependencies (spaCy, transformers, torch)
2. Build NER pipeline with custom brand entity recognition
3. Fine-tune DistilBERT on product review sentiment dataset
4. Create zero-shot classifier for recommendation strength
5. Build LLM verification layer (DeepSeek R1)
6. Create hybrid extraction orchestrator
7. Add A/B testing framework (old vs new extraction)
8. Migrate existing scans to new format

---

### **Feature 1.2: Probabilistic SoM Calculator** ⭐⭐⭐⭐
**Priority**: HIGH
**Effort**: 1 week
**Files to Create/Modify**:
- `backend/app/services/som_calculator_v2.py` (new)
- `backend/app/models.py` (add rolling average fields)

**Acceptance Criteria**:
- [ ] Rolling average over last 10 scans
- [ ] Confidence interval calculation (±X%)
- [ ] Stability score (0-100)
- [ ] Competitive Pressure Index (CPI)
- [ ] Exponential decay weighting (1/log(rank+1))
- [ ] Variance tracking per model
- [ ] Dashboard displays confidence intervals

**Implementation Steps**:
1. Add `som_history` JSON field to `SoMSnapshot` model
2. Implement rolling window calculation
3. Add statistical functions (mean, std dev, confidence interval)
4. Implement exponential decay weighting
5. Create CPI calculation
6. Build stability score algorithm
7. Update dashboard API to return new metrics
8. Update frontend charts to show confidence bands

---

## 🛠️ **Phase 2: Infrastructure Resilience** (Weeks 5-8)

### **Feature 2.1: Selector Abstraction Layer** ⭐⭐⭐⭐
**Priority**: CRITICAL
**Effort**: 1 week
**Files to Create/Modify**:
- `backend/app/automation/selectors.json` (new)
- `backend/app/automation/selector_manager.py` (new)
- `backend/app/automation/model_adapters.py` (refactor)

**Acceptance Criteria**:
- [ ] All CSS selectors externalized to JSON
- [ ] Version tracking per model
- [ ] Fallback selector chains
- [ ] Automatic selector validation on startup
- [ ] Admin UI to update selectors without code deploy
- [ ] Selector health monitoring

**Implementation Steps**:
1. Extract all hardcoded selectors to `selectors.json`
2. Create versioned selector schema
3. Build `SelectorManager` class with fallback logic
4. Refactor model adapters to use SelectorManager
5. Add selector validation tests
6. Create admin endpoint for selector updates
7. Add monitoring/alerting for selector failures

---

### **Feature 2.2: DOM Backup & Fallback Extraction** ⭐⭐⭐
**Priority**: HIGH
**Effort**: 1 week
**Files to Create/Modify**:
- `backend/app/automation/dom_backup.py` (new)
- `backend/app/services/ocr_fallback.py` (new)
- `backend/app/models.py` (add backup fields)

**Acceptance Criteria**:
- [ ] HTML snapshot stored per scan result
- [ ] Screenshot captured on extraction failure
- [ ] OCR fallback using Tesseract/EasyOCR
- [ ] Offline reprocessing capability
- [ ] Backup retention policy (30 days)

**Implementation Steps**:
1. Add `html_snapshot` and `screenshot_path` to `ScanResult`
2. Capture DOM on every successful response
3. Integrate Tesseract OCR
4. Build fallback extraction pipeline
5. Create reprocessing job queue
6. Add cleanup cron for old backups

---

### **Feature 2.3: Scalability Migration** ⭐⭐⭐⭐⭐
**Priority**: CRITICAL (BLOCKER)
**Effort**: 2 weeks
**Files to Create/Modify**:
- `backend/app/worker.py` (new - Celery worker)
- `backend/app/tasks.py` (new - async tasks)
- `docker-compose.yml` (add Redis, Postgres)
- `backend/alembic/` (migration scripts)

**Acceptance Criteria**:
- [ ] Redis queue operational
- [ ] Celery workers processing scans
- [ ] Postgres migration complete
- [ ] Connection pooling configured
- [ ] Browser instance pooling (max 10 concurrent)
- [ ] Graceful worker shutdown
- [ ] Task retry logic
- [ ] Dead letter queue for failed tasks

**Implementation Steps**:
1. Set up Redis container
2. Configure Celery with Redis backend
3. Create async scan task
4. Migrate SQLite → Postgres (Alembic)
5. Add connection pooling (SQLAlchemy)
6. Implement browser pool manager
7. Add worker health checks
8. Configure task monitoring (Flower)
9. Load test with 50 concurrent scans

---

## 🧠 **Phase 3: Moat Building** (Weeks 9-14)

### **Feature 3.1: Content Intelligence Pipeline** ⭐⭐⭐⭐⭐
**Priority**: MOAT-CRITICAL
**Effort**: 3 weeks
**Files to Create/Modify**:
- `backend/app/services/content_scraper.py` (new)
- `backend/app/services/html_analyzer.py` (new)
- `backend/app/services/overlay/content_intelligence.py` (new)

**Acceptance Criteria**:
- [ ] Citation URL scraper (respects robots.txt)
- [ ] HTML parser extracts structural metrics
- [ ] Metrics: table count, list density, schema count, FAQ presence
- [ ] Numeric density calculation
- [ ] Heading hierarchy depth analysis
- [ ] Temporal marker detection
- [ ] Procedural content detection
- [ ] Metrics stored in `citation_contents` table

**Implementation Steps**:
1. Build async scraper with rate limiting
2. Implement HTML parsing (BeautifulSoup/lxml)
3. Create metric extraction functions
4. Build content analyzer service
5. Integrate with scan pipeline
6. Add caching layer (Redis)
7. Create content refresh job (weekly)

---

### **Feature 3.2: Competitor Delta Engine** ⭐⭐⭐⭐⭐
**Priority**: MOAT-CRITICAL
**Effort**: 2 weeks
**Files to Create/Modify**:
- `backend/app/services/overlay/delta_engine.py` (new)
- `frontend/components/analysis/DeltaView.tsx` (new)

**Acceptance Criteria**:
- [ ] Per-metric delta calculation (competitor - you)
- [ ] Ranking by impact (3x, 2.1x multipliers)
- [ ] Actionable recommendations
- [ ] Visual delta charts in frontend
- [ ] Export to engineering tickets (Jira/Linear integration)

**Implementation Steps**:
1. Build delta calculation engine
2. Create impact scoring algorithm
3. Generate actionable recommendations
4. Build frontend delta visualization
5. Add export functionality
6. Create recommendation templates

---

### **Feature 3.3: AI Response Alignment Score** ⭐⭐⭐⭐⭐
**Priority**: MOAT-CRITICAL
**Effort**: 1 week
**Files to Create/Modify**:
- `backend/app/services/overlay/alignment_scorer.py` (new)

**Acceptance Criteria**:
- [ ] Phrase extraction from AI responses
- [ ] Fuzzy matching with competitor content
- [ ] Alignment score per competitor
- [ ] Bias driver identification
- [ ] "Why you lost" narrative generation

**Implementation Steps**:
1. Extract key phrases from AI responses (TF-IDF)
2. Build fuzzy matcher (RapidFuzz)
3. Calculate alignment scores
4. Identify structural bias drivers
5. Generate narrative explanations
6. Integrate with OverlayView component

---

## 📊 **Phase 4: Authority & Scale** (Weeks 15-24)

### **Feature 4.1: Industry Benchmark Dataset** ⭐⭐⭐⭐
**Priority**: STRATEGIC
**Effort**: Ongoing (2-3 months)

**Acceptance Criteria**:
- [ ] Anonymized SoM aggregation per industry
- [ ] Volatility index calculation
- [ ] Persona bias trend analysis
- [ ] Public benchmark API
- [ ] "State of AI Visibility 2026" report

---

### **Feature 4.2: Multi-Channel Attribution** ⭐⭐⭐
**Priority**: MEDIUM
**Effort**: 2 weeks

**Acceptance Criteria**:
- [ ] Multi-variate regression model
- [ ] Attribution confidence score
- [ ] GA4 + CRM integration (real, not mocked)
- [ ] Granger causality test

---

### **Feature 4.3: Persona Drift Engine** ⭐⭐⭐
**Priority**: MEDIUM
**Effort**: 3 weeks

**Acceptance Criteria**:
- [ ] Prompt effectiveness tracking
- [ ] Auto-evolving persona templates
- [ ] Intent coverage matrix (TOFU/BOFU)
- [ ] A/B testing framework for prompts

---

## 🎯 **Success Metrics**

### **Phase 1 Complete**:
- Extraction accuracy: >85%
- SoM confidence intervals displayed
- Data quality defensible for sales

### **Phase 2 Complete**:
- System handles 50 concurrent scans
- Zero downtime from UI changes
- Worker pool operational

### **Phase 3 Complete**:
- Causal Overlay fully functional
- Competitor delta analysis live
- "Why you lost" narratives generated

### **Phase 4 Complete**:
- Industry benchmark published
- Category authority established
- 20+ beta customers onboarded

---

## 🚀 **Getting Started**

**Next Step**: Feature 1.1 - ML-Based Extraction Engine

**Command**:
```bash
# Create feature branch
git checkout -b feature/ml-extraction-engine

# Install dependencies
pip install spacy transformers torch
python -m spacy download en_core_web_sm

# Run tests
pytest backend/tests/test_extraction_v2.py
```

---

**Ready to build?** Let's start with Feature 1.1. 🔥
