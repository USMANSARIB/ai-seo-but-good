# ModelScope AI - Current Feature Set & Logic Documentation
*Last Updated: January 16, 2026*

This document provides a technical snapshot of the currently implemented features and the specific logic driving them.

## 1. Prompt Intelligence Engine
**Goal:** Simulate high-intent buyer behavior to trigger commercial AI responses.
**Implementation:** `PromptGenerator` (backend/app/services/prompt_generator.py)

### Current Strategy: "Shopper Intent"
We have moved away from broad/academic prompts to natural language queries that mimic real buyers.

**Categories & Templates:**
1.  **Direct Purchase (High Intent)**
    *   `"{brand} pricing"`
    *   `"how much does {brand} cost?"`
    *   `"{brand} promo code"`
2.  **Validation & Trust**
    *   `"honest review of {brand}"`
    *   `"is {brand} legit?"`
    *   `"is {brand} the best {category}?"`
3.  **Comparative (The Battle)**
    *   `"{brand} vs {competitor}"`
    *   `"why choose {brand} over {competitor}?"`
    *   `"{brand} vs {competitor} reddit"` (Triggers forum-based answers)

**Logic:**
*   Generates ~20-50 prompts per brand.
*   Prioritizes "Brand-Centric" (Your Brand as subject) and "Direct Comparison" queries.
*   **Optimization**: Removed generic "Best Software" queries to reduce noise and increase relevance.

---

## 2. Observational Scanning Layer
**Goal:** Capture how AI models perceive brands in real-time.
**Implementation:** `ScanOrchestrator` & Playwright

*   **Models Supported:** ChatGPT (OpenAI), Gemini (Google), Perplexity (Search-based).
*   **Method:**
    *   Uses **Playwright** (Headless False during debugging to avoid bot detection).
    *   Injects prompts into the web interface.
    *   Captures full textual response and citations.
    *   **Browser Locking**: Ensures only one scan runs at a time to prevent collisions.

---

## 3. Extraction Engine
**Goal:** Transform unstructured text into structured data (Mentions, Ranks, Sentiment).
**Implementation:** `ExtractionEngine` (backend/app/services/extraction_engine.py)

### Logic: Rule-Based (Deterministic)
We use RegEx patterns instead of LLMs for speed and consistency.

**Strength Classification:**
*   **HIGH Strength**: First recommendation, "top pick", "highly recommend", "clear winner".
*   **MEDIUM Strength**: Appears in a list (Top 3), "also consider", "other options".
*   **LOW Strength**: Passing mention, appears late in the list.

**Ranking Logic:**
*   **Rank 1**: First brand mentioned in the text.
*   **Rank 2+**: Subsequent mentions.

**Citation Extraction:**
*   Parses standard URL patterns (`https://...`).
*   Parses bracketed citations (`[1]`, `[Source]`).
*   **Attribution**: Assigns citations to a brand if the URL is near the brand name (within 200 chars).

---

## 4. Share of Model (SoM) Analytics
**Goal:** Quantify visibility share against competitors.
**Implementation:** `SoMCalculator` (backend/app/services/som_calculator.py)

### The Formula
SoM is not just "mentions". It's a weighted visibility score.

```python
Weighted Score = (High_Strength * 1.0) + (Medium_Strength * 0.6) + (Low_Strength * 0.3)
SoM % = (Weighted_Score / Total_Prompts) * 100
```

*   **Snapshotting**: Every scan creates a `SoMSnapshot` used for tracking trends over time.
*   **Comparative**: Calculates SoM for Your Brand vs. defined Competitors.

---

## 5. Competitive Reasoning Engine
**Goal:** Explain *WHY* a competitor is winning.
**Implementation:** `CompetitiveReasoningEngine` (backend/app/services/competitive_reasoning.py)

### Insight Types Generated:
1.  **Citation Advantage**:
    *   *Logic*: "Competitor has X more AI-cited sources than you."
    *   *Analysis*: Checks if competitor URLs are cited more frequently (e.g., Pricing pages, Docs).
2.  **Feature Gaps**:
    *   *Logic*: "Competitor is associated with 'security' 5x more than you."
    *   *Analysis*: Scans context for keywords (`pricing`, `integration`, `security`) and compares frequency.
3.  **Narrative Gaps**:
    *   *Logic*: "You are mentioned but never recommended."
    *   *Analysis*: Checks `recommendation_count` vs `mention_count`.

---

## 6. Action Center & Knowledge Patching
**Goal:** Provide specific tasks to fix visibility issues.
**Implementation:** `ActionCenter` (backend/app/services/action_center.py)

### Logic:
*   **Prioritization**: Sorts tasks by `Impact Score` (1-100).
    *   *Narrative Gaps* = 90-100 (Critical)
    *   *Citation Gaps* = 70-80 (High)
*   **Technical Asset Generation**:
    *   Automatically generates an `llms.txt` file (Markdown guide for AI crawlers).
    *   Populates it with core narrative, features, and links extracted from successful mentions.

### Knowledge Patching (Hallucination Detection)
**Implementation:** `KnowledgePatcher`
*   **Pricing Defense**: Scans response for regex `$\d+`. If found -> checks against ground truth. If mismatch -> Flags as "Pricing Hallucination".
*   **Feature Defense**: Scans for negation phrases ("does not have X"). If X is in our feature list -> Flags as "Feature Negation".

---

## 7. Revenue Attribution (Phase 6 Specs)
**Goal:** Link AI visibility to actual business value.
**Implementation:** `AttributionEngine` (backend/app/services/attribution/engine.py)

### 4-Point Attribution Model:
1.  **Direct Traffic Spikes ("Hidden Journey")**:
    *   Matches Scan Time (timestamp) with GA4 direct traffic spikes within a **1-hour window**.
2.  **Referral Traffic**:
    *   Standard UTM tracking from links cited by AI (e.g., `utm_source=chatgpt`).
3.  **CRM Lead Source**:
    *   Filters leads where "Source" includes "AI", "ChatGPT", etc.
4.  **"Halo Effect"**:
    *   Correlates rising SoM% trends with branded search volume trends.

---

## Summary of Data Flow
1.  **User Config**: Sets Brand + Competitors.
2.  **Prompt Engine**: Generates "Shopper Intent" questions.
3.  **Scan Orchestrator**: Executes questions on AI models via Playwright.
4.  **Extraction Engine**: Parses raw HTML/Text into structured Mentions.
5.  **SoM Calculator**: Computes weighted visibility scores.
6.  **Reasoning Engine**: Derives "Why" insights from the data.
7.  **Action Center**: Outputs "Fix-It" tasks + `llms.txt`.
