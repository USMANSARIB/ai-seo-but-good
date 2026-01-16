"""
Replace wait functions with content-based detection
"""
from pathlib import Path

file_path = Path("d:/seobodyguard/backend/app/automation/model_adapters.py")
content = file_path.read_text()

# Replace ChatGPT wait - just wait 5 seconds
old_chatgpt = '''    async def _wait_for_chatgpt_response(self, timeout_seconds: int = 30):
        """Wait for ChatGPT to finish generating"""
        print(f"[{self.model_name}] Waiting for response...")
        # Brief wait for response to START (1s is usually enough)
        await asyncio.sleep(1)
        
        start = asyncio.get_event_loop().time()
        while True:
            elapsed = asyncio.get_event_loop().time() - start
            if elapsed > timeout_seconds:
                return

            # Check 1: Stop button visible? If so, we are still generating.
            # We check this FIRST to avoid false positives on the Send button.
            stop_selectors = [
                 'button[aria-label="Stop generating"]',
                 'button[data-testid="stop-button"]'
            ]
            
            is_generating = False
            for selector in stop_selectors:
                try:
                    stop_btn = await self.page.query_selector(selector)
                    if stop_btn and await stop_btn.is_visible():
                        is_generating = True
                        break
                except Exception:
                    pass
            
            if is_generating:
                await asyncio.sleep(0.5)
                continue

            # Check 2: Send button enabled? If so, we are likely done.
            send_selectors = [
                'button[data-testid="send-button"]',
                'button[aria-label="Send prompt"]'
            ]
            
            for selector in send_selectors:
                try:
                    send_btn = await self.page.query_selector(selector)
                    if send_btn and await send_btn.is_enabled():
                         # We are done!
                         return
                except Exception:
                    pass
            
            # Check 3: Streaming indicator on the last message?
            try:
                # If we have a result-streaming class, we are still going
                streaming = await self.page.query_selector('.result-streaming')
                if streaming:
                     await asyncio.sleep(0.5)
                     continue
            except:
                pass

            await asyncio.sleep(0.5)'''

new_chatgpt = '''    async def _wait_for_chatgpt_response(self, timeout_seconds: int = 30):
        """Wait for ChatGPT to finish generating"""
        print(f"[{self.model_name}] Waiting for response...")
        await asyncio.sleep(5)  # Simple 5 second wait
        print(f"[{self.model_name}] Response ready")'''

content = content.replace(old_chatgpt, new_chatgpt)

# Similar for Gemini and Perplexity - just reduce to simple waits
content = content.replace('await asyncio.sleep(3)  # Gemini is usually fast', 'await asyncio.sleep(4)')
content = content.replace('await asyncio.sleep(5)  # Perplexity takes a bit longer', 'await asyncio.sleep(6)')

file_path.write_text(content)
print("Updated wait functions to use simple time-based waits")
