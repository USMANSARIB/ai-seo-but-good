# Codebase Analysis & Architecture

**Date:** 2026-01-05
**Project:** SEO Bodyguard
**System:** Windows (win32)

---

## 1. Architecture Overview

The system follows a modern **Service-Oriented Architecture** with a decoupled frontend and backend.

*   **Frontend:** Next.js (App Router, TypeScript)
    *   **Styling:** Tailwind CSS (implied via globals.css / convention), Shadcn UI (likely, given 'components' structure).
    *   **State:** Local React state + Server Components.
*   **Backend:** FastAPI (Python)
    *   **Pattern:** Service-Repository pattern (Logic in `services/`, Data in `models.py`).
    *   **Async:** Fully asynchronous route handlers.
*   **Database:** SQLite (MVP)
    *   **ORM:** SQLAlchemy.
    *   **Location:** `backend/modelscope.db`.

---

## 2. Data Flow

### Primary Data Pipeline
1.  **Ingestion (Scan Start):**
    *   User initiates scan via Frontend (`/scan`).
    *   **Current:** Frontend mocks the progress; Backend `/scan/start` is a stub.
    *   **Target:** Backend orchestrator triggers `ScanJob` -> calls AI Models -> parses results.
2.  **Processing (Analysis):**
    *   Raw text responses are processed by `ExtractionEngine` (`backend/app/services/extraction_engine.py`).
    *   Metrics (Share of Model, Sentiment) are calculated by `SoMCalculator`.
3.  **Visualization (Dashboard):**
    *   Frontend fetches JSON from `http://127.0.0.1:8000/dashboard/stats`.
    *   Data is rendered into `SoMChart.tsx` and `CompetitorTable.tsx`.

---

## 3. Mocked & Placeholder Items

| Component | Location | Status | Details |
| :--- | :--- | :--- | :--- |
| **Dashboard Stats** | `backend/app/main.py` | **MOCKED** | `get_stats` returns hardcoded static JSON data. |
| **Scan Execution** | `frontend/app/scan/page.tsx` | **SIMULATED** | Uses `setInterval` to fake progress bar; no real backend job tracking. |
| **Scan Endpoint** | `backend/app/main.py` | **STUB** | `/scan/start` accepts request but does not trigger background work. |
| **Onboarding** | `frontend/app/onboarding/` | **VISUAL ONLY** | Form inputs are not persisted; redirects to dashboard on completion. |
| **AI Integration** | `backend/app/automation/` | **PARTIAL** | Adapters exist but are not wired to the main execution loop. |

---

## 4. Implementation Gaps ("Yet to Implement")

1.  **Background Job Processing:**
    *   *Missing:* Celery, Redis, or Temporal integration for long-running scans.
    *   *Impact:* Scans must currently be synchronous or mocked to avoid timeouts.
2.  **Real-time AI Model Connection:**
    *   *Missing:* Full integration of Playwright/API calls in `scan_orchestrator.py`.
    *   *Impact:* No real data is currently gathered from ChatGPT/Gemini/Perplexity.
3.  **Authentication & Multi-tenancy:**
    *   *Missing:* User login, JWT handling, Organization isolation.
    *   *Impact:* System assumes single-tenant "Demo Corp".
4.  **Prompt Persistence:**
    *   *Missing:* Saving generated prompts to the `prompts` table during scan initialization.

---

## 5. Key File Interconnections

```mermaid
graph TD
    subgraph Frontend
        Page[dashboard/page.tsx] --> Chart[SoMChart.tsx]
        Page --> Table[CompetitorTable.tsx]
        Scan[scan/page.tsx] --> API_F[Fetch /api/scan]
    end

    subgraph Backend
        Main[main.py] --> Services[services/*.py]
        Main --> Models[models.py]
        Services --> Engine[extraction_engine.py]
        Services --> Calc[som_calculator.py]
    end

    API_F -.-> Main
```

---

## 6. Codebase Details

*   **Backend Entry:** `backend/app/main.py`
*   **Database Schema:** `backend/app/models.py` (SQLAlchemy), `database/schema.sql` (Reference)
*   **Key Python Services:**
    *   `competitive_reasoning.py`: Analyzing competitor positioning.
    *   `prompt_generator.py`: Creating adversarial/standard prompts.
*   **Frontend Entry:** `frontend/app/page.tsx`
