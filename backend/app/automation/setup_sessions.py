"""
CLI Tool for Session Setup

Run this to set up login sessions for AI models.
Your sessions will be saved and reused for scanning.

Usage:
    python -m app.automation.setup_sessions
"""

import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from backend.app.automation.session_manager import SessionManager


async def main():
    print("""
    ************************************************************
             ModelScope AI - Session Setup Wizard
    ************************************************************
      This tool helps you log into AI models for scanning.
      Your sessions will be saved and reused automatically.

      IMPORTANT:
      - A browser window will open for each model
      - Log in manually with your account
      - Type 'done' in this terminal when you are ready
      - The script will then save the session and move to the next model
    ************************************************************
    """)
    
    manager = SessionManager()
    await manager.initialize(headless=False)
    
    models = ["chatgpt", "gemini", "perplexity"]
    results = {}
    
    print("\nAvailable models:")
    for i, model in enumerate(models, 1):
        print(f"  {i}. {model}")
    
    print("\nWhich models do you want to set up?")
    print("Enter numbers separated by comma (e.g., '1,2') or 'all':")
    
    choice = input("> ").strip().lower()
    
    if choice == 'all':
        selected = models
    else:
        try:
            indices = [int(x.strip()) - 1 for x in choice.split(',')]
            selected = [models[i] for i in indices if 0 <= i < len(models)]
        except Exception:
            print("Invalid input. Setting up all models.")
            selected = models
    
    for model in selected:
        print(f"\n{'-'*50}")
        print(f"Setting up: {model.upper()}")
        print(f"{'-'*50}")
        
        success = await manager.verify_login(model)
        results[model] = success
        
        if success:
            print(f"[SUCCESS] {model} session saved successfully!")
        else:
            print(f"[FAILED] {model} setup failed. You can retry later.")
    
    await manager.close()
    
    # Summary
    print(f"\n{'='*50}")
    print("SETUP SUMMARY")
    print(f"{'='*50}")
    
    for model, success in results.items():
        status = "READY" if success else "NOT CONFIGURED"
        print(f"  {model}: {status}")
    
    ready_count = sum(1 for v in results.values() if v)
    print(f"\n{ready_count}/{len(results)} models ready for scanning.")
    
    if ready_count > 0:
        print("\nYou can now run scans! Your sessions are saved.")
        print("To scan: use the /scan/start API endpoint or CLI.")


if __name__ == "__main__":
    asyncio.run(main())
