
import asyncio
import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).resolve().parent.parent.parent.parent
sys.path.insert(0, str(project_root))

from backend.app.automation.session_manager import SessionManager, MODEL_CONFIGS, HumanBehavior

async def verify_perplexity():
    print("--- VERIFYING PERPLEXITY TYPING ---")
    
    manager = SessionManager()
    await manager.initialize(headless=False)
    
    model = "perplexity"
    
    if not await manager.check_login_status(model):
        print("[X] Perplexity is NOT logged in. Please run session setup first.")
        await manager.close()
        return

    print("[OK] Perplexity is logged in. Launching test...")
    context = await manager.get_or_create_context(model)
    page = await context.new_page()
    
    try:
        url = MODEL_CONFIGS[model].url
        await page.goto(url)
        await asyncio.sleep(3)
        
        # Selectors to try
        input_selectors = [
            'textarea[placeholder*="Ask"]',
            'textarea[placeholder*="Where"]',
            '.search-input',
            'div[contenteditable="true"]',
            '[data-testid="search-input"]',
            'textarea'
        ]
        
        found_selector = None
        input_element = None
        
        print("Scanning for input field...")
        for selector in input_selectors:
            try:
                print(f"Checking: {selector}")
                input_element = await page.wait_for_selector(selector, timeout=2000)
                if input_element and await input_element.is_visible():
                    found_selector = selector
                    print(f"  [OK] Found working selector: {selector}")
                    break
            except Exception:
                pass
                
        if not found_selector:
            print("[X] Could not find any input field!")
        else:
            print(f"Attempting to type 'TEST SCAN' into: {found_selector}")
            
            # Use HumanBehavior.human_type logic
            await HumanBehavior.human_type(page, found_selector, "TEST SCAN")
            
            print("Did it type? (Check browser window)")
            # Wait for user visual confirmation if needed, or just sleep
            await asyncio.sleep(5)
            
            # Check if value is in input (for textarea) or text content (for contenteditable)
            try:
                val = await input_element.input_value()
                print(f"Input value: '{val}'")
            except:
                try:
                    txt = await input_element.inner_text()
                    print(f"Inner text: '{txt}'")
                except:
                    print("Could not read value back.")

    except Exception as e:
        print(f"Error: {e}")
        
    print("Closing in 5 seconds...")
    await asyncio.sleep(5)
    await manager.close()

if __name__ == "__main__":
    asyncio.run(verify_perplexity())
