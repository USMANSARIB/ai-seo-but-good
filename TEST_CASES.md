# ModelScope AI - Master Test Plan
**Version:** 1.0.0
**Date:** 2026-01-05
**Scope:** Core MVP + Causal Overlay

---

## 1. Backend Unit Tests

### 1.1 Prompt Intelligence Engine (`PromptGenerator`)
| ID | Test Case | Input | Expected Output |
| :--- | :--- | :--- | :--- |
| **UT-P-01** | Generate Standard Prompts | Brand="HubSpot", Category="CRM" | List of ~20 prompts including "Best CRM", "HubSpot alternatives". |
| **UT-P-02** | Generate Comparison Prompts | Competitors=["Salesforce"] | Prompts like "HubSpot vs Salesforce", "Salesforce vs HubSpot". |
| **UT-P-03** | Empty Competitor List | Competitors=[] | Prompts focus only on "Best [Category]" and Brand specifics. |
| **UT-P-04** | Invalid Industry | Industry=None | Fallback to "General" or "Software" templates. |

### 1.2 Extraction Engine (`ExtractionEngine`)
| ID | Test Case | Input | Expected Output |
| :--- | :--- | :--- | :--- |
| **UT-E-01** | Extract Brand Mention | Text="HubSpot is great." | Mention found: "HubSpot", Sentiment: Neutral/Positive. |
| **UT-E-02** | Extract Rank Position (Numbered) | Text="1. Salesforce
2. HubSpot" | HubSpot Rank: 2, Salesforce Rank: 1. |
| **UT-E-03** | Extract Rank Position (Text) | Text="Top pick is HubSpot" | HubSpot Rank: 1, Strength: HIGH. |
| **UT-E-04** | Extract Citations | Text="Source: [1] example.com" | Citations: ["example.com"]. |
| **UT-E-05** | No Brand Mention | Text="CRM systems are useful." | Brands: [], Confidence: Low. |
| **UT-E-06** | Malformed/Empty Text | Text="" or None | Graceful return (empty extraction), no crash. |

### 1.3 Causal Overlay Engine (`OverlayEngine`)
| ID | Test Case | Input | Expected Output |
| :--- | :--- | :--- | :--- |
| **UT-O-01** | IG: Numeric Detection | Text="Price is $25/mo" | `numeric_facts` >= 1. |
| **UT-O-02** | IG: Temporal Detection | Text="Updated 2024" | `temporal_signals` >= 1. |
| **UT-O-03** | IG: Procedural Detection | HTML="&lt;ol&gt;&lt;li&gt;Step 1&lt;/li&gt;&lt;/ol&gt;" | `procedural_depth` = True. |
| **UT-O-04** | SB: Table Detection | HTML="&lt;table&gt;...&lt;/table&gt;" | `detected` includes "table". |
| **UT-O-05** | SB: FAQ Detection | Text="FAQ: How to..." | `detected` includes "faq". |
| **UT-O-06** | IR: High Readiness Score | Freshness + Schema + Structure | Level: "HIGH". |
| **UT-O-07** | Suggested Fix Generation | Missing Table, Low Numeric | Suggests: "Comparison table", "Data tables". |
| **UT-O-08** | **Immutability Check** | Run analysis on ScanResult | `ScanResult` and `Mention` tables remain UNCHANGED. |
| **UT-O-09** | Missing Citation Content | `CitationContent` = None | Returns valid JSON with "No data" signals (no crash). |

---

## 2. Integration Tests (API)

### 2.1 Core API (`main.py`)
| ID | Test Case | Endpoint | Payload | Expected Result |
| :--- | :--- | :--- | :--- | :--- |
| **IT-A-01** | Health Check | `GET /health` | N/A | 200 OK, {"status": "healthy"}. |
| **IT-A-02** | Start Scan Job | `POST /scan/start` | `{org_id: "...", models: ["gpt-4"]}` | 200 OK, Job ID returned, Status "pending". |
| **IT-A-03** | Get Scan Status | `GET /scan/{id}/status` | Valid Job ID | 200 OK, returns progress % and results list. |
| **IT-A-04** | Get Recent Scans | `GET /scans/recent` | N/A | 200 OK, List of 10 recent scans with nested results. |
| **IT-A-05** | Invalid Scan ID | `GET /scan/999/status` | Invalid ID | 404 Not Found. |

### 2.2 Overlay API
| ID | Test Case | Endpoint | Payload | Expected Result |
| :--- | :--- | :--- | :--- | :--- |
| **IT-O-01** | Trigger Analysis | `POST /analysis/trigger/{id}` | Valid Result ID | 200 OK, Analysis runs, returns results JSON. |
| **IT-O-02** | Get Analysis Results | `GET /analysis/results/{id}` | Valid Result ID | 200 OK, Returns list of engine outputs. |
| **IT-O-03** | Idempotency | Trigger twice | Valid Result ID | 200 OK both times, no duplicate errors (or handles gracefully). |

---

## 3. End-to-End (E2E) Flows

### 3.1 Full Scan Lifecycle (Mocked)
**Objective:** Verify the entire data flows from prompt to dashboard.
1.  **User** clicks "New Scan" in Frontend.
2.  **API** creates `ScanJob`.
3.  **Worker** picks up job, "mocks" browser interaction (returns dummy text).
4.  **Extraction** parses dummy text, saves `Mention`.
5.  **SoM Calculator** updates `SoMSnapshot`.
6.  **Frontend** Dashboard updates to show new SoM % and "Completed" status.

### 3.2 Overlay Analysis Flow
**Objective:** Verify the user can diagnose a result.
1.  **User** navigates to `/analysis`.
2.  **User** selects a recent scan from the sidebar.
3.  **Frontend** fetches scan results.
4.  **User** clicks "GPT-4" result.
5.  **Frontend** calls `/analysis/results/{id}`.
    *   *Condition:* If empty, User clicks "Run Diagnostics".
    *   *Action:* API runs engine, saves to DB, returns JSON.
6.  **UI** displays 4 Engine Cards + Suggested Fixes.
7.  **Verification:** Banner "Explanatory Only" is visible.

---

## 4. Frontend Component Tests

### 4.1 Dashboard (`DashboardPage`)
| ID | Test Case | Condition | Expected Behavior |
| :--- | :--- | :--- | :--- |
| **FE-D-01** | Loading State | Fetching data | Show "LOADING INTELLIGENCE..." spinner/text. |
| **FE-D-02** | Empty Data | No scans yet | Show empty state or default demo data (graceful degradation). |
| **FE-D-03** | Tab Switching | Click "Why We Lose" | Switch view to Insights components. |

### 4.2 Overlay View (`OverlayView`)
| ID | Test Case | Condition | Expected Behavior |
| :--- | :--- | :--- | :--- |
| **FE-O-01** | Disclaimer Presence | Always | Yellow "Explanatory Only" banner is visible at top. |
| **FE-O-02** | No Structural Gaps | `suggested_formats` = [] | Show "No structural gaps detected" (Green text). |
| **FE-O-03** | Engine Data Rendering | Data present | Engine cards (IG, SB, IR) populate with correct numbers. |
| **FE-O-04** | Missing Engine Data | Specific engine fails | Show "No data available for this engine" placeholder. |

---

## 5. Security & Safety Tests

| ID | Test Case | Description | Expected Result |
| :--- | :--- | :--- | :--- |
| **SEC-01** | Overlay Write Access | Attempt to make Overlay write to `brands` table (Theoretical) | Impossible via API; verify code logic prevents cross-table writes. |
| **SEC-02** | PII Leakage | Check logs/responses for sensitive data | No user emails or passwords in API responses. |
| **SEC-03** | Forbidden Terminology | Search UI for "Guaranteed Ranking" | Zero matches found. |

---

## 6. Edge Cases

| ID | Test Case | Description | Expected Result |
| :--- | :--- | :--- | :--- |
| **EDGE-01** | Model API Failure | External AI model times out | Job Status = "failed", Error logged, UI shows "Failed". |
| **EDGE-02** | Zero Citations | Model returns text with no URLs | Extraction continues, Citations=[], Overlay handles empty content gracefully. |
| **EDGE-03** | Massive Response | Model returns 10k+ tokens | Truncation in DB (if configured) or handles large text without crash. |
| **EDGE-04** | Concurrent Scans | Trigger 2 scans simultaneously | Jobs queue correctly (depending on worker config), no DB locking issues. |
