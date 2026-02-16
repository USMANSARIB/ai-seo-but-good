# Frontend Feature Set & Architecture

This document outlines the feature set, context, and data flow for the Next.js 14 frontend application.

## 1. Core Modules

### **Landing Page** (`app/page.tsx`)
*   **Context**: Marketing entry point describing the "Generative Engine Optimization (GEO)" value proposition.
*   **Data Source**: Static Content.
*   **Key Features**:
    *   Hero section with "Operating System for the AI Era" messaging.
    *   Stats bar (Intelligence Engines, Major Models, ROI).
    *   Feature grid (Persona Intelligence, Ground Truth Vault, Revenue Attribution, etc.).
    *   "How It Works" 4-step visualization.
    *   Pricing tiers (Starter, Growth, Enterprise).
    *   Direct links to `/onboarding` and `/demo`.

### **Main Dashboard** (`app/dashboard/page.tsx`)
*   **Context**: The central intelligence hub displaying real-time Share of Model (SoM) data and competitive insights.
*   **Data Source**: `${API_BASE_URL}/dashboard/stats` (Real Data).
*   **Key Features**:
    *   **State Management**: Handles `loading`, `empty` (no scans), and `processing` (scan running) states.
    *   **KPI Cards**: "Your SoM", "Top Model", "#1 Competitor", "Prompts Analyzed".
    *   **Tabs System**:
        *   **Overview**: `SoMChart` (Bar chart), `CompetitorTable`, `AIConversionFunnel` (Sankey), `PersonaRadar`, `SemanticMap`.
        *   **Why We Lose (Insights)**: List of top insights with "Action" items and `FactCheckFeed` for hallucinations.
        *   **Prompt Coverage**: Detailed table of prompt performance across GPT, Gemini, and Perplexity.
        *   **Action Center**: Embedded `ActionCenterBoard`.
        *   **Content & Trust**: `CitabilityAudit` and `SocialTrustMonitor`.

### **Demo Dashboard** (`app/demo/page.tsx`)
*   **Context**: A read-only, safely mocked version of the dashboard for demonstration and sales.
*   **Data Source**: `http://127.0.0.1:8000/dashboard/demo-stats` (Mock Endpoint).
*   **Key Features**:
    *   Identical layout to the Main Dashboard but with a "DEMO MODE" banner.
    *   Simplified tab view (Overview, Insights, Prompts).
    *   Hardcoded/Mocked data visualization to showcase platform capabilities without requiring a scan.

### **Scan Management** (`app/scan/page.tsx`)
*   **Context**: Interface for initiating new visibility scans and monitoring their real-time progress.
*   **Data Source**:
    *   Config/Sessions: `${API_BASE}/config`, `${API_BASE}/sessions/status`.
    *   Scan Control: `${API_BASE}/scan/start`.
    *   Polling: `${API_BASE}/scan/${jobId}/status` (every 2s).
*   **Key Features**:
    *   **Model Status**: Live indicators for ChatGPT, Gemini, and Perplexity session health.
    *   **Progress Monitoring**: Real-time progress bar (0-100%).
    *   **Live Console**: Streaming logs of scan activities (e.g., "Queued 200 prompts...", "[GPT-4] Response received").
    *   **Configuration Display**: Shows current Brand and Competitors before scanning.

### **Causal Analysis** (`app/analysis/page.tsx`)
*   **Context**: "Explainable AI" diagnostics tool to understand *why* models prefer competitors.
*   **Data Source**: `http://127.0.0.1:8000/scans/recent`, `${API_BASE}/analysis/results/${id}`.
*   **Key Features**:
    *   **Scan History Sidebar**: List of recent completed scans.
    *   **OverlayView**: A specialized component that visualizes analysis engines:
        *   *Information Gain Detector*: Numeric/Temporal/Procedural density scores.
        *   *Structural Bias Analyzer*: Detects listicle vs. narrative bias.
        *   *Ingestion Readiness*: Checks for content formatting issues.
        *   *Suggested Fixes*: Actionable formatting recommendations.

### **Action Center** (`app/action-center/page.tsx`)
*   **Context**: Remediation hub for executing tasks that improve AI visibility.
*   **Data Source**: `${API_BASE_URL}/dashboard/actions`.
*   **Key Features**:
    *   **Prioritized Action List**: Tasks sorted by Impact and Effort (Critical/High/Medium).
    *   **Strategic Assets Tools**:
        *   **llms.txt Generator**: Modal to generate and copy/download `llms.txt` file (fetched from `/tools/llmstxt`).
        *   **Wikidata Patcher**: Interactive wizard (Search -> Edit -> Review -> Publish) to patch Knowledge Graph entities via `${API_BASE_URL}/patch/wikidata/*`.

### **Onboarding Flow** (`app/onboarding/page.tsx`)
*   **Context**: First-run wizard to set up the brand, discover competitors, and define strategy.
*   **Data Source**: `/onboarding/analyze`, `/onboarding/strategy/preview`, `/onboarding/strategy/confirm`.
*   **Key Features**:
    *   **Magic Search**: Input URL to auto-detect brand details.
    *   **System Terminal**: visual "hacking" style animation during analysis.
    *   **PreFilledForm**: Editable detected data (Brand, Category, Competitors).
    *   **Strategy Review**: Selects behavioral archetypes (e.g., "The Skeptic", "The Bargain Hunter") for simulation.
    *   **DeepSeek Integration**: Uses DeepSeek R1 (via backend) to generate initial strategy.

## 2. Shared Components & UI System

*   **Design System**: "Industrial/Cinematic" aesthetic (Black, Silver, Grey, Monospace fonts).
*   **Charts**: built with `recharts` (`SoMChart`, etc.).
*   **Icons**: `lucide-react`.
*   **Animations**: `framer-motion` (used heavily in Onboarding).
*   **Backend Communication**: Direct `fetch` calls with `API_BASE_URL` from `@/lib/config`.

## 3. Coder's Perspective (How It Works)

This section details the technical implementation of key components, including state management, data flow, and visual logic.

### **Landing Page** (`app/page.tsx`)
*   **Implementation**: Pure React Server Component (RSC) for optimal SEO and FCP (First Contentful Paint).
*   **Styling**: Uses standard Tailwind utility classes extended by `globals.css` CSS variables (`--background`, `--foreground`, `--surface`).
*   **Navigation**: Uses `next/link` for client-side transitions to `/onboarding` and `/demo`.
*   **Key Insight**: The page is static. No `useEffect` or client-side state is used here to ensure maximum performance.

### **Main Dashboard** (`app/dashboard/page.tsx`)
*   **Client-Side Logic**: Marked as `"use client"`.
*   **State**:
    *   `data`: Nullable `DashboardData` object.
    *   `loading`: Boolean flag for initial Skeleton/Loading cursor state.
    *   `activeTab`: String enum (`overview`, `insights`, `prompts`, `actions`, `content`) controlling the specific view.
*   **Data Fetching**:
    *   `useEffect` triggers `fetch(`${API_BASE_URL}/dashboard/stats`)` on mount.
    *   Handles `data.status` ("empty", "processing", "ready") to conditionally render the Empty State or Processing State before showing the full dashboard.
*   **Visuals**:
    *   Uses a Grid Layout (`grid-cols-4`) for KPI cards.
    *   Delays rendering of heavy charts (like `SoMChart`) until data is confirmed.
    *   Includes a fallback "Loading Intelligence..." screen to maintain the "system" aesthetic.

### **Scan Operations** (`app/scan/page.tsx`)
*   **Architecture**: Polling-based Real-time UI.
*   **State Machine**:
    *   `scanStatus`: `idle` -> `running` -> `complete` | `failed`.
    *   `jobId`: identifying the current active scan.
    *   `logs`: Array of strings for the "Matrix-style" scrolling log console.
*   **The Loop**:
    *   `useEffect` detects `scanStatus === "running"`.
    *   Sets up a `setInterval` (2000ms) to hit `/scan/{jobId}/status`.
    *   Updates `progress` bar logic: `(completed / total) * 100`.
    *   Appends new logs to the console window (keeping only the last 5 for performance).
    *   Clears interval on `completed` or `failed`.

### **Causal Analysis** (`app/analysis/page.tsx`)
*   **Implementation**: Master-Detail View.
*   **Sidebar**: Fetches list of scans (`/scans/recent`).
*   **Main Area**: Renders `OverlayView` for the selected scan result.
*   **OverlayView Component**:
    *   Fetches specific analysis results (`/analysis/results/{id}`).
    *   If no analysis exists, shows a "Run Diagnostics" button which triggers `/analysis/trigger/{id}`.
    *   **Visual Logic**: Maps different "engines" (Information Gain, Structural Bias) to specific UI cards.
    *   **Engines**:
        *   `information_gain`: Renders numeric/temporal/procedural scores.
        *   `structural_bias`: Lists detected patterns (e.g., "LISTICLE").
        *   `suggested_fixes`: Renders a checklist of formatting changes.

### **Action Center Board** (`components/dashboard/ActionCenterBoard.tsx`)
*   **Concept**: A task management board for remediation.
*   **Data**: Receives `actions[]` prop. If empty, falls back to `MOCK_ACTIONS`.
*   **Logic**:
    *   Calculates relative "Impact" width for visual bars.
    *   Color-codes tags based on `priority` (Critical = Red, High = Yellow).
*   **llms.txt Editor**:
    *   A simulated code editor (dark theme textarea).
    *   Includes "Copy Raw" and "Deploy Live" buttons (mocked actions).

### **Onboarding Wizard** (`app/onboarding/page.tsx`)
*   **Animation**: Heavily relies on `framer-motion` (`AnimatePresence`) for page transitions between steps.
*   **Steps**:
    1.  **MagicSearch**: Simple input form.
    2.  **SystemTerminal**: A visual-only "fake" terminal that plays a sequence of hardcoded lines (`TERMINAL_LINES`) to simulate "hacking" into the brand. It waits for the real backend API (`/onboarding/analyze`) to return before finishing.
    3.  **PreFilledForm**: Displays the data returned by the backend (Brand, Competitors). Allows user editing.
    4.  **StrategyReview**: Fetches strategy options from DeepSeek R1 (`/onboarding/strategy/preview`). The request is wrapped in an `AbortController` because R1 can be slow (120s timeout).
*   **Persistence**: Finally POSTs to `/onboarding` (save brand) and `/onboarding/strategy/confirm` (save strategy).

### **AI Conversion Funnel** (`components/dashboard/AIConversionFunnel.tsx`)
*   **Library**: `recharts` -> `Sankey` diagram.
*   **Data Structure**: Nodes (GPT, Direct, Demo) and Links (Source -> Target + Value).
*   **Customization**:
    *   Uses a custom SVG `DemoSankeyNode` to render rectangular blocks with specific colors matching the dark mode theme.
    *   Mock data flows: AI Model -> Intermediate Step (Search/Direct) -> Conversion.
