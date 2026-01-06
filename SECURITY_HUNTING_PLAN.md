# Security Vulnerability Hunting Plan
## ModelScope AI Codebase Audit
**Version:** 1.0
**Date:** 2026-01-06
**Classification:** Internal Use Only

---

## 1. Executive Summary
This document outlines a systematic approach to identify, classify, and remediate security vulnerabilities in the ModelScope AI platform. The plan is derived from the system architecture (SOA with FastAPI backend, Next.js frontend, Playwright automation) and targets the OWASP Top 10 categories relevant to our stack.

---

## 2. Attack Surface Mapping

Based on the architecture diagram in `MVP_2026.md` and `README.md`:

| Layer | Component | Technology | Primary Risk |
| :--- | :--- | :--- | :--- |
| **Presentation** | Next.js Frontend | React/TypeScript | XSS, CSRF, Client-Side Injection |
| **API Gateway** | FastAPI Router | Python/Pydantic | Injection, Broken Access Control |
| **Automation** | Playwright Layer | Headless Chrome | Session Hijacking, Credential Leakage |
| **Data Persistence** | SQLite/Postgres | SQLAlchemy ORM | SQL Injection, Data Exposure |
| **Intelligence** | Action Center, Patcher | Python Services | Logic Flaws, Regex DoS |

---

## 3. Vulnerability Checklist by Component

### 3.1 API Layer (`backend/app/main.py`)

| ID | Check | Target Code | Severity | Status |
| :--- | :--- | :--- | :---: | :---: |
| **API-01** | **SQL Injection via ORM** | All `db.query(...)` calls | CRITICAL | ⬜ |
| | Verify all user inputs are passed through Pydantic models, not raw strings. Check for any `text()` or raw SQL usage. | | | |
| **API-02** | **Broken Object-Level Authorization (BOLA)** | `/scan/{id}/...`, `/dashboard/actions` | HIGH | ⬜ |
| | Verify that ID-based lookups check ownership. Currently, the system is single-tenant (`Demo Corp` hardcoded), which is a risk if multi-tenancy is added. | | | |
| **API-03** | **Mass Assignment** | `POST /onboarding`, `PUT /settings` | MEDIUM | ⬜ |
| | Ensure Pydantic schemas explicitly define allowed fields. Check for `**kwargs` unpacking. | | | |
| **API-04** | **Rate Limiting** | All endpoints | MEDIUM | ⬜ |
| | Verify `slowapi` or similar middleware is configured to prevent brute-force or DoS attacks. | | | |
| **API-05** | **CORS Misconfiguration** | `app.add_middleware(CORSMiddleware, ...)` | MEDIUM | ⬜ |
| | Ensure `allow_origins` is not `["*"]` in production. Verify credentials handling. | | | |

### 3.2 Playwright Automation Layer (`backend/app/automation/`)

| ID | Check | Target Code | Severity | Status |
| :--- | :--- | :--- | :---: | :---: |
| **AUTO-01** | **Credential Leakage in Logs** | `session_manager.py`, `model_adapters.py` | CRITICAL | ⬜ |
| | Grep for `print()`, `logger.info()` calls that might log session cookies, passwords, or API keys. Per user rules: all such values must be `[REDACTED_SECRET]`. | | | |
| **AUTO-02** | **Persistent Session Storage** | `browser_data/` directory | HIGH | ⬜ |
| | Verify the storage directory is `.gitignore`d. Check file permissions. Session files should not be world-readable. | | | |
| **AUTO-03** | **Command Injection via Prompts** | `send_prompt()` methods | HIGH | ⬜ |
| | Verify user-supplied prompts are not directly executed as shell commands. Since prompts are fed to an AI via browser, this is low risk but should be verified. | | | |
| **AUTO-04** | **Timeout & Resource Exhaustion** | `_wait_for_response_completion()` | MEDIUM | ⬜ |
| | Verify all browser waits have explicit timeouts to prevent indefinite hangs (DoS). | | | |

### 3.3 Frontend Layer (`frontend/`)

| ID | Check | Target Code | Severity | Status |
| :--- | :--- | :--- | :---: | :---: |
| **FE-01** | **Cross-Site Scripting (XSS)** | All `dangerouslySetInnerHTML` usage, dynamic rendering | HIGH | ⬜ |
| | Search for any unescaped rendering of user/AI-generated content (e.g., brand names, response text). | | | |
| **FE-02** | **Client-Side Secret Exposure** | `page.tsx`, `*.tsx` files | HIGH | ⬜ |
| | Ensure no API keys, secrets, or internal URLs are hardcoded. Check `process.env` usage. Only `NEXT_PUBLIC_*` vars should be exposed. | | | |
| **FE-03** | **CSRF Protection** | Form submissions to API | MEDIUM | ⬜ |
| | Verify that sensitive mutations (POST, PUT, DELETE) use CSRF tokens or rely on SameSite cookies. | | | |
| **FE-04** | **Open Redirect** | `router.push()`, `<Link>` components | LOW | ⬜ |
| | Verify navigation URLs are not built from untrusted user input. | | | |

### 3.4 Data Layer (`backend/app/models.py`, `database.py`)

| ID | Check | Target Code | Severity | Status |
| :--- | :--- | :--- | :---: | :---: |
| **DATA-01** | **Sensitive Data at Rest** | `ScanResult.raw_response`, `Brand.domain` | MEDIUM | ⬜ |
| | Assess if any PII or session data is stored. Recommend encryption for sensitive fields if needed. | | | |
| **DATA-02** | **Database Connection String Exposure** | `database.py`, `.env` files | CRITICAL | ⬜ |
| | Verify DB connection strings are loaded from environment variables, not hardcoded. Check `.gitignore` for `.env`. | | | |

### 3.5 Intelligence Layer (`backend/app/services/`)

| ID | Check | Target Code | Severity | Status |
| :--- | :--- | :--- | :---: | :---: |
| **INT-01** | **Regex Denial of Service (ReDoS)** | `extraction_engine.py`, `knowledge_patcher.py` | MEDIUM | ⬜ |
| | Audit regex patterns for catastrophic backtracking. Use `re.compile()` with timeouts if possible. | | | |
| **INT-02** | **Logic Bypass in Hallucination Detection** | `knowledge_patcher.py` | LOW | ⬜ |
| | Verify edge cases: What if the ground truth is empty? Does the patcher fail open or closed? | | | |

---

## 4. Automated Scanning Commands

Run these to accelerate manual review:

```bash
# 1. Grep for hardcoded secrets (API keys, passwords)
grep -rniE "(api_key|password|secret|token)\s*=" backend/ frontend/

# 2. Find raw SQL usage
grep -rniE "\.execute\(|text\(" backend/

# 3. Find print statements (potential log leakage)
grep -rni "print(" backend/app/

# 4. Find dangerouslySetInnerHTML in React
grep -rni "dangerouslySetInnerHTML" frontend/

# 5. Check for overly permissive CORS
grep -rni 'allow_origins.*\*' backend/

# 6. Find asyncio without timeout
grep -rni "asyncio.sleep" backend/ # (check for loops without breaks)
```

---

## 5. Remediation Priority Matrix

| Priority | IDs | Rationale |
| :---: | :--- | :--- |
| **P0 (Immediate)** | API-01, AUTO-01, DATA-02 | Direct path to data breach or credential theft. |
| **P1 (High)** | API-02, AUTO-02, FE-01, FE-02 | Exploitable with moderate effort. |
| **P2 (Medium)** | API-03, API-04, API-05, INT-01 | Requires specific conditions to exploit. |
| **P3 (Low)** | FE-04, INT-02 | Unlikely to be exploited in isolation. |

---

## 6. Sign-Off

| Role | Name | Date | Signature |
| :--- | :--- | :--- | :--- |
| Lead Auditor | ________________ | ________ | ________ |
| Engineering Lead | ________________ | ________ | ________ |

---

**Next Steps:**
1. Complete checklist above.
2. Log findings in issue tracker with appropriate severity labels.
3. Schedule remediation sprint for P0/P1 items.
