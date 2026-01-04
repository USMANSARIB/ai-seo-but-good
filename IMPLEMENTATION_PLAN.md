# MVP Implementation Plan: Transition to Real Data

**Date:** 2026-01-05
**Goal:** Transition from Mocked MVP to Functional MVP without breaking existing demos.
**Strategy:** "Parallel Tracks" - Build real backend logic alongside mocks, then switch over via feature flags or endpoint updates.

---

## 1. Database Schema Upgrade
**Objective:** Support the new data requirements for prompts, scanning logs, and insights.

*   **Action:** Update `backend/app/models.py`.
*   **Additions:**
    *   `PromptTemplate` (store templates in DB vs code).
    *   `SoMSnapshot` (historical tracking).
    *   `CompetitiveInsight` (reasoning output).
    *   `ScanExecution` (granular tracking of prompt-model attempts).
*   **Modifications:**
    *   Update `Prompt` to include `weight`, `category`, `template_id`.

**Safe Implementation:**
1.  Create `backend/app/models_v2.py` (temporary) or extend `models.py` with new classes.
2.  Generate a `migration_v2.sql` script to update the local SQLite DB.

---

## 2. Prompt Engine Integration (Backend)
**Objective:** Persist generated prompts to the DB so the Orchestrator can read them.

*   **Current State:** `prompt_generator.py` returns a list of `GeneratedPrompt` objects in memory.
*   **Required Change:**
    *   Create API `POST /api/prompts/generate`.
    *   Logic:
        1.  Receive `brand_name`, `competitors`.
        2.  Call `PromptGenerator.generate_prompts()`.
        3.  **Save** output to `prompts` table.
        4.  Return count and IDs.

---

## 3. Orchestrator Database Connection
**Objective:** Make the `ScanOrchestrator` write progress to the Database, not just memory.

*   **Current State:** `ScanOrchestrator` runs entirely in memory (`ScanProgress` object).
*   **Required Change:**
    *   Modify `run_scan`:
        1.  Create `ScanJob` entry in DB (Status: 'running').
        2.  Loop through models/prompts.
        3.  On completion of each prompt, create `ScanResult` entry.
        4.  If error, log to `ScanExecution` (or `ScanResult` error field).
        5.  On finish, update `ScanJob` status to 'completed'.

---

## 4. Extraction & SoM Pipeline
**Objective:** Process raw HTML/Text from `ScanResult` into structured `Mention`s.

*   **Action:** Connect `ExtractionEngine` to the Orchestrator.
*   **Flow:**
    *   *Trigger:* After `ScanResult` is saved.
    *   *Process:* `ExtractionEngine.extract(scan_result.raw_response)`.
    *   *Save:* Create `Mention` rows for every brand found.
    *   *Calc:* `SoMCalculator` updates `SoMSnapshot` for the job.

---

## 5. Frontend Integration (The Switch)
**Objective:** Point the frontend to real data endpoints.

*   **Dashboard (`/dashboard`):**
    *   *Current:* Fetches hardcoded JSON.
    *   *New:* `GET /api/dashboard/stats` -> queries `SoMSnapshot` and `Mention` tables.
*   **Scan Page (`/scan`):**
    *   *Current:* `setInterval` fake progress.
    *   *New:*
        1.  `POST /api/scan/start` -> Returns `job_id`.
        2.  Poll `GET /api/scan/{job_id}/status` every 2s.
        3.  Update UI based on DB status.

---

## 6. Execution Steps (Checklist)

### Step 1: Database (Safe)
- [ ] Update `backend/app/models.py` with new tables.
- [ ] Run `python scripts/init_db.py` (need to create this) to apply schema.

### Step 2: Automation Logic (Backend)
- [ ] Update `prompt_generator.py` to save to DB.
- [ ] Update `scan_orchestrator.py` to write to DB.
- [ ] Ensure `PlaywrightManager` (or `SessionManager`) is working for at least 1 model (ChatGPT).

### Step 3: API Endpoints (Backend)
- [ ] Create `routers/scan.py`: `start_scan`, `get_scan_status`.
- [ ] Create `routers/dashboard.py`: `get_stats` (real).

### Step 4: Frontend Wiring
- [ ] Update `frontend/lib/api.ts` (or equivalent) to use real endpoints.
- [ ] Test `ScanPage` with real backend job.

---

## Risk Mitigation
*   **Don't delete mocks yet.** Keep the "Simulate" button or `use_mock=True` flag in the API until the real pipeline is 100% stable.
*   **Playwright Flakiness:** Ensure `ScanOrchestrator` handles browser crashes gracefully and doesn't leave the DB in a "stuck" state.
