# ModelScope AI 📊
### The "Google Search Console" for AI Recommendations.

ModelScope AI is a **GEO (Generative Engine Optimization)** and **Share-of-Model (SoM)** intelligence platform. It measures how often AI models like GPT-4, Gemini, and Perplexity recommend your brand and explains exactly *why* competitors might be winning the narrative.

---

## 🧱 Core Principles
- **Measure Visibility**: quantify your brand's presence in the AI-first discovery era.
- **Explain Recommendations**: Move beyond "if" you are mentioned to "why" you are recommended.
- **Data Moat**: Build a historical record of AI sentiment and citation patterns.
- **Human-Centric Automation**: Safety-first browser automation that simulates real buyer behavior.

---

## 🚀 Key Features

### 🧠 Prompt Intelligence Engine
Generates 50–200 high-intent buyer prompts based on industry, region, and product category.
- **Categories**: "Best X", "X alternatives", "X for [Segment]".
- **Logic**: Controlled permutations to ensure high coverage without prompt explosion.

### 👁️ Multi-Model Observation Layer
Uses Playwright UI automation to query AI models directly, bypassing API limitations and capturing the exact experience a user sees.
- **Models**: GPT-4, Gemini, Perplexity.
- **Human-Like**: Sequential execution with random delays and variable typing speeds to ensure session longevity.

### 🔍 Recommendation Extraction Engine
Rule-based extraction of brand signals from raw AI text.
- **Signals**: Mention order, recommendation strength (High/Medium/Low), and visible citations.
- **Stability**: No ML black boxes; deterministic scoring logic based on structural patterns.

### 📉 Share of Model (SoM) Calculator
Aggregates signal data into a single "Visibility Score".
- **Granularity**: Model-specific breakdown and time-based snapshots.
- **Moat**: Compare your current scan results against historical performance.

### 💡 Competitive Reasoning Engine
Professional-grade analysis of competitive dynamics.
- **Gap Detection**: Identifies citation frequency gaps and narrative mismatches.
- **Actionable Insights**: Tells you exactly what content to create (e.g., "AI cites GitHub repos more for this category").

---

## 🏗️ Architecture: Step-by-Step Data Flow

```mermaid
graph TD
    User([Founder/Marketer]) --> Onboarding[Next.js Onboarding]
    Onboarding --> PromptEngine[Prompt Intelligence Engine]
    PromptEngine --> Playwright[Playwright Observation Layer]
    Playwright --> ModelUI{GPT / Gemini / PPLX}
    ModelUI --> ResponseCapture[Raw Text Capture]
    ResponseCapture --> Extraction[Extraction Engine]
    Extraction --> SoMCalc[SoM Calculator]
    SoMCalc --> Reasoning[Competitive Reasoning Engine]
    Reasoning --> Dashboard[Executive Dashboard]
```

---

## 🛠️ Tech Stack

- **Frontend**: Next.js 16 (App Router), Tailwind CSS, Recharts, Framer Motion.
- **Backend**: FastAPI, Playwright (Python), SQLAlchemy, Pydantic.
- **Database**: PostgreSQL (Production), SQLite (Development).
- **Design**: Industrial Minimalist (Black, Silver, Grey palette).

---

## 🚦 Getting Started

### Prerequisites
- Python 3.10+
- Node.js 18+
- Playwright Browser Binaries

### Installation

1. **Clone the Repo**
   ```bash
   git clone https://github.com/your-username/modelscope-ai.git
   cd modelscope-ai
   ```

2. **Setup Backend**
   ```bash
   cd backend
   pip install -r requirements.txt
   playwright install chromium
   uvicorn app.main:app --reload
   ```

3. **Setup Frontend**
   ```bash
   cd ../frontend
   npm install
   npm run dev
   ```

4. **Initialize Observation Sessions**
   ```bash
   cd ../backend
   python app/automation/setup_sessions.py
   ```
   *Follow the prompts to log in to GPT/Gemini/Perplexity to save your sessions.*

---

## 🔒 Security & Performance
- **Zero Raw Data Exposure**: No raw AI response text is stored publicly; only extracted signals.
- **Safety**: Built-in `HumanBehavior` class to prevent automated detection and rate-limiting.
- **Concurrency**: Sequential execution enforces safety over speed (MVP).

---

## 🏁 Final Verdict
AI is choosing winners right now. ModelScope AI tells you if it's choosing you, and why it's choosing them.

**Built for the AI-first discovery era.**
