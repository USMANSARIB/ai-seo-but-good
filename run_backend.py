import sys
import asyncio

# FORCE PROACTOR EVENT LOOP ON WINDOWS (Fixes Playwright Subprocess Error)
if sys.platform == 'win32':
    print("INFO: Enforcing WindowsProactorEventLoopPolicy for Playwright compatibility...")
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

import uvicorn

if __name__ == "__main__":
    print("INFO: Starting SEO Bodyguard Backend (Single Process Mode)...")
    # Disabling reload to ensure the policy we set here is inherited by the loop uvicorn creates
    uvicorn.run("backend.app.main:app", host="0.0.0.0", port=8000, reload=False)
