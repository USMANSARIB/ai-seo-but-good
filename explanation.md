# Codebase Explanation & Status Report

## 1. Frontend Modules & Context

The frontend is a Next.js 14 application organized by feature in `frontend/app`.

| Page / Module | Context & Purpose | Key Components |
| :--- | :--- | :--- |
| **`app/page.tsx`** | **Landing Page**<br>Marketing entry point. Static content describing features. | `Navbar`, `Footer`, Feature Sections |
| **`app/dashboard/page.tsx`** | **Main Intelligence Dashboard**<br>Displays Share of Model (SoM), competitor rankings, and insights based on *real* scan data. | `SoMChart`, `CompetitorTable`, `AIConversionFunnel`, `ActionCenterBoard` |
| **`app/demo/page.tsx`** | **Demo Dashboard**<br>A read-only version of the dashboard using *mocked* data for demonstration purposes. | Same as Dashboard, but fed by `/demo-stats`. |
| **`app/scan/page.tsx`** | **Scan Management**<br>Interface to start new AI visibility scans, monitor progress (logs), and view status. | Polling logic, Progress Bar, Log Viewer |
| **`app/analysis/page.tsx`** | **Causal Analysis**<br>Deep dive into specific scan results using the "Overlay" engine to explain *why* a model gave a specific answer. | `OverlayView` |
| **`app/action-center/page.tsx`** | **Remediation Hub**<br>List of actionable steps to improve AI visibility. Includes tools like `llms.txt` generator and Wikidata patcher. | `ActionCenterBoard`, `WikidataModal`, `LlmsTxtModal` |
| **`app/onboarding/**` | **Setup Flow**<br>Multi-step wizard to configure Brand, Competitors, and generate initial Strategy Prompts. | Wizard steps, `StrategyPreview` |

---

## 2. Frontend-Backend Connection Graph

The frontend connects to the FastAPI backend (default: `http://127.0.0.1:8000`) via REST endpoints.

```mermaid
graph TD
    subgraph Frontend [Next.js Frontend]
        D[Dashboard Page]
        S[Scan Page]
        A[Analysis Page]
        AC[Action Center]
        O[Onboarding]
        Demo[Demo Page]
    end

    subgraph Backend [FastAPI Backend]
        API_Stats["/dashboard/stats"]
        API_Scan["/scan/start & /status"]
        API_Config["/config"]
        API_Recent["/scans/recent"]
        API_Overlay["/analysis/trigger"]
        API_Actions["/dashboard/actions"]
        API_Tools["/tools/llmstxt"]
        API_Wiki["/patch/wikidata"]
        API_Onboard["/onboarding"]
        API_Demo["/dashboard/demo-stats"]
        
        DB[(SQLite Database)]
        
        Orch[Scan Orchestrator]
        SoM[SoM Calculator]
        Attr[Attribution Engine]
        Vault[Ground Truth Vault]
    end

    %% Connections
    D -->|GET Real Data| API_Stats
    D -->|GET Config| API_Config
    
    S -->|POST Start| API_Scan
    S -->|GET Poll| API_Scan
    
    A -->|GET List| API_Recent
    A -->|POST Analyze| API_Overlay
    
    AC -->|GET Actions| API_Actions
    AC -->|Generate| API_Tools
    AC -->|Search/Patch| API_Wiki
    
    O -->|POST Setup| API_Onboard
    
    Demo -->|GET Mock Data| API_Demo
    
    %% Backend Internal
    API_Stats --> DB
    API_Scan --> Orch --> DB
    API_Actions --> SoM --> DB
    API_Actions --> Attr
    API_Wiki --> Vault
```

---

## 3. Technical Implementation Details

The system is a hybrid of fully functional "MVP" features and simulated "Vision" features. Below is the technical breakdown of each component.

### ✅ Real / Working Components

#### 1. Scan Orchestration
*   **File:** `backend/app/services/automation/scan_orchestrator.py`
*   **Function:** Performs the physical work of querying AI models.
*   **Technical Implementation:**
    *   **Library:** Uses `playwright` (Python) to launch browser instances.
    *   **Browser Management:** Can run in `headless=False` mode (visible) to bypass bot detection.
    *   **Session Handling:** Loads persistent cookies/context from `backend/sessions/` to maintain valid login states for ChatGPT, Gemini, and Perplexity.
    *   **Concurrency:** Designed to handle multiple prompts in sequence (and potentially parallel contexts).
    *   **Error Handling:** Includes retry logic and screenshot capture on failure.

#### 2. Extraction Engine (The "Brain")
*   **File:** `backend/app/services/extraction_engine.py`
*   **Function:** Parses raw unstructured text/HTML from AI responses to find structured data.
*   **Technical Implementation:**
    *   **Algorithm:** Rule-based Regex engine (Deterministic).
    *   **Entity Recognition:** Scans for a pre-defined set of `KNOWN_BRANDS` plus dynamic user-defined competitors.
    *   **Sentiment/Strength Scoring:**
        *   **High (1.0):** Matches patterns like "best choice", "top pick", "highly recommend".
        *   **Medium (0.6):** Matches list patterns ("options include", "alternatives").
        *   **Low (0.3):** Simple name mentions.
    *   **Recommendation Detection:** specific regex patterns that look for "recommend" keywords near the brand name, with negative lookahead for sentiment (e.g., "do not recommend").

#### 3. Share of Model (SoM) Calculator
*   **File:** `backend/app/services/som_calculator.py`
*   **Function:** Aggregates extraction results into the core KPIs.
*   **Technical Implementation:**
    *   **Formula:** `SoM = (Weighted Mentions / Total Prompts) * 100`
    *   **Logic:** Iterates through `ExtractionResult` objects. Accumulates counters for `mentions`, `first_position`, and `recommended`.
    *   **Comparison:** Capable of comparing two `SoMSnapshot` objects to calculate trend percentages (e.g., "↑ 3.2%").

#### 4. Prompt Generator
*   **File:** `backend/app/services/prompt_generator.py`
*   **Function:** Creates the queries used to scan the models.
*   **Technical Implementation:**
    *   **Templating:** Uses `PromptTemplate` objects with placeholders like `{brand_name}`, `{competitor_name}`, `{industry}`.
    *   **Permutation:** Combinatorial logic expands a few templates into dozens of specific queries (e.g., "Is {brand} better than {competitor}?", "Pricing for {brand}").
    *   **Weighting:** Assigns importance scores to prompts to prioritize high-intent queries (e.g., "pricing" > "general info").

#### 5. Overlay Engine (Causal Analysis)
*   **File:** `backend/app/services/overlay_engine.py`
*   **Function:** Post-scan diagnostic tool to explain *why* a brand won or lost.
*   **Technical Implementation:**
    *   **Multi-Engine Approach:** Runs 4 sub-analyzers on the *content of citations* found in the scan:
        1.  **Information Gain:** Regex counts for digits, years, and step-by-step markers (e.g., `<ol>`).
        2.  **Structural Bias:** Checks for HTML structures like `<table>`, `<ul>`, and Schema markup.
        3.  **Ingestion Readiness:** heuristic score based on freshness (dates) and semantic clarity.
        4.  **Narrative Attribution:** (Placeholder) intent to trace adjectives back to source domains.
    *   **Output:** Generates specific "fix" suggestions (e.g., "Add a comparison table").

#### 6. Action Center Logic
*   **File:** `backend/app/services/action_center.py`
*   **Function:** The "Consultant" layer that translates data to tasks.
*   **Technical Implementation:**
    *   **Mapping:** Hardcoded logic maps `CompetitiveInsight` types to specific `ActionItem` objects.
        *   *Example:* `citation_advantage` -> "Technical" category, High Priority.
    *   **Asset Generation:** Dynamically generates `llms.txt` content by filling a Markdown template with the brand's metadata and top keywords.

### ⚠️ Mocked / Simulated Components

#### 1. Revenue Attribution
*   **File:** `backend/app/services/attribution/connectors.py`
*   **Status:** **MOCKED**.
*   **Technical Implementation:**
    *   **Simulation:** The `GA4Connector` uses `random.randint()` to generate fake traffic spikes.
    *   **Logic:** It creates "AI Referral" objects with `utm_source='ai'` to simulate a working attribution loop, allowing the frontend to render the "Revenue" charts without real API keys.

#### 2. Ground Truth Vault (RAG)
*   **File:** `backend/app/services/ground_truth_vault.py`
*   **Status:** **HYBRID / MOCKED**.
*   **Technical Implementation:**
    *   **Real Code (Conditional):** Contains valid `chromadb` and `sentence_transformers` code for embedding and vector search.
    *   **Fallback:** If dependencies are missing (which is common in basic setups), it falls back to a "Mock Mode" that uses regex to find keywords like "free" or "pricing" and returns a hardcoded "Hallucination Detected" response.

#### 3. Wikidata Patcher
*   **File:** `backend/app/services/wikidata_patcher.py`
*   **Status:** **SIMULATED**.
*   **Technical Implementation:**
    *   **Read-Side:** Uses `httpx` to make *real* read-only calls to the Wikidata API (`wbsearchentities`, `wbgetentities`) to fetch current data.
    *   **Write-Side:** The `apply_patch` method is a stub. It generates a "Draft" JSON object showing the diff, but returns a "Simulation Success" message instead of executing the OAuth-signed `POST` request to Wikipedia servers.

#### 4. Content Audits
*   **File:** `backend/app/services/content_authority_scorer.py` (and others)
*   **Status:** **STUBBED**.
*   **Technical Implementation:**
    *   **Stub:** Endpoints like `/audit/content-score` simply return a fixed JSON structure with a static score (e.g., 72/100) to populate the UI dashboard, regardless of input.