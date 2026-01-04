# SEO Bodyguard (ModelScope AI)
### The "Google Search Console" for the Generative Web.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Status](https://img.shields.io/badge/status-MVP-success.svg)
![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![Next.js](https://img.shields.io/badge/next.js-14-black.svg)

**SEO Bodyguard** is a premier intelligence platform for **Generative Engine Optimization (GEO)** and **Share-of-Model (SoM)** tracking. It quantifies your brand's visibility across AI models (GPT-4, Gemini, Perplexity, Claude) and reverse-engineers the "why" behind their recommendations.

> **Why this matters:** 60% of product discovery is shifting to AI chat. Traditional SEO tools are blind here. SEO Bodyguard gives you eyes.

---

## 🏗️ Architecture Overview

The system follows a decoupled Service-Oriented Architecture (SOA) designed for stability and observability.

```mermaid
graph LR
    User(Frontend) -- REST API --> API(FastAPI Gateway)
    API -- Job Queue --> Orchestrator(Scan Orchestrator)
    Orchestrator --> PromptEngine(Prompt Generator)
    Orchestrator --> Automation(Playwright Layer)
    Automation -- "Human-like Queries" --> Models{AI Models}
    Models -- HTML/Text --> Extraction(Extraction Engine)
    Extraction --> DB[(Database)]
    DB --> Insights(Insight Engine)
    Insights -- JSON --> User
```

---

## 🚀 Key Features

### 🧠 Prompt Intelligence Engine
*   **Smart Permutations:** Generates 50–200 high-intent buyer prompts based on your industry and competitors.
*   **Context Aware:** Creates "Best X", "X vs Y", and "X for [Use Case]" variations automatically.

### 👁️ Multi-Model Observation Layer
*   **True User Emulation:** Uses Playwright to interact with AI models exactly like a human user.
*   **Anti-Detection:** Implements variable typing speeds, random delays, and human-like cursor movements.

### 🔍 Deep Signal Extraction
*   **Deterministic Parsing:** Extracts brand mentions, rank positions, and sentiment without ML black boxes.
*   **Citation Tracking:** Identifies exactly which sources (URLs) the AI uses to back up its claims.

### 📉 Share of Model (SoM) Analytics
*   **Visibility Score:** A single metric to track your dominance across all AI models.
*   **Competitive Gap:** See exactly where competitors are winning and the specific narratives they own.

---

## 🛠️ Technology Stack

| Component | Technology | Description |
| :--- | :--- | :--- |
| **Frontend** | **Next.js 14** | App Router, Server Components, TypeScript. |
| **Styling** | **Tailwind CSS** | Industrial minimalist design system. |
| **Backend** | **FastAPI** | High-performance async Python API. |
| **Database** | **SQLite / Postgres** | SQLAlchemy ORM with Pydantic schemas. |
| **Automation** | **Playwright** | Headless browser automation for model interaction. |
| **Visualization**| **Recharts** | Responsive charts for SoM trends. |

---

## 🚦 Getting Started

### Prerequisites
*   Python 3.10+
*   Node.js 18+
*   Git

### 1. Installation

```bash
# Clone the repository
git clone https://github.com/your-username/seobodyguard.git
cd seobodyguard

# --- Backend Setup ---
cd backend
python -m venv venv
# Windows: venv\Scripts\activate | Mac/Linux: source venv/bin/activate
pip install -r requirements.txt
playwright install chromium

# --- Frontend Setup ---
cd ../frontend
npm install
```

### 2. Configuration & Seeding
Initialize the database with demo data and configuration.

```bash
# From the root directory (ensure backend venv is active)
python backend/init_db_v2.py
```

### 3. Running the Application

**Option A: Developer Mode (Two Terminals)**

*Terminal 1 (Backend):*
```bash
python -m uvicorn backend.app.main:app --reload --port 8000
```

*Terminal 2 (Frontend):*
```bash
cd frontend
npm run dev
```

**Option B: Production Build**
*(See `docs/deployment.md` for Docker instructions)*

---

## 🧪 Testing & Verification

We maintain a suite of unit and integration tests to ensure system stability.

```bash
# Run Unit Tests
pytest backend/tests

# Run End-to-End MVP Flow Verification
python tests/verify_mvp_flow.py
```

---

## 📂 Project Structure

```text
seobodyguard/
├── backend/
│   ├── app/
│   │   ├── automation/      # Playwright & Scan Logic
│   │   ├── services/        # Business Logic (Prompts, Extraction)
│   │   ├── models.py        # Database Schema
│   │   └── main.py          # API Gateway
│   └── tests/               # Pytest Suite
├── frontend/
│   ├── app/                 # Next.js App Router Pages
│   └── components/          # Reusable UI Components
├── docs/                    # Technical Documentation
└── scripts/                 # Utility Scripts
```

---

## 🔒 Security & Ethics

*   **Local Execution:** All browser automation runs on your machine or controlled server.
*   **Rate Limiting:** Strict constraints (`HumanBehavior` class) to respect model provider usage policies.
*   **Data Privacy:** No personal data is collected. Only public AI responses are analyzed.

---

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

**Built for the AI-first era.**