# Settings Page Update Summary - V7 Alignment

**Date:** 2026-01-20  
**Status:** ✅ COMPLETE

---

## Changes Made

### 1. Frontend Settings (`frontend/app/settings/page.tsx`)

#### **State Updates:**
- ✅ Removed deprecated: `depth`, `frequency`
- ✅ Updated model names: `gpt4` → `chatgpt` (matches actual implementation)
- ✅ Removed unsupported: `claude: false`
- ✅ Added: `strategySize` (controls DeepSeek prompt generation count)
- ✅ Updated: `promptsPerModel` default from `10` → `50`

#### **UI Updates:**

**Scanning Section:**
- **Target AI Models**
  - Grid changed from 2-column → 1-column for better readability
  - Added model descriptions (e.g., "OpenAI GPT-4 / GPT-4o")
  - Proper labels: ChatGPT, Gemini, Perplexity
  
- **Strategy Generation** (NEW)
  - Slider: 10-200 prompts (step: 10)
  - Default: 50
  - Explanation: "DeepSeek will generate this many buyer-intent prompts during onboarding"
  
- **Execution Limits (Testing)** (RENAMED from "Prompts Per Model")
  - Slider: 1-200 prompts
  - Dynamic max based on `strategySize`
  - Explanation: "Limit execution for testing. Set to max to run full strategy"
  
- **Removed:**
  - ❌ Analysis Depth (Standard/Deep) - this is now controlled by strategySize
  - ❌ Auto-Scan Frequency (Manual/Weekly/Daily) - feature not implemented in V7

- **Added Warning:**
  - Yellow notice: "After changing settings, regenerate your strategy from the onboarding page to apply new prompt counts."

---

### 2. Backend Settings (`backend/app/main.py`)

**Already Supports:**
- ✅ `PUT /settings` endpoint saves `scanConfig` to `Organization.settings` JSON field
- ✅ `POST /scan/start` reads `settings.promptsPerModel` or `settings.limit` to cap execution
- ✅ Frontend passes `sampleSize` to `POST /onboarding/strategy/preview`

**New Flow Confirmed:**
```
Settings Page → Save scanConfig.strategySize → Organization.settings
Onboarding → PreFilledForm reads default (50) or user selection
Strategy Preview → Passes sample_size to DeepSeek
Strategy Confirm → Saves N prompts to DB
Scan Start → Reads settings.promptsPerModel to limit execution
```

---

## Current Feature Alignment

### ✅ **Working Features:**
1. **Strategy-First Workflow** 
   - DeepSeek generates prompts based on brand analysis
   - User reviews/reorders in StrategyReview.tsx
   - Prompts saved to DB and executed across all models

2. **Model Selection**
   - ChatGPT, Gemini, Perplexity (actual supported models)
   - Toggle on/off in settings
   - All enabled models receive same strategy prompts

3. **Execution Control**
   - `strategySize`: Controls how many prompts DeepSeek generates (10-200)
   - `promptsPerModel`: Limits execution during testing (1-strategySize)

### ❌ **Deprecated/Removed:**
- Analysis Depth (replaced by strategySize)
- Auto-Scan Frequency (not implemented in V7)
- Claude support (not configured in session_manager.py)
- GPT-4 naming (updated to ChatGPT for clarity)

---

## User Workflow

### **Scenario 1: New User**
1. Go to `/settings` → Set `strategySize = 100`
2. Go to `/onboarding` → Enter website
3. PreFilledForm shows: "PROMPTS TO GENERATE: 50 (Standard)" dropdown
4. Select "100 (Thorough)" → Matches settings
5. DeepSeek generates 100 prompts
6. Review → Confirm → 100 prompts saved to DB
7. Go to `/scan` → All 100 prompts execute (or limited by `promptsPerModel`)

### **Scenario 2: Testing Mode**
1. Settings: `strategySize = 50`, `promptsPerModel = 10`
2. Onboarding: Generate 50 prompts
3. Scan: Only first 10 execute (for testing)
4. Settings: Change `promptsPerModel = 50`
5. Next scan: All 50 execute

---

## Technical Notes

### **scanConfig JSON Schema:**
```json
{
  "models": {
    "chatgpt": true,
    "gemini": true,
    "perplexity": true
  },
  "promptsPerModel": 50,  // Execution limit
  "strategySize": 50      // Generation limit
}
```

### **Database Flow:**
```
Organization.settings (scanConfig)
   ↓
PreFilledForm (reads strategySize as default)
   ↓
DeepSeek generates N prompts
   ↓
Prompt table (is_active=True)
   ↓
Scan reads settings.promptsPerModel for limit
   ↓
Executes across enabled models
```

---

## Testing Checklist

- [ ] Open `/settings`
- [ ] Change `strategySize` to 100
- [ ] Change `promptsPerModel` to 20
- [ ] Save → Verify no errors
- [ ] Go to `/onboarding`
- [ ] Generate strategy with 100 prompts
- [ ] Confirm → Check DB has 100 active prompts
- [ ] Go to `/scan` → Start scan
- [ ] Verify only 20 prompts execute (from logs)
- [ ] Go back to settings → Set `promptsPerModel` to 100
- [ ] Run scan again → All 100 execute

---

## Future Enhancements

1. **Auto-Scan Scheduling** (if implemented later)
   - Add back frequency selector
   - Create cron worker to trigger scans

2. **Strategy Regeneration Button**
   - Add to settings: "Regenerate Strategy Now" 
   - Preserves brand info, re-runs DeepSeek

3. **Model-Specific Limits**
   - Allow different limits per model
   - E.g., ChatGPT: 50, Gemini: 30

---

**Summary:** Settings page now accurately reflects V7's strategy-driven architecture with DeepSeek, removes deprecated options, and clearly explains the distinction between strategy generation size and execution limits.
