import asyncio
import sys
from pathlib import Path

# Add project root
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

from backend.app.automation.session_manager import SessionManager
from backend.app.automation.model_adapters import get_adapter

async def debug_extraction():
    print("=== EXTRACTION DEBUGGER ===\n")
    
    manager = SessionManager()
    await manager.initialize(headless=False)
    
    # Test with ChatGPT and Perplexity
    for model in ["chatgpt", "perplexity"]:
        print(f"\n--- Testing {model.upper()} ---")
        
        # Check if logged in
        if not await manager.check_login_status(model):
            print(f"[!] {model} not logged in. Skipping.")
            continue
        
        page = manager.pages[model]
        adapter = get_adapter(page, model)
        
        # Send a simple test prompt
        print(f"Sending prompt: 'What is 2+2?'")
        response = await adapter.send_prompt("What is 2+2?")
        
        # Screenshot after response
        screenshot_path = f"debug_{model}_response.png"
        await page.screenshot(path=screenshot_path)
        print(f"Screenshot saved: {screenshot_path}")
        
        # Show results
        print(f"Success: {response.success}")
        print(f"Response length: {len(response.response_text)} chars")
        print(f"Response preview: {response.response_text[:200]}")
        
        if not response.success:
            print(f"Error: {response.error_message}")
        
        # Wait a bit
        await asyncio.sleep(3)
    
    await manager.close()
    print("\n=== DEBUGGER COMPLETE ===")

if __name__ == "__main__":
    asyncio.run(debug_extraction())
