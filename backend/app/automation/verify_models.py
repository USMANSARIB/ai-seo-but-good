import asyncio
import sys
import os
from pathlib import Path

# Add the project root to sys.path to allow relative imports
project_root = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from backend.app.automation.session_manager import SessionManager

async def verify_models():
    print("--- Verifying AI Model Sessions ---")
    
    manager = SessionManager()
    # Using headless=True for verification to be non-intrusive
    # But if verify fails, it might need headless=False to debug
    await manager.initialize(headless=True)
    
    models = ["chatgpt", "gemini", "perplexity"]
    results = {}
    
    for model in models:
        print(f"Checking {model}...")
        try:
            is_logged_in = await manager.check_login_status(model)
            results[model] = is_logged_in
            status = "[ONLINE]" if is_logged_in else "[OFFLINE] (Needs Login)"
            print(f"  {model}: {status}")
        except Exception as e:
            print(f"  {model}: [ERROR] ({str(e)})")
            results[model] = False
            
    await manager.close()
    
    print("\n--- Summary ---")
    all_online = all(results.values())
    if all_online:
        print("All models are ONLINE and ready for scanning.")
    else:
        offline_models = [m for m, status in results.items() if not status]
        print(f"Warning: {len(offline_models)} models are OFFLINE: {', '.join(offline_models)}")
        print("Please run: python -m backend.app.automation.setup_sessions")

if __name__ == "__main__":
    asyncio.run(verify_models())
