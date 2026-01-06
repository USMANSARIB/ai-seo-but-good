# Current System Status: Mocked vs. Real

**Date:** 2026-01-05
**Version:** MVP (Hybrid Implementation)

This document outlines exactly which parts of the SEO Bodyguard system are fully functional ("Real") and which parts are simulated or hardcoded ("Mocked") for demonstration purposes.

---

## 🛑 Heavily Mocked Components

### 1. Main Dashboard (`/dashboard`)
*   **Status:** **MOCKED**
*   **Endpoint:** `GET /dashboard/stats` (in `backend/app/main.py`)
*   **Behavior:** Returns hardcoded, static JSON data regardless of actual database state.
*   **Data Shown:** Always shows "HubSpot" vs. "Salesforce" with fixed percentages (45% GPT-4, 30% Gemini).
*   **Reason:** Ensures the demo always looks populated and visually impressive without requiring an hour-long scan to complete first.

### 3. Revenue Attribution
*   **Status:** **MOCKED (Connectors)**
*   **Component:** `backend/app/services/attribution/`
*   **Behavior:**
    *   The `AttributionEngine` logic is real.
    *   **Data Source:** `GA4Connector` and `CRMConnector` return randomized mock data to simulate finding revenue/traffic correlations.

---

## ⚠️ Partial / Fragile Components

### 4. AI Model Integration (The "Eyes")
*   **Status:** **PARTIAL**
*   **Component:** `backend/app/automation/model_adapters.py`
*   **Behavior:** The code to drive the browser (click, type, read) exists and is "real".
*   **Limitation:** AI providers (ChatGPT, Perplexity) frequently update their CSS class names. If the selectors are outdated, the "real" scan will run but fail to capture text.
*   **Session State:** Requires manual login via `setup_sessions.py` to establish cookies before the background worker can succeed.

### 5. Data Extraction Pipeline
*   **Status:** **PARTIAL**
*   **Component:** `backend/app/services/extraction_engine.py`
*   **Behavior:** The logic to parse text is real.
*   **Disconnect:** While extracted data is saved to the `ScanResult` table, it is **not yet aggregated** into the `SoMSnapshot` table used by the dashboard. The pipeline stops at "Raw Capture".

---

## ✅ Fully Real Components

### 6. Scan Workflow Execution
*   **Status:** **REAL**
*   **Component:** `backend/app/automation/scan_orchestrator.py`
*   **Behavior:**
    *   Initiating a scan creates a real `ScanJob` in the SQLite database.
    *   A background thread (FastAPI `BackgroundTasks`) is spawned.
    *   The frontend polls the API (`/scan/{id}/status`) to get live updates.
    *   Progress bars and logs in the UI reflect the actual state of the backend worker.

### 7. Prompt Intelligence Engine
*   **Status:** **REAL**
*   **Component:** `backend/app/services/prompt_generator.py`
*   **Behavior:**
    *   Takes seed data (Brand + Competitors).
    *   Applies template logic to generate 50+ unique prompts.
    *   Persists these prompts to the `Prompts` database table.

### 8. Intelligence Layer (Action Center & Patcher)
*   **Status:** **REAL LOGIC (Data Dependency)**
*   **Component:** `backend/app/services/action_center.py`, `knowledge_patcher.py`
*   **Behavior:**
    *   Code handles "Fix-It" prioritization and Hallucination detection via Regex/Heuristics.
    *   **Dependency:** Logic is real, but allows fallback to empty states if no `ScanResult` exists in DB.

### 9. Citation Content Fetcher (Causal Overlay)
*   **Status:** **REAL**
*   **Component:** `backend/app/services/citation_fetcher.py`
*   **Behavior:**
    *   Fetches actual content from URLs found in AI responses.
    *   Analyzes brand mentions and context.
    *   Returns structured analysis via API.

---

## Summary Table

| Feature | State | Notes |
| :--- | :--- | :--- |
| **Scan Workflow** | 🟢 **Real** | DB records, Background Tasks, API Polling are real. |
| **Prompt Engine** | 🟢 **Real** | Generates and persists prompts to DB. |
| **Action Center** | 🟢 **Real** | Logic for scoring and prioritizing tasks is implemented. |
| **Citation Fetcher**| 🟢 **Real** | Fetches and analyzes cited URL content. |
| **Dashboard Charts** | 🟠 **Mocked** | Still relies on static JSON until SoM aggregation pipeline is fully connected. |
| **Attribution** | 🟠 **Mocked** | Logic is real, but GA4/CRM data is simulated. |
| **Data Extraction** | 🟠 **Partial** | Mentions/Citations extracted to DB, but aggregators pending full wiring. |
| **Browser Login** | 🟠 **Manual** | You must manually log in via `setup_sessions.py` first. |
| **Authentication** | 🔴 **None** | Single-tenant "Demo Corp" hardcoded. |
