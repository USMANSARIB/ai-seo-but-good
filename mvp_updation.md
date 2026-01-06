# ModelScope AI - MVP Gap Analysis
## Date: 2026-01-06

This document compares the **current implementation** against the **2026 market requirements**.

---

## Feature Comparison Matrix

| Feature | Required | Current Status | Gap | Priority |
|---------|----------|----------------|-----|----------|
| **1. Smart Question Library** | Golden Prompts with variations | ✅ DONE | Minor | - |
| **2. Real-User Simulation** | Playwright browser automation | ✅ DONE | Minor | - |
| **3. Share of Model Scorecard** | SoM % with weighted ranking | ✅ DONE | None | - |
| **4. Competitive Reasoning** | "Why" engine | ✅ DONE | Minor | - |
| **5. Fix-It Checklist** | Prioritized action items | ⚠️ PARTIAL | Medium | HIGH |
| **6. Knowledge Patching** | Truth correction system | ❌ MISSING | Full | MEDIUM |
| **7. Revenue Attribution** | GA4 integration | ❌ MISSING | Full | LOW |

---

## Detailed Analysis

### 1. Smart Question Library (Prompt Intelligence) ✅ DONE

**Required:**
- Pre-built library of "Golden Prompts"
- High-intent buyer questions
- Industry/region variations

**Current Implementation:**
- `backend/app/services/prompt_generator.py` - PromptGenerator class
- 8 default templates covering: best_x, alternatives, comparison, for_teams
- Supports industry and region permutations
- Weight-based prioritization (0.0-1.0)
- Persists to database via `/prompts/generate` API

**Gap:** 
- Templates are minimal (8 total). Market requires "thousands of variations" but architecture supports it.
- Citation-aware prompting has been added (today's fix).

**Status: 90% Complete** - Need to expand template library.

---

### 2. Real-User Simulation (Playwright Layer) ✅ DONE

**Required:**
- Browser-based, human-like interaction
- Captures ground truth including citations, links, formatting

**Current Implementation:**
- `backend/app/automation/session_manager.py` - SessionManager with persistent login
- `backend/app/automation/model_adapters.py` - ChatGPT, Gemini, Perplexity adapters
- `backend/app/automation/scan_orchestrator.py` - Orchestrates multi-model scanning
- Human behavior simulation: random delays, typing speed, mouse jitter
- Pop-up handling (added today)

**Gap:**
- Only 3 models supported (ChatGPT, Gemini, Perplexity). Claude is mentioned in requirements but not implemented.

**Status: 85% Complete** - Add Claude adapter.

---

### 3. Share of Model Scorecard ✅ DONE

**Required:**
- Single percentage score
- Cross-platform aggregation
- Weighted recommendations (#1 > footnote)

**Current Implementation:**
- `backend/app/services/som_calculator.py` - SoMCalculator class
- Weighted scoring: first_position_multiplier=3.0, recommendation_bonus=0.5
- Model breakdown stored per brand
- `SoMSnapshot` table for historical tracking
- Dashboard displays SoM with competitor rankings

**Gap:** None identified.

**Status: 100% Complete**

---

### 4. Competitive Reasoning ("Why" Engine) ✅ DONE

**Required:**
- Explains WHY competitors win
- Identifies narrative gaps
- Feature association analysis

**Current Implementation:**
- `backend/app/services/competitive_reasoning.py` - CompetitiveReasoningEngine
- Citation pattern analysis
- Feature gap detection (pricing, ease_of_use, integration, etc.)
- Narrative gap identification
- Actionable suggestions per insight

**Gap:**
- Citations now extracted (today's fix) but categorization could be deeper.

**Status: 90% Complete**

---

### 5. Fix-It Checklist (Action Center) ⚠️ PARTIAL

**Required:**
- Prioritized to-do list
- Specific pages to update
- Technical settings (`llms.txt`)
- Content recommendations

**Current Implementation:**
- `CompetitiveInsight` model has `action_suggestion` field
- Dashboard "Why We Lose" tab shows action items per insight
- Basic guidance like "Create more linkable content"

**Gap:**
- No dedicated "Action Center" page in frontend
- No `llms.txt` analysis or generation
- No specific page-level recommendations
- No priority ordering by impact

**Status: 40% Complete**

**Required Work:**
1. Create `/action-center` page in frontend
2. Add `llms.txt` parser and generator
3. Rank actions by estimated impact
4. Link actions to specific pages on customer's site

---

### 6. Knowledge Patching (Truth Correction) ❌ MISSING

**Required:**
- Detect AI hallucinations about your brand
- Identify external databases AI reads (Wikidata, Wikipedia, etc.)
- Guide user to update authoritative sources

**Current Implementation:**
- `CitationContent` table exists (for caching)
- `OverlayAnalysis` table exists (for causal analysis)
- No active hallucination detection
- No Wikidata/Wikipedia integration

**Gap:** Full feature missing.

**Status: 10% Complete** (Schema only)

**Required Work:**
1. Hallucination detector - Compare AI claims vs. brand's own site
2. Source tracer - Identify which external sources AI references
3. Patch advisor - Generate instructions for Wikidata/Wikipedia edits
4. Knowledge asset manager - Track what claims are "patched"

---

### 7. Revenue Attribution Dashboard ❌ MISSING

**Required:**
- GA4 integration
- Track AI-driven visits
- Attribute leads to AI recommendations

**Current Implementation:**
- None

**Gap:** Full feature missing.

**Status: 0% Complete**

**Required Work:**
1. GA4 API integration (OAuth flow)
2. UTM parameter tracking for AI sources
3. Lead source identification logic
4. Revenue/conversion funnel visualization
5. "AI Influence" metric calculation

---

## Summary Scorecard

| Category | Score |
|----------|-------|
| Core Observation (Prompts → Scan → Extract) | **95%** |
| Core Intelligence (SoM → Insights) | **95%** |
| Action Enablement (Fix-It Checklist) | **40%** |
| Knowledge Correction (Patching) | **10%** |
| Business Impact (Revenue Attribution) | **0%** |

### Overall MVP Readiness: **~60%**

---

## Recommended Next Steps (Priority Order)

### Phase 1: Immediate (This Week)
1. ✅ Citation extraction (DONE - today)
2. ✅ Pop-up handling (DONE - today)
3. [ ] Expand prompt template library (50+ templates)
4. [ ] Add Claude adapter to model_adapters.py

### Phase 2: Short-Term (Next 2 Weeks)
5. [ ] Build Action Center page in frontend
6. [ ] Implement `llms.txt` analyzer and generator
7. [ ] Add priority scoring to insights

### Phase 3: Medium-Term (Next Month)
8. [ ] Hallucination detection engine
9. [ ] Wikidata/Wikipedia integration for Knowledge Patching
10. [ ] Basic GA4 integration for attribution

### Phase 4: Future
11. [ ] Full revenue attribution dashboard
12. [ ] Multi-tenant support
13. [ ] API for external integrations

---

## Technical Debt Notes
- Frontend components are well-structured and ready for extension
- Backend data pipeline is solid (Prompt → Scan → Extract → SoM → Insights)
- Database schema supports most future features (OverlayAnalysis, CitationContent)
- Test coverage is minimal - add unit tests before Phase 3