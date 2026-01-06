# User Flows - ModelScope AI
**Version:** V4
**Date:** 2026-01-06

This document defines all critical user journeys through the ModelScope AI platform.

---

## Flow 1: First-Time User Onboarding (FTUX)

**Objective:** New user sets up their brand for AI scanning

### Steps:
1. **Landing Page** (`/`)
   - User arrives at homepage
   - Sees value proposition and features
   - Clicks "Start Free" CTA

2. **Onboarding Flow** (`/onboarding`)
   - **Step 1: Brand Info**
     - Enters Brand Name (e.g., "Acme CRM")
     - Enters Website (e.g., "acme.com")
     - Enters Product Category (e.g., "CRM Software")
     - Clicks "Continue"
   
   - **Step 2: Competitors**
     - Adds Competitor 1 (required)
     - Adds Competitor 2 (optional)
     - Adds Competitor 3 (optional)
     - Clicks "Continue"
   
   - **Step 3: Industry & Region**
     - Selects Industry (SaaS/E-commerce/etc.)
     - Selects Region (Global/USA/etc.)
     - Reviews scan summary
     - Clicks "Start Scan"

3. **Redirect to Dashboard**
   - User is taken to `/dashboard`
   - System creates Organization and Brand records
   - Background scan job is queued

**Success Criteria:**
- Organization and Brand exist in database
- At least 1 competitor is saved
- User sees "processing" or "empty" dashboard state

**Edge Cases:**
- Missing required fields → Validation error
- Duplicate brand name → System allows (multi-tenancy not implemented)
- No competitors → System should still work

---

## Flow 2: Running a Scan

**Objective:** Execute AI model scanning for competitive analysis

### Steps:
1. **Navigate to Scan Page** (`/scan`)
   - User clicks "Scan" in navbar or Dashboard CTA

2. **Configure Scan**
   - Select models to scan:
     - ChatGPT (default)
     - Gemini
     - Perplexity
   - Choose prompt limit (e.g., 9 prompts)

3. **Start Scan**
   - Clicks "Start Scan" button
   - Job ID is returned
   - UI switches to "Running" state

4. **Monitor Progress**
   - Live log updates appear in terminal-style console
   - Progress bar fills (0% → 100%)
   - Status updates: "Navigating to ChatGPT...", "Typing prompt...", etc.

5. **Completion**
   - Status changes to "Complete"
   - "View Results" button appears
   - User clicks to go to Dashboard

**Success Criteria:**
- Scan job is created in database
- Progress updates are visible in UI
- Scan completes without errors (or gracefully handles failures)
- Results are visible in Dashboard

**Edge Cases:**
- No session cookies → Scan fails, user must run setup_sessions.py
- Network timeout → Job marks execution as failed, continues
- Selector changes in AI UI → Scan fails, logs show error

---

## Flow 3: Viewing Dashboard Insights

**Objective:** Review competitive intelligence and SoM metrics

### Steps:
1. **Navigate to Dashboard** (`/dashboard`)
   - User clicks "Dashboard" in navbar

2. **View Overview Tab**
   - See Share of Model (SoM) chart
   - See Your SoM percentage
   - See Top Model (e.g., "ChatGPT: 45%")
   - See Competitor Rankings table

3. **View Insights Tab**
   - Click "Insights" tab
   - See top competitive insights (e.g., "Narrative Gap", "Citation Advantage")
   - Read actionable descriptions

4. **View Prompts Tab**
   - Click "Prompts" tab
   - See prompt performance table
   - See which prompts triggered brand mentions

**Success Criteria:**
- Charts render without errors
- Competitor data is visible
- Insights are generated
- "Empty state" shown if no scans completed

**Edge Cases:**
- No scans completed → Show "Run your first scan" message
- Scan in progress → Show "Processing..." state
- API failure → Show error message

---

## Flow 4: Updating Settings

**Objective:** Modify brand details and competitor list

### Steps:
1. **Navigate to Settings** (`/settings`)
   - User clicks "Settings" button in Dashboard
   - Or navigates via navbar (future)

2. **General Tab**
   - Update Brand Name
   - Update Website Domain
   - Change Industry Vertical
   - Click "Save Configuration"

3. **Competitors Tab**
   - Update Competitor 1 name
   - Add/remove Competitor 2
   - Add/remove Competitor 3
   - Click "Save Configuration"

4. **Scanning Tab (UI only, not persisted)**
   - Toggle target models (GPT-4, Gemini, Perplexity, Claude)
   - Select analysis depth (Standard/Deep)
   - Select auto-scan frequency (Manual/Weekly/Daily)

5. **Confirmation**
   - Success message: "Settings updated successfully!"
   - Redirect to Dashboard

**Success Criteria:**
- Brand name is updated in database
- Competitor list is updated
- Changes reflect in next scan
- Validation prevents empty brand name

**Edge Cases:**
- Empty brand name → Validation error
- All competitors removed → System still works
- Concurrent updates → Last write wins

---

## Flow 5: Using Action Center

**Objective:** Review and act on prioritized fix-it checklist

### Steps:
1. **Navigate to Action Center** (`/action-center`)
   - User clicks "Action Center" in navbar

2. **Review Checklist**
   - See list of action items ordered by impact
   - See priority badges (Critical/High/Medium)
   - See impact bars (0-100%)
   - See effort estimates (Low/Medium/High)

3. **Generate llms.txt Asset**
   - Click "Generate llms.txt" in Strategic Assets sidebar
   - Modal opens with generated content
   - User reviews machine-readable guidance
   - Clicks "Copy Content" to clipboard
   - (Future: Downloads .txt file)

4. **Execute Action** (UI only)
   - Hover over action item
   - Click "EXECUTE →" button
   - (Future: Opens relevant tools or guidance)

**Success Criteria:**
- Action items are displayed
- llms.txt content is generated dynamically
- Copy to clipboard works
- Items are sorted by impact score

**Edge Cases:**
- No scans completed → Shows empty checklist
- No hallucinations detected → Basic narrative items only
- API failure → Error message displayed

---

## Flow 6: Hallucination Detection (Passive)

**Objective:** System automatically detects AI inaccuracies

### Steps:
1. **During Scan Execution** (Backend)
   - Extraction engine captures AI response
   - Knowledge Patcher analyzes text for:
     - Pricing hallucinations (e.g., "$500/month" when truth is "Contact Sales")
     - Feature negations (e.g., "doesn't have API" when truth includes "API Access")

2. **Action Center Integration**
   - If hallucinations detected, Action Center adds:
     - Action Item: "Truth Correction: Hallucination Detected"
     - Priority: "Critical"
     - Impact: 95/100

3. **User Reviews**
   - User sees hallucination alert in Action Center
   - Reads detected claim vs. ground truth
   - Takes corrective action (update Wikipedia, documentation, etc.)

**Success Criteria:**
- Hallucinations are detected during scan
- Action items are created in Action Center
- User can see detected claim and correction source

**Edge Cases:**
- No hallucinations → No action items created
- Regex doesn't match edge case → Miss detection (acceptable for MVP)

---

## Flow 7: API Health Check

**Objective:** Verify backend is running

### Steps:
1. **SystemStatus Component** (Auto-runs)
   - Component fetches `GET /health` endpoint
   - Displays "ONLINE" or "OFFLINE" status

2. **Manual Verification**
   - User can visit `http://127.0.0.1:8000/health`
   - See JSON response: `{"status": "healthy"}`

**Success Criteria:**
- Health endpoint returns 200 OK
- Frontend shows "ONLINE" status

---

## Flow 8: Error Handling

**Objective:** Gracefully handle errors

### Scenarios:

**Backend Down**
- User action: Navigate to Dashboard
- System response: "Failed to load dashboard data" error
- Recovery: Start backend, refresh page

**Invalid Input**
- User action: Submit empty brand name in Onboarding
- System response: Validation error, field highlighted
- Recovery: Enter valid data

**Scan Failure**
- User action: Start scan without session cookies
- System response: Scan job created but executions fail
- UI shows: "Scan Failed" status with error logs
- Recovery: Run `setup_sessions.py`, retry scan

**Network Timeout**
- User action: long-running scan exceeds timeout
- System response: Execution marked as failed
- UI shows: Partial results, error in logs

---

## Summary Table

| Flow | Path | Auth Required | Backend Dependencies |
| :--- | :--- | :---: | :--- |
| FTUX | `/` → `/onboarding` → `/dashboard` | No | DB write, API |
| Scan | `/scan` | No | DB, Playwright, AI sessions |
| Dashboard | `/dashboard` | No | DB read, SoM calculation |
| Settings | `/settings` | No | DB write |
| Action Center | `/action-center` | No | DB read, Action Center service |
| Hallucination | (Passive) | No | Knowledge Patcher, DB |
| Health Check | `/health` | No | API only |
