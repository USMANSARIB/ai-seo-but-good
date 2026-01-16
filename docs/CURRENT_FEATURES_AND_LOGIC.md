# ModelScope AI v6 - Generative Engine Optimization (GEO) Operating System
*Last Updated: January 17, 2026*

This document provides a technical overview of the **ModelScope AI v6 Platform**, a complete "Operating System" for Generative Engine Optimization. It details the 7 Core Intelligence Engines, their logic, and how they interact to control broad-model AI perception.

---

## 🏗️ Core Architecture: The "Intelligence Loop"

ModelScope is widely different from traditional SEO tools. Instead of tracking static keyword rankings, it manages dynamic "Narrative Profiles" across probabilistic AI models.

**The Workflow:**
1.  **Simulate**: Use Persona Agents to generate 200+ buyer-intent probabilities.
2.  **Audit**: Check AI responses against Ground Truth (RAG) to detect hallucinations.
3.  **Analyze**: Map semantic relationships and identify "Invisible Competitors".
4.  **Optimize**: Improve content "citability" (Information Gain) and Community Trust.
5.  **Correlate**: Link AI visibility events to revenue (Attribution).

---

## 1. Persona Intelligence Engine (The Simulator)
**Goal:** Move beyond "generic prompts" to simulate specific buyer psychologies.
**Implementation:** `PersonaOrchestrator` (`backend/app/services/persona_orchestrator.py`)

### Logic:
*   **Persona Archetypes**:
    *   **The Skeptic**: Demands proof, ROI calculations, and negative reviews.
    *   **The Power User**: Asks about API limits, integrations, and "hidden features".
    *   **The Bargain Hunter**: Obsessed with "alternatives" and "free tiers".
*   **Prompt Expansion**:
    *   Takes a base query (e.g., "Best CRM") and rewrites it through the lens of a persona.
    *   *Example*: "I need a CRM under $50/mo that integrates with Zapier. Be critical."

**Visual Output**: `PersonaRadar` (Spider Chart showing visibility per archetype).

---

## 2. Ground Truth Vault (The Hallucination Defender)
**Goal:** Serve as the "Single Source of Truth" to verify every claim AI makes about your brand.
**Implementation:** `GroundTruthVault` (`backend/app/services/ground_truth_vault.py`)

### Logic:
*   **RAG Architecture (Retrieval Augmented Generation)**:
    *   Ingests your official docs/pricing pages into a Vector Database (ChromaDB).
    *   Uses `SentenceTransformers` to create embeddings.
*   **Verification Loop**:
    1.  **Extract**: Pulls claims from ChatGPT response (e.g., "Pricing is $200").
    2.  **Retrieve**: Finds the matching "Ground Truth" chunk.
    3.  **Cross-Encode**: Scores the semantic agreement (Entailment vs Contradiction).
    4.  **Patch**: If score < 0.3, flags as "Hallucination" and generates a Markdown patch.

**Visual Output**: `FactCheckFeed` (Live stream of Verified vs. Hallucinated claims).

---

## 3. Entity Relationship Tracker (The Mapper)
**Goal:** Quantify *how* you are perceived (e.g., "Cheap" vs "Secure" vs "Enterprise").
**Implementation:** `EntityRelationshipTracker` (`backend/app/services/entity_relationship_tracker.py`)

### Logic:
*   **Co-Occurrence Matrices**:
    *   Scans text for the proximity of Brand Name + Attribute Keywords (e.g., "HubSpot" near "easy").
    *   Window size: 15 tokens.
*   **Semantic Gap Analysis**:
    *   Compares your matrix vs. Competitor's matrix.
    *   *Insight*: "Competitor owns 'Security', but 'Innovation' is a vacuum. Attack here."

**Visual Output**: `SemanticPerceptualMap` (2D Bubble Chart: Ease vs Complexity, Cost vs Value).

---

## 4. Discovery Engine (The Scout)
**Goal:** Identify "Invisible Competitors"—non-brand entities that steal your traffic.
**Implementation:** `DiscoveryEngine` (`backend/app/services/discovery_engine.py`)

### Logic:
*   **Citation Parsing**:
    *   Extracts every URL cited by the AI.
*   **Entity Classification**:
    *   Classifies URLs into: `DIRECT_COMPETITOR` (Salesforce), `PUBLISHER` (Forbes), `FORUM` (Reddit), `DOCS` (GitBook).
*   **The "Invisible" Insight**:
    *   Flags whenever a Reddit Thread or a PDF ranks higher than your Homepage.

**Visual Output**: `InvisibleOpponents` (Leaderboard of Citations).

---

## 5. Revenue Attribution Bridge (The ROI Calculator)
**Goal:** Solve the "Zero-Referral" problem (AI users rarely click links).
**Implementation:** `AttributionBridge` (`backend/app/services/attribution_bridge.py`) + `backend/sql/attribution_correlation.sql`

### Logic:
*   **Signal Correlation (The "Dark Funnel" Solution)**:
    *   Matches a **Positive AI Scan Event** (Timestamp T) + **Geo-Region**.
    *   With a **Direct Traffic Session** (Timestamp T + 5 min) + **Same Region**.
    *   Assigns a "Discovery Score" (0.0 to 1.0) based on time delta.
*   **Zero-Party Data Injection**:
    *   `useAISourceDetector.ts`: React hook that detects empty referrers and reorders the "How did you hear about us?" dropdown to prioritize "ChatGPT/Perplexity".

**Visual Output**: `AIConversionFunnel` (Sankey Diagram: Discovery -> Search -> Lead).

---

## 6. Content Authority Scorer (The Optimizer)
**Goal:** Ensure your content is "Machine-Readable" and provides "Information Gain".
**Implementation:** `ContentAuthorityScorer` (`backend/app/services/content_authority_scorer.py`)

### Logic:
*   **Information Gain**:
    *   Compares your content against the top 10 search results. If you repeat consensus = Low Score. If you add unique data/stats = High Score.
*   **Multimodal Audit**:
    *   **Video**: Checks if transcripts contain "Answer Snippets" (15-sec factual segments).
    *   **Images**: Checks for HTML Table equivalents for data trapped in PNGs.

**Visual Output**: `CitabilityAudit` (Scorecard 0-100).

---

## 7. Community Trust Monitor (The Jury)
**Goal:** Prevent negative Reddit logic from poisoning AI training data.
**Implementation:** `CommunityAuthorityMonitor` (`backend/app/services/community_monitor.py`)

### Logic:
*   **Sentiment Entity Mapping**:
    *   extracts `r/SaaS` or `StackOverflow` threads citing your brand.
    *   Classifies sentiment: "Price Complaint", "Security FUD", "Feature Praise".
*   **Seeding & Correction**:
    *   Identifies "Dead Threads" (old, high-ranking, outdated info).
    *   Generates "Seeding Tasks" for your team to reply/update.

**Visual Output**: `SocialTrustMonitor` (Pulse Chart & Red Alerts).

---

## Summary of Data Flow
1.  **User Config**: Define Brand, Competitors, Personas.
2.  **Simulate**: `PersonaOrchestrator` runs scenarios.
3.  **Capture**: `ScanOrchestrator` gets responses.
4.  **Verify**: `GroundTruthVault` checks facts.
5.  **Analyze**: `EntityTracker` & `DiscoveryEngine` process semantics.
6.  **Correlate**: `AttributionBridge` links to revenue.
7.  **Optimize**: `ActionCenter` generates fixes.

This V6 architecture provides a closed-loop system for managing AI presence.
