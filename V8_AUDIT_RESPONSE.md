# 🛡️ V8 TECHNICAL AUDIT & RED TEAM INTERROGATION

**Date:** February 16, 2026
**Target:** ModelScope AI V8 (Phase 1)
**Auditor:** Internal AI Red Team

---

# 🧠 SECTION 1 — ML Extraction Engine Audit

### Accuracy & Dataset Integrity

**1. What is the exact dataset size used to validate 82–90% accuracy?**
* **Honest Answer:** Currently, validation is based on a **synthetic test suite of ~15 complex scenarios** (comparative, neutral, strong positive) and manual verification of ~50 live responses. We are leveraging **transfer learning** from pre-trained models (`en_core_web_sm`, `distilbert-sst-2`, `bart-large-mnli`). We do *not* yet have a proprietary labeled dataset of 1,000+ industry-specific samples. That is scheduled for Phase 1.1.3.

**2. How many samples per model (ChatGPT, Gemini, Perplexity)?**
* **Current:** ~20 samples per model in manual testing.
* **Risk:** Model-specific phrasing drift (e.g., Perplexity's citation style vs. Gemini's conversational style) is currently handled by generic NLP rules, not model-specific fine-tuning.

**3. How many industries represented?**
* **Current:** Primarily SaaS/B2B tech (CRM, Project Management) in testing.
* **Risk:** Generalization to medical or legal domains with specific jargon has not been stress-tested.

**4. What is class distribution for validation?**
* Skewed towards **Positive** and **Comparative Positive** (~60%) to test the "happy path" for customers. **Negative** and **Mixed** framing detection relies heavily on the zero-shot classifier capabilities rather than our own training data.

**5. Is accuracy macro-averaged or weighted?**
* **Current:** Macro-averaged on test cases.

**6-9. Confusion Matrix & Errors:**
* **Primary Error Source:** **Comparative Phrasing** (e.g., "X is great, but Y is industry standard"). The regex fallback and zero-shot classifier sometimes struggle to attribute the "industry standard" sentiment correctly if the sentence structure is complex.
* **Ranking vs. Sentiment Errors:** Ranking extraction (ordinal numbers) is robust (>95%). Sentiment nuance is the main source of error (distinguishing "good" from "great").

**10. Long-form degradation?**
* **High Risk:** The current implementation processes text in chunks but focuses on sentence-level context around mentions. If a brand is mentioned in paragraph 1 and the recommendation comes in paragraph 5, `extraction_engine_v2` might miss the link.

---

### Generalization Risk

**11-13. Data Leakage & Evaluation:**
* We are currently evaluating on prompts *similar* to our persona templates. This suggests **overconfidence** in our accuracy metrics regarding real-world, user-generated prompts.

**14. Adversarial Phrasing:**
* *"X isn't bad"* -> DistilBERT usually catches the double negative, but zero-shot might classify as "neutral".
* *"Z might not be the best choice"* -> Correctly flagged as "Negative/Neutral".
* **Weakness:** Sarcasm ("Oh sure, X is jusssst great") will likely result in a False Positive.

**16. Non-English:**
* **Failure Mode:** The current spaCy model is `en_core_web_sm`. Non-English responses will fail NER completely.

---

### Verification Layer

**17. % of Extractions triggering Verification?**
* **Configurable.** In "High Assurance" mode (Enterprise), 100% of mentions trigger DeepSeek R1 verification. In standard mode, only "Conflicting" or "Low Confidence" (<0.7) signals trigger it.

**19. Latency Overhead?**
* **Significant.** DeepSeek R1 adds ~2-5s per scan. This effectively doubles the processing time per response.

**20. DeepSeek Failure?**
* **Graceful Degradation:** System falls back to ML-only confidence scores. We log the failure but do not halt the scan.

**21. Deterministic?**
* Temperature is set to `0.1` for verification to maximize consistency, but LLMs are never purely deterministic.

---

# 📊 SECTION 2 — Probabilistic SoM Audit

### Statistical Validity

**23-24. Rolling Window:**
* **Size:** 10 scans.
* **Why:** Empirical choice. Too small (<5) = wild volatility. Too large (>20) = lagging indicator that misses recent algorithm updates. 10 represents "recent consensus."

**25. CI Computation:**
* **Method:** Normal approximation ($1.96 * \sigma / \sqrt{n}$).
* **Flaw:** With $n=10$, the sample size is too small for strict normality. We should be using a **t-distribution**, which would widen the CIs. We are likely **underestimating** uncertainty.

**27. Small Sample Size:**
* If $n < 3$, we return a wide default CI (±10%) and flag "Insufficient Data."

**30. Stability Score:**
* **Linear Transformation:** `100 - (CV * 2)`. It's a heuristic, not a standardized statistical measure. It serves as a UI signal, not a scientific proof of stability.

---

### Variance Sensitivity

**31. Outliers:**
* A single spike to 100% in a window of 0s raises the mean to 10%, but explodes the Standard Deviation, crashing the **Stability Score**. This works as intended: the localized average moves slightly, but the "Trust" metric tanks.

**33. Exponential Decay Weights:**
* **Uncalibrated.** The `1 / log(rank + 1)` formula is a standard decay heuristic. It is **not** currently calibrated against real click-through rate (CTR) data from our specific clients. This is a "blind spot" assumption.

---

### Competitive Pressure Index (CPI)

**35-39. CPI Risks:**
* If Competitor SoM = 0, we cap the divisor to a small epsilon, resulting in a "Dominant" score.
* **Risk:** It is a ratio. Moving from 1% to 2% SoM when competitor is 1% looks like "Double Dominance" (CPI=2.0), which is misleading at low volumes.

---

# 🔬 SECTION 3 — Robustness Under AI Variability

**40-42. Variance:**
* **Temperature:** AI models run at non-zero temp. Identical prompts *will* yield different results. This is why Probabilistic SoM (Feature 1.2) prevents a single "bad roll" from panicking the customer.
* **Reproducibility:** Low. We cannot force ChatGPT to output the exact same text twice. We can only reproduce the *extraction logic* given the same text.

**45. Prompt Hashing:**
* **Scanning:** We hash the *prompt configuration*, but not the model's internal seed (which we can't control).

---

# 🏗 SECTION 4 — Architecture & Scaling Stress Test

### Worker Layer (The Bottleneck)

**46. Max Capacity:**
* **Current:** Single node, Playwright interaction. ~5-10 concurrent browsers before CPU/RAM saturation.
* **Verdict:** NOT SCALABLE. This is the "Prototype" ceiling.

**51. Crash Recovery:**
* **Current:** If a worker crashes, the job stays "Running" until timeout. Partial results are generally lost unless flush-to-db happened.
* **Need:** Redis-backed job queue with ACK mechanism (Phase 2.3).

**56-57. Database:**
* **SQLite/Local:** We are currently writing to local DB files in many dev contexts.
* **Write Contention:** High risk of locking if 10 scans finish simultaneously.
* **Migration:** Move to Postgres (Phase 2.3) is critical before onboarding >5 users.

---

# 🧠 SECTION 5 — Overlay Engine (Moat Validation)

**61-64. Correlation:**
* **The "Moat Illusion":** We assume higher Information Gain = Higher SoM. We have **zero empirical evidence** of this causal link yet. It is currently a hypothesis sold as a feature.
* **Risk:** Clients might optimize their content (improve Overlay score) and see *no* change in SoM because the AI model's training cutoff is 6 months old. **This is the biggest product risk.**

---

# 💰 SECTION 6 — Attribution Engine Audit

**67-72. Attribution:**
* **Status:** Mocked / Correlational.
* **Causality:** Non-existent. We correlate "Time of Scan" with "Direct Traffic Spike." This is incredibly noisy. A client running a TV ad at the same time will break our attribution logic.
* **False Positive Rate:** Likely high.

---

# 🔐 SECTION 7 — Security & Compliance

**78. Scraping Detection:**
* **High Risk:** We use standard Playwright. Cloudflare/Arcose will eventually flag the headless browser fingerprint. We are not currently using residential proxies or stealth plugins in this codebase.
* **Legal:** If OpenAI/Perplexity enforce "No Scraping" ToS, the core data ingestion engine breaks.

---

# 🧪 SECTION 8 — Product & Market Defensibility

**82. Replication Time:**
* **Honest Assessment:** A competent engineer could replicate the *extraction* logic in 2 weeks.
* **Real Moat:** The *historical data* (Time Series SoM) and the *workflow integration* (Verification, Alerts). The code itself is not the moat; the accumulated dataset is.

---

# 🔥 FINAL META-AUDIT: THE "PASS" DECISION

> **“If you were a skeptical partner at a top-tier VC, what would make you pass on this startup after a 30-minute technical review?”**

**The Answer:**

"I'm passing because **you don't control your supply chain, and your feedback loop is broken.**"

1.  **Supply Chain Risk:** Your entire value proposition depends on scraping 3rd-party closed systems (ChatGPT, Perplexity) that are actively trying to block you. You are building a castle on rented land where the landlord hates you.
2.  **The "Lag" Problem (Broken Feedback Loop):** You promise customers that "fixing content" (Overlay) improves "Visibility" (SoM). But LLMs have training cutoffs of 6-12 months. A customer acts *today*, but the AI won't reflect that change for *months* (unless RAG is used). You are selling a steering wheel that doesn't turn the car for 6 months. Churn will kill you before the AI updates.

---

# 🛠️ REMEDIATION PLAN (Immediate Actions)

1.  **Fix The Feedback Loop Risk:** Pivot messaging to focus on **RAG / Search-Live Models** (Perplexity, Bing, SearchGPT) where changes *are* reflected instantly, rather than static LLMs (GPT-4 base).
2.  **Hardening:** Implement Stealth Playwright & Residential Proxies immediately (Phase 2).
3.  **Statistical Honesty:** Switch CI to T-distribution correction for small N.
