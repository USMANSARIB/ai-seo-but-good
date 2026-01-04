# Phase 3: Playwright Observation Layer - Documentation

## Overview

The Playwright Observation Layer automates AI model queries for Share of Model analysis. It uses **manual login session persistence** to avoid API costs while maintaining human-like behavior to prevent detection.

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Session Manager                           │
│  - Persistent browser sessions (saved to disk)              │
│  - Manual login verification flow                            │
│  - Session health checks                                     │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                    Model Adapters                            │
│  - ChatGPT Adapter                                          │
│  - Gemini Adapter                                           │
│  - Perplexity Adapter                                       │
└─────────────────────────────────────────────────────────────┘
                              ↓
┌─────────────────────────────────────────────────────────────┐
│                   Scan Orchestrator                          │
│  - Sequential execution (no parallel)                        │
│  - Human-paced delays                                        │
│  - Progress tracking                                         │
│  - Error recovery                                            │
└─────────────────────────────────────────────────────────────┘
```

## Components

### 1. Session Manager (`app/automation/session_manager.py`)

Manages browser sessions with persistent login state.

**Key Features:**
- Sessions saved to `backend/sessions/` directory
- Reuse logged-in sessions across runs
- Manual login verification flow
- Health check for session validity

**Usage:**
```python
from app.automation import SessionManager

manager = SessionManager()
await manager.initialize(headless=False)

# Manual login verification
await manager.verify_login("chatgpt")  # Opens browser for login

# Session is now saved and reusable
```

### 2. Model Adapters (`app/automation/model_adapters.py`)

Individual adapters for each AI model that handle:
- Input field detection
- Prompt submission
- Response completion detection
- Response text extraction

**Supported Models:**
| Model | Adapter | Notes |
|-------|---------|-------|
| ChatGPT | `ChatGPTAdapter` | chatgpt.com |
| Gemini | `GeminiAdapter` | gemini.google.com |
| Perplexity | `PerplexityAdapter` | perplexity.ai |

### 3. Human Behavior Simulation

Built into every interaction:

```python
class HumanBehavior:
    @staticmethod
    async def random_delay(min_ms, max_ms):
        """Random delay between actions"""
    
    @staticmethod
    async def human_type(page, selector, text):
        """Type with variable speed, occasional pauses"""
    
    @staticmethod
    async def random_scroll(page):
        """Natural scrolling behavior"""
```

**Timing Parameters:**
- Character typing: 30-120ms per character
- 5% chance of "thinking pause" (300-800ms)
- Delay between prompts: 5-10 seconds
- Delay between model switches: 10-20 seconds

### 4. Scan Orchestrator (`app/automation/scan_orchestrator.py`)

Coordinates full scanning workflow.

**Configuration:**
```python
ScanConfig(
    models=["chatgpt", "gemini", "perplexity"],
    max_prompts=50,
    delay_between_prompts_ms=(5000, 10000),
    delay_between_models_ms=(10000, 20000),
    retry_count=3,
    timeout_per_prompt_ms=120000
)
```

## Setup Guide

### Step 1: Install Playwright
```bash
cd backend
pip install playwright
playwright install chromium
```

### Step 2: Set Up Login Sessions
```bash
cd backend
python -m app.automation.setup_sessions
```

This will:
1. Open a browser for each model
2. Let you log in manually
3. Save the session for reuse

### Step 3: Verify Sessions
```python
from app.automation import SessionManager

manager = SessionManager()
await manager.initialize()

# Check if sessions are valid
status = await manager.check_login_status("chatgpt")
print(f"ChatGPT: {'Ready' if status else 'Not logged in'}")
```

## API Endpoints

### POST `/scan/start`
Start a new scan with generated prompts.

### GET `/scan/status/{job_id}`
Get scan progress and results.

### POST `/sessions/setup/{model}`
Trigger manual login for a model.

### GET `/sessions/status`
Check login status for all models.

## Safety & Constraints

### Rate Limiting
- **1 query per 5-10 seconds** per model
- **Max 50 prompts** per scan
- **No parallel sessions** (sequential only)

### Human Behavior
- Variable typing speed
- Random delays between actions
- Occasional "thinking" pauses
- Natural scrolling

### Session Management
- Sessions persist across restarts
- Auto-check session validity
- Graceful handling of expired sessions

### Error Handling
- 3 retry attempts per prompt
- Exponential backoff on failures
- Detailed error logging
- Scan continues on individual failures

## Testing

### Unit Test (Dry Run)
```bash
cd backend
python -m pytest tests/test_automation.py -v
```

### Live Test (Requires Sessions)
```bash
cd backend
python -m app.automation.scan_orchestrator
```

## File Structure

```
backend/
├── app/
│   └── automation/
│       ├── __init__.py
│       ├── session_manager.py    # Session persistence
│       ├── model_adapters.py     # Model-specific logic
│       ├── scan_orchestrator.py  # Workflow coordination
│       └── setup_sessions.py     # CLI setup tool
├── sessions/                     # Saved login sessions
│   ├── chatgpt_session/
│   ├── gemini_session/
│   └── perplexity_session/
└── tests/
    └── test_automation.py
```

## Known Limitations (MVP)

1. **UI Changes**: Model UIs may change; selectors might need updates
2. **CAPTCHA**: Manual intervention required if CAPTCHA appears
3. **Rate Limits**: May hit rate limits with heavy usage
4. **Session Expiry**: Sessions may expire; re-login required

## Migration Path

When official APIs become available:
1. Replace adapters with API clients
2. Keep extraction/SoM logic unchanged
3. Remove browser automation code

The architecture is designed for this transition.
