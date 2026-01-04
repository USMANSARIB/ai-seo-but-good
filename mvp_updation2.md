---

ModelScope AI

Causal Overlay & Live Transition Specification

Version: v1.0 (Non-Breaking, Read-Only)
Applies to: Current Hybrid MVP (Mocked + Real)


---

0. DESIGN INTENT (WHY THIS EXISTS)

The Causal Overlay exists to:

> Explain observed model recommendations without altering them.



It is NOT responsible for:

improving rankings

changing SoM

rewriting content

influencing models directly


It is a diagnostic + explanatory layer only.


---

1. NON-NEGOTIABLE SYSTEM RULES

These rules override all feature requests.


---

RULE 1 — Core Metrics Are Immutable

The following must never be modified by overlay logic:

Share of Model (SoM)

Brand ranking positions

Recommendation strength scores

Historical scan snapshots


Overlay outputs cannot:

reweight

re-score

reinterpret

normalize


They may only observe and explain.


---

RULE 2 — Additive-Only Data Flow

Overlay logic:

reads from existing tables

writes only to new overlay tables

never overwrites core scan data


If a feature requires mutation → out of scope.


---

RULE 3 — Deterministic Only (v1)

Overlay logic must be:

rule-based

repeatable

explainable


No:

embeddings

probabilistic ML

“AI guessed that…”


This preserves trust and debuggability.


---

RULE 4 — Explanatory Tagging (Legal + UX Safety)

Every overlay output must include:

"classification": "explanatory_not_authoritative"

This is mandatory.


---

2. CLEAR FEATURE SCOPE

INCLUDED (Overlay v1)

✅ Information Gain Analysis
✅ Structural Bias Detection
✅ Narrative Source Attribution
✅ Ingestion Readiness Signals
✅ Suggested format types (not content)
✅ Per-model explanations (GPT, Gemini, Perplexity)


---

EXCLUDED (Explicitly)

❌ Content rewriting
❌ CMS publishing
❌ External outreach
❌ Knowledge graph editing
❌ Model feedback loops
❌ Ranking optimization claims

If it changes the outside world → not allowed.


---

3. DATA CONTRACT (WHAT OVERLAY CAN READ)

Overlay is read-only.


---

3.1 Scan Metadata

{
  "scan_id": "uuid",
  "org_id": "uuid",
  "model": "gpt | gemini | perplexity",
  "prompt": "Best CRM for small teams",
  "intent_weight": 0.85
}


---

3.2 Core Extraction Output

{
  "ranked_recommendations": [
    {
      "brand": "Competitor A",
      "position": 1,
      "sentiment": "neutral",
      "citations": ["url1", "url2"]
    }
  ]
}


---

3.3 Cached Citation Content

{
  "url": "https://example.com/pricing",
  "text": "...",
  "html": "<html>...</html>",
  "fetched_at": "2026-01-04"
}

Overlay must not fetch new content.


---

4. OVERLAY ENGINES (FEATURE + LOGIC)

Each engine runs per model, per scan.


---

ENGINE 1 — Information Gain Detector

PURPOSE

Explain why a competitor provided more decision-relevant information.


---

LOGIC RULES

Information Gain is comparative, not absolute.


---

IG-1: Numeric Density

Detect:

prices

percentages

limits

quantities


if sentence contains digit OR currency symbol:
  numeric_fact_count += 1


---

IG-2: Temporal Specificity

Detect:

years (2024, 2025)

“updated”, “latest”, “as of”


if regex(year or freshness term):
  temporal_signal += 1


---

IG-3: Procedural Depth

Detect:

ordered lists

step markers


if <ol> OR "Step [0-9]":
  procedural_structure = true


---

OUTPUT

{
  "engine": "information_gain",
  "competitor": "Competitor A",
  "signals": {
    "numeric_facts": 5,
    "temporal_signals": 2,
    "procedural_depth": true
  },
  "explanation": "Competitor content contains higher factual density and step-based guidance."
}


---

HARD LIMITS

❌ No “better”
❌ No “correct”
❌ No ranking claims


---

ENGINE 2 — Structural Bias Analyzer

PURPOSE

Detect formatting patterns favored by LLMs.


---

STRUCTURE SIGNALS

Signal	Detection

Table	<table> present
FAQ	“FAQ” heading OR Q/A regex
Lists	>5 <li> elements
Definitions	“X is …” early in page
Comparisons	“vs”, “compared to”



---

OUTPUT

{
  "engine": "structural_bias",
  "detected": ["table", "definition", "steps"],
  "note": "Structured formats are frequently cited in AI recommendations."
}

No weighting. Presence only.


---

ENGINE 3 — Narrative Attribution Mapper

PURPOSE

Trace where brand traits come from.


---

INPUT

Trait already detected by core system:

{ "trait": "Ease of Use" }


---

LOGIC

scan citation texts

detect phrase clusters

count repetition across sources


if phrase appears ≥3 times across ≥2 sources:
  mark as narrative_origin


---

OUTPUT

{
  "engine": "narrative_attribution",
  "trait": "Ease of Use",
  "sources": ["urlA", "urlB"],
  "phrases": ["easy setup", "simple onboarding"]
}


---

IMPORTANT

This explains association, not intent.


---

ENGINE 4 — Ingestion Readiness Heuristics

PURPOSE

Estimate how ingestible content is to LLMs.


---

SIGNALS

Signal	Rule

Freshness	<12 months
Schema	FAQ / Article schema
Structure	≥2 formats
Entity clarity	Consistent naming



---

LOGIC

score = count(signals)
if score <=1 → LOW
if score 2-3 → MEDIUM
if score ≥4 → HIGH


---

OUTPUT

{
  "engine": "ingestion_readiness",
  "level": "Medium",
  "reasons": [
    "No FAQ schema detected",
    "Limited structured sections"
  ]
}


---

5. SUGGESTED FIX FORMAT GENERATOR (SAFE)

PURPOSE

Guide users without acting.


---

RULES

❌ No copy generation

❌ No wording

❌ No publishing


Only format types.


---

LOGIC

If gaps detected:

{
  "suggested_formats": [
    "FAQ section (3–5 questions)",
    "Comparison table",
    "Definition block"
  ]
}


---

REQUIRED UI COPY

> “These are structural format suggestions, not content changes.”




---

6. FRONTEND RULES (NON-BREAKING)


---

6.1 Routing Rules

Route	Mode

/demo/dashboard	Static demo
/app/dashboard	Live data
/app/analysis	Overlay (Beta)


Demo never reads live DB.


---

6.2 Language Constraints

Allowed:

“Likely influenced by…”

“Associated with…”

“Observed pattern…”


Forbidden:

“Caused by…”

“Guaranteed improvement”

“Model prefers because…”



---

6.3 UI Placement

Overlay appears only in: “Why the Model Chose Them (Beta)”

Never replace SoM KPIs.


---

7. FAILURE & ROLLBACK RULES

If overlay fails:

Scan still completes

Dashboard still loads

Overlay tab hidden

No cascading failure



---

8. INTERNAL SYSTEM PROMPT (CAN BE USED DIRECTLY)

You are an explanatory analysis engine.
You do not rank, score, or optimize.
You only identify observable patterns in structure,
information density, and narrative repetition
that may influence large language model recommendations.

All outputs must be factual, conservative,
and explicitly non-authoritative.


---

9. FINAL VALIDATION CHECKLIST (BEFORE SHIPPING)

[ ] Core metrics unchanged

[ ] Demo dashboard intact

[ ] Overlay tagged explanatory

[ ] No external mutations

[ ] No ML inference

[ ] Clear user disclaimers



---

ONE-LINE MENTAL MODEL (KEEP THIS)

> Core = truth
Overlay = explanation
Future = influence




--