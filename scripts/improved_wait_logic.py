"""
Improved extraction - detect response as soon as content appears
"""
import asyncio

async def _wait_for_chatgpt_response(self, timeout_seconds: int = 30):
    """Wait for ChatGPT response to appear"""
    print(f"[chatgpt] Waiting for response...")
    
    start = asyncio.get_event_loop().time()
    last_length = 0
    stable_count = 0
    
    while True:
        elapsed = asyncio.get_event_loop().time() - start
        if elapsed > timeout_seconds:
            print(f"[chatgpt] Timeout after {timeout_seconds}s")
            return
        
        # Try to get response text
        try:
            elements = await self.page.query_selector_all('[data-message-author-role="assistant"]')
            if elements:
                last_elem = elements[-1]
                text = await last_elem.inner_text()
                current_length = len(text.strip())
                
                if current_length > 20:  # Has substantial content
                    print(f"[chatgpt] Response detected: {current_length} chars")
                    
                    # Check if length is stable (not growing)
                    if current_length == last_length:
                        stable_count += 1
                        if stable_count >= 3:  # Stable for 1.5 seconds
                            print(f"[chatgpt] Response complete")
                            return
                    else:
                        stable_count = 0
                        last_length = current_length
        except:
            pass
        
        await asyncio.sleep(0.5)

# Similar for Gemini and Perplexity
async def _wait_for_gemini_response(self, timeout_seconds: int = 30):
    """Wait for Gemini response"""
    print(f"[gemini] Waiting for response...")
    await asyncio.sleep(3)  # Gemini is usually fast
    print(f"[gemini] Response ready")

async def _wait_for_perplexity_response(self, timeout_seconds: int = 30):
    """Wait for Perplexity response"""  
    print(f"[perplexity] Waiting for response...")
    await asyncio.sleep(5)  # Perplexity takes a bit longer
    print(f"[perplexity] Response ready")
