# ModelScope AI - Comprehensive Test Plan
**Version:** 3.0
**Date:** 2026-01-06

This document outlines the testing strategy for the ModelScope AI system, covering the Observation, Intelligence, and Action layers.

---

## 1. Blackbox Testing (Functional & User Flow)
*Objective: Verify the system works from an end-user perspective (UI/API) without looking at the code.*

### 1.1 First-Time User Experience (FTUX)
| Test Case ID | Scenario | Steps | Expected Result |
|--------------|----------|-------|-----------------|
| **FTUX-01** | Landing Page Load | 1. Open `/` <br> 2. Scroll sections | Page loads < 1s. Features/Pricing/CTA visible. No layout shifts. |
| **FTUX-02** | Sign Up Flow (Onboarding) | 1. Click "Start Free" <br> 2. Fill Brand, Domain, Competitors (e.g., "Miro" vs "Mural") <br> 3. Submit | Redirects to `/scan` or Dashboard. API creates Organization/Brand records. |

### 1.2 Scan Execution
| Test Case ID | Scenario | Steps | Expected Result |
|--------------|----------|-------|-----------------|
| **SCAN-01** | Start new scan | 1. Go to `/scan` <br> 2. Select Models (GPT, Perplexity) <br> 3. Click "Start Scan" | Job ID returned. UI switches to "Running" state. Progress bar initiates. |
| **SCAN-02** | Live Progress Updates | 1. Watch `/scan` page during execution <br> 2. Wait 30s | Log console updates (e.g., "Navigating...", "Typing..."). Progress % increases. |
| **SCAN-03** | Scan Completion | 1. Wait for scan to finish | UI shows "Scan Complete". Redirects to Dashboard or shows "View Results" button. |

### 1.3 Dashboard & Action Center
| Test Case ID | Scenario | Steps | Expected Result |
|--------------|----------|-------|-----------------|
| **DASH-01** | View Metrics | 1. Open `/dashboard` | SoM Charts rendered. Competitor Table populated. No `NaN` or broken images. |
| **ACT-01** | View Action Items | 1. Open `/action-center` | List of items displayed. Priorities (Critical/High) clearly marked. |
| **ACT-02** | Generate Asset | 1. Click "Generate llms.txt" in Action Center | Modal opens. Displays correct text content containing Brand Name/Domain. |

---

## 2. QA Testing (Quality Assurance)
*Objective: Validation of specific business requirements and acceptance criteria.*

### 2.1 Prompt Intelligence
*   **QA-PR-01:** Verify prompt variety. Input "CRM" industry. Assert output contains "Best CRM", "CRM vs Competitor", "CRM for startups".
*   **QA-PR-02:** Verify formatting. Assert prompts do not contain unreplaced curly braces `{brand_name}`.

### 2.2 Extraction Accuracy
*   **QA-EXT-01 (Citations):** Feed text: *"Salesforce is great [1]. Visit https://salesforce.com."*
    *   **Assert:** `citations` list contains both `[1]` and the URL.
*   **QA-EXT-02 (Sentiment):** Feed text: *"This tool is laggy and expensive."*
    *   **Assert:** Sentiment score < 0.5.

### 2.3 Knowledge Patching
*   **QA-KNW-01 (Hallucination):** Feed text: *"ModelScope costs $500/month"* (when ground truth is "Contact Sales").
    *   **Assert:** `detect_hallucinations()` returns item with type `pricing_hallucination`.
*   **QA-KNW-02 (Negative Claim):** Feed text: *"ModelScope does not support API access."*
    *   **Assert:** `detect_hallucinations()` returns item with type `feature_negation`.

---

## 3. Whitebox Testing (Internal Logic & Integration)
*Objective: Validating internal code paths, error handling, and component interaction.*

### 3.1 Playwright Automation Layer
| Test Component | Logic Path | verification |
|----------------|------------|--------------|
| `ChatGPTAdapter` | `send_prompt` | Verify `_handle_popups()` is called *before* finding input box. Verify typing simulation uses random delays. |
| `SessionManager` | `get_page` | Verify browser context is reused. Verify cookies are loaded from storage if available. |

### 3.2 Service Integration
| Interaction | Test |
|-------------|------|
| Orchestrator -> Database | Verify `ScanJob` status transitions: `pending` -> `running` -> `completed` (or `failed`). |
| Intelligence -> Action Center | Verify `analyze_competition` output is correctly transformed into `ActionItem` objects by `generate_checklist`. |

---

## 4. Boundary Testing
*Objective: Testing limits and extremes.*

*   **BND-01 (Zero Competitors):** Create account with NO competitors.
    *   *Expectation:* System should still generate "Best X" prompts but skip "X vs Y" comparison prompts without crashing.
*   **BND-02 (Max Competitors):** Input 20 competitors.
    *   *Expectation:* Prompt generation should cap at reasonable limit or paginate jobs. Prompts shouldn't exceed token limits.
*   **BND-03 (Long Response):** AI output > 10,000 words.
    *   *Expectation:* Extraction engine executes within timeout. Database `Text` field handles size (or truncates gracefully).
*   **BND-04 (Zero Search Results):** AI output says "I cannot answer that".
    *   *Expectation:* Extraction returns 0 mentions. SoM score = 0. Dashboard handles empty state gracefully.

---

## 5. Edge Cases (The "Weird" Stuff)
*Objective: Uncovering bugs in non-standard scenarios.*

*   **EDGE-01 (Popup Loop):** A site keeps showing popups after dismissal.
    *   *Mitigation:* `_handle_popups` should run once per action or have a max retry limit (currently runs once).
*   **EDGE-02 (Network Drop):** Internet cuts out during scan.
    *   *Expectation:* `Playwright` throws TimeoutError. Orchestrator catches it, marks `ScanExecution` as failed, `ScanJob` continues to next item or marks partial success.
*   **EDGE-03 (Selector Change):** ChatGPT changes `textarea` ID.
    *   *Expectation:* Scan fails. Logs show "Element not found". Orchestrator should not hang indefinitely (Timeout required).
*   **EDGE-04 (Double Citations):** Text: *"Source [1] and [1]"*.
    *   *Expectation:* Extraction engine deduplicates list.

---

## 6. Security Testing
*   **SEC-01 (Injection):** Input brand name: `<script>alert(1)</script>`.
    *   *Expectation:* Frontend displays as text. Prompt generator sanitizes or LLM treats as text.
*   **SEC-02 (Leakage):** Check logs for session cookies or passwords.
    *   *Expectation:* Logs should redact sensitive auth tokens (enforced by `MEMORY[user_global]`).

## 7. Performance Benchmarks
*   **PERF-01:** API Response for `/dashboard/stats` should be < 200ms.
*   **PERF-02:** Action Center generation (on-the-fly) should be < 500ms.
