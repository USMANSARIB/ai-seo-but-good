# ModelScope AI - MVP System Documentation
**Version:** 1.0.0
**Date:** 2026-01-05
**Status:** MVP Complete (Core + Causal Overlay)

---

## 1. System Overview

**ModelScope AI** (formerly SEO Bodyguard) is a competitive intelligence platform for the **Generative Web**. It treats Large Language Models (LLMs) like search engines, helping brands measure, understand, and improve their visibility in AI-generated responses.

### Core Value Proposition
1.  **Measure Visibility:** Quantify brand presence using "Share of Model" (SoM).
2.  **Reverse Engineer:** Analyze *why* models prefer certain competitors.
3.  **Diagnose:** Provide explainable insights without "AI black box" guessing.

---

## 2. Technical Architecture

The system operates as a decoupled Service-Oriented Architecture (SOA).

### Stack
-   **Frontend:** Next.js 14 (App Router), Tailwind CSS, Recharts, Lucide React.
-   **Backend:** FastAPI (Python), SQLAlchemy, Pydantic.
-   **Database:** SQLite (Dev) / PostgreSQL (Prod).
-   **Automation:** Playwright (Headless Browser) for interacting with chat interfaces.
-   **Analysis:** Regex-based deterministic engines (No ML inference used for analysis).

---

## 3. Core Modules & Logic

### Module A: The Scan Pipeline
*Objective: Emulate human discovery and capture raw AI responses.*

1.  **Prompt Generation (`PromptGenerator`)**
    -   Logic: Creates permutations of "Best [Industry] Software", "[Brand] Alternatives", "Best for [Persona]".
    -   Output: 50–200 high-intent prompts stored in `prompts` table.

2.  **Scan Orchestration (`ScanOrchestrator`)**
    -   Logic: Queues jobs, manages browser sessions (cookies/auth), and executes prompts sequentially.
    -   **Human Emulation:** Uses `HumanBehavior` class to add random delays, typing variance, and "thinking" pauses to avoid detection.
    -   Target Models: GPT-4, Gemini, Perplexity.

3.  **Extraction Engine (`ExtractionEngine`)**
    -   Type: Deterministic Rule-Based System.
    -   Logic:
        -   **Mentions:** Regex matching of brand names.
        -   **Ranking:** Position in list (1st, 2nd, etc.).
        -   **Sentiment:** Context analysis (neutral/recommended).
        -   **Citations:** Extraction of source URLs.
    -   **Immutability Rule:** Extracted data (`ScanResult`, `Mention`) is the "Source of Truth" and is never modified by downstream analysis.

### Module B: Intelligence & Metrics
*Objective: Quantify the raw data.*

1.  **Share of Model (SoM) Calculator**
    -   Formula: `Weighted Score / Total Available Score`.
    -   Weighting:
        -   #1 Recommendation: 10 pts
        -   Top 3 Mention: 5 pts
        -   General Mention: 1 pt
    -   Output: A percentage (0-100%) stored in `som_snapshots`.

2.  **Dashboard Visualization**
    -   **KPIs:** Your SoM, Top Competitor, Trend.
    -   **Charts:** SoM Breakdown by Model, Competitor Ranking Table.
    -   **Insights:** "Why We Lose" textual summaries (Citation Gap, Feature Gap).

---

## 4. Causal Overlay (New Diagnostic Layer)

*Objective: Explain observed patterns without altering core data.*
*Status: Beta, Additive-Only, Read-Only.*

The Overlay analyzes the `ScanResult` and `CitationContent` to detect patterns that correlate with high rankings.

### The 4 Analysis Engines (`overlay_engine.py`)

| Engine | Purpose | Logic Detectors |
| :--- | :--- | :--- |
| **1. Information Gain** | Explain density preferences. | • Numeric Facts (Digits, Currency)<br>• Temporal Signals (Years, "Updated")<br>• Procedural Depth (Ordered lists, "Steps") |
| **2. Structural Bias** | Detect formatting patterns. | • Tables (`<table>`)<br>• FAQ Sections<br>• Definition Blocks ("X is...")<br>• Comparisons ("vs", "better than") |
| **3. Narrative Attribution** | Trace source of traits. | • Maps brand traits to specific citation domains.<br>• Identifies recurring phrases across sources. |
| **4. Ingestion Readiness** | Score content health. | • Schema Markup (JSON-LD)<br>• HTML Structure (H-tags, Lists)<br>• Content Freshness (<12 months) |

### Feature: Suggested Fix Generator
-   **Logic:** Derives safe, structural recommendations based on the 4 engines' findings.
-   **Safety:** Explicitly tagged as "Structural format suggestions, not content changes."
-   **Example Output:** "Add a Comparison Table", "Implement FAQ Schema".

### Safety & Compliance
-   **Classification:** All overlay outputs are tagged `explanatory_not_authoritative`.
-   **UI:** Displayed in a dedicated `/analysis` view with mandatory yellow disclaimer banners.
-   **Data Flow:** Reads from `ScanResult` -> Writes to `OverlayAnalysis`. Never touches `Mentions`.

---

## 5. Data Schema Overview

### Core Entities
-   `Organization`: Tenant root.
-   `Brand`: Subject of tracking (Own brand vs Competitors).
-   `ScanJob`: A batch of prompts execution.
-   `ScanResult`: Raw HTML/Text from a single model response.
-   `Mention`: Structured extraction (Brand, Rank, Sentiment).
-   `SoMSnapshot`: Aggregated metric at a point in time.

### Overlay Entities
-   `CitationContent`: Cached HTML/Text of cited URLs (for analysis).
-   `OverlayAnalysis`: JSON payload of engine findings, linked to `ScanResult`.

---

## 6. User Workflow

1.  **Setup:** User inputs Brand Name and Competitors.
2.  **Scan:** System generates prompts and runs Playwright scan (background).
3.  **Dashboard:** User views "Share of Model" KPIs and Rankings.
4.  **Analysis (New):** User clicks "Analysis (Beta)" to see *why* a specific model gave a specific result.
    -   *View:* "GPT-4 ranked Competitor X #1 because their content has higher **Information Gain** (Tables + Prices)."
    -   *Action:* User receives suggestion: "Add a pricing comparison table."

---

## 7. Operational Constraints

1.  **Rate Limits:** Scanning is deliberately slow (human-paced) to avoid IP bans.
2.  **Storage:** Raw HTML is truncated or stored selectively to manage DB size.
3.  **Privacy:** No PII is collected; only public brand data.
4.  **Accuracy:** Overlay provides *correlative* explanations, not causal guarantees.

---

*This document represents the state of the system as of Jan 5, 2026.*
