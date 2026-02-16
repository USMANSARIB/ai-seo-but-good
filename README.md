# ModelScope AI
### The Google Search Console for the Generative Web

![License](https://img.shields.io/badge/license-MIT-blue.svg?style=flat-square)
![Status](https://img.shields.io/badge/status-Beta-success.svg?style=flat-square)
![Stack](https://img.shields.io/badge/stack-FastAPI_Next.js-black.svg?style=flat-square)
![Security](https://img.shields.io/badge/security-audited-green.svg?style=flat-square)

**ModelScope AI** (formerly SEO Bodyguard) is the industry's first **Generative Engine Optimization (GEO)** platform. It treats Large Language Models (LLMs) like search engines, helping brands measure, understand, and improve their visibility in AI-generated responses.

> **The Shift:** 60% of product discovery is migrating from Search (Google) to Synthesis (ChatGPT, Gemini, Perplexity). Traditional SEO tools are blind here. ModelScope AI gives you visibility.

---

## ⚡ Core Capabilities

### 1. 📊 Share of Model (SoM) Analytics
Quantify your brand's presence across the "Big Three" AI models.
*   **Visibility Score:** A single weighted metric (0-100%) tracking how often you are recommended.
*   **Rank Tracking:** Monitor whether you are the #1 recommendation, a top-3 contender, or just a footnote.
*   **Sentiment Analysis:** Distinguish between a "neutral mention" and a "glowing endorsement."

### 2. 🧠 Causal Overlay (Diagnostic Engine)
Don't just see the score—understand the *why*.
*   **Information Gain Detector:** Measures if your content is "dense" enough for AI ingestion (facts/pixel).
*   **Structural Bias Analysis:** Identifies if you are losing because competitors use better schemas (Tables, Lists, JSON-LD).
*   **Citation Tracing:** Maps exactly which sources (G2, Reddit, TechCrunch) the AI is using to construct its opinion of you.

### 3. 💸 Revenue Attribution & ROI
Connect AI visibility to bottom-line impact.
*   **The "Dark Funnel" Bridge:** Correlate spikes in AI citations with Direct Traffic conversions using our Sankey visualization.
*   **Dollar Value of Mention:** Estimate the equivalent ad-spend value of organic AI recommendations.

### 4. 🧭 Market Intelligence
*   **Semantic Perception Maps:** 2D mapping of how your brand is perceived vs. competitors (e.g., "Premium vs. Cheap", "Innovation vs. Legacy").
*   **Invisible Opponents:** Discover niche competitors or Reddit threads that are stealing market share in AI responses, even if they don't rank on Google.

### 5. 🛠️ Action Center & Remediation
Turn insights into engineering tickets.
*   **Fix-It Checklists:** Prioritized list of actions (e.g., "Add Pricing Comparison Table", "Implement FAQ Schema").
*   **Hallucination Patching:** Detects factual errors in AI responses and generates corrective content strategies.
*   **`llms.txt` Generator:** Auto-generates the standard file for guiding AI crawlers on your site.
*   **Wikidata Patcher:** Correct factual inaccuracies at the source (Knowledge Graph) via our guided wizard.

### 6. 🤖 Human-Centric Automation
*   **Undetectable Scanning:** Uses `HumanBehavior` algorithms (randomized typing, scrolling, thinking pauses) to interact with chat interfaces naturally.
*   **Browser-Based:** Runs via Playwright in a real browser context, capturing the true user experience, not a sanitized API response.
*   **Mock Demo Mode:** Includes a full mock data mode for safe demonstrations and sales without live scanning.

### 7. 🎭 Persona Orchestrator & Onboarding
*   **Magic Search:** Auto-detects brand, industry, and competitors from a single URL.
*   **Strategy Engine:** DeepSeek R1 integration generates custom buyer personas ("The Skeptic", "The Bargain Hunter") to simulate during scans.

---

## 🏗️ Technical Architecture

Built on a modern, decoupled **Service-Oriented Architecture (SOA)** designed for stability, security, and scale.

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Frontend** | **Next.js 14** | App Router, Server Components, TypeScript, Tailwind CSS, Framer Motion. |
| **Backend** | **FastAPI** | High-performance async Python API with Pydantic validation. |
| **Database** | **SQLite** | SQLAlchemy ORM. Single-tenant ready (Migration to Postgres planned). |
| **Automation** | **Playwright** | Headless browser automation with persistent session management. |
| **AI Integration** | **DeepSeek R1** | Strategy generation and persona simulation. |
| **Security** | **SlowAPI** | Integrated rate limiting and structured logging. |

---

## 🔒 Security & Privacy

We take security seriously. This project has undergone a comprehensive internal audit.

*   **Zero-Data Exfiltration:** All browser automation runs locally or on your private infrastructure. No data is sent to third parties.
*   **Session Security:** Browser sessions are stored locally and strict `.gitignore` rules prevent accidental commitment of credentials.
*   **Rate Limiting:** API endpoints are protected by `slowapi` to prevent abuse.
*   **Sanitized Logging:** Production logging is configured to redact sensitive information automatically.
*   **Non-Intrusive:** We respect the `robots.txt` and terms of service of citation sources.

---

## 🚀 Getting Started

### Prerequisites
*   Python 3.10+
*   Node.js 18+ (tested on v20)
*   Git

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/your-username/modelscope-ai.git
cd modelscope-ai

# --- Backend Setup ---
cd backend
python -m venv venv
# Windows: venv\Scripts\activate
# Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
playwright install chromium

# --- Frontend Setup ---
cd ../frontend
npm install
```

### 2. Configuration & Seeding
Initialize the database with the schema and demo data.

```bash
# From the root directory (ensure backend venv is active)
python -m backend.init_db_v2
```

### 3. Session Setup (Critical)
Log in to your AI accounts (ChatGPT, Gemini, Perplexity) to enable specific scanning models.

```bash
# Interactive Login wizard
python -m backend.app.automation.setup_sessions
```

### 4. Running the Platform

**Option A: Developer Mode**

*Terminal 1 (Backend):*
```bash
# Run from root directory
python -m uvicorn backend.app.main:app --reload --port 8000
```

*Terminal 2 (Frontend):*
```bash
cd frontend
npm run dev
```

**Option B: Docker (Recommended for Prod)**
```bash
docker-compose up --build -d
```

---

## 🧪 Verification

Verify the system integrity with our built-in test suites.

```bash
# Run Security Scan & MVP Flow Verification
python tests/verify_mvp_flow.py

# Run Unit Tests
pytest backend/tests
```

---

## 📂 Project Structure

```text
modelscope-ai/
├── backend/
│   ├── app/
│   │   ├── automation/      # Human-like Browser Automation
│   │   ├── services/        # Intelligence Engines (SoM, Overlay, Persona)
│   │   ├── main.py          # API Gateway & Rate Limiting
│   │   └── logger.py        # Structured Logging
│   └── sessions/            # (Ignored) Encrypted Browser Sessions
├── frontend/
│   ├── app/                 # Next.js Pages (Dashboard, Analysis, Onboarding)
│   └── components/          # Reusable UI Components
├── docs/                    # Architecture & Security Documentation
└── SECURITY_AUDIT_REPORT_V2.md # Latest Audit Findings
```

---

## 📜 License & Disclaimer

**License:** MIT

**Disclaimer:** This tool is for competitive intelligence and research purposes. Users are responsible for complying with the Terms of Service of any third-party platforms they interact with.

---

*Built with precision for the Generative Web.*
