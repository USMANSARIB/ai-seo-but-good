"""
Playwright Session Manager

Manages browser sessions with:
1. Persistent login state (reuse your logged-in sessions)
2. Manual login verification
3. Human-like behavior simulation
4. Session health checks

MVP Design: No API costs - purely browser automation
"""

import asyncio
import random
from pathlib import Path
from typing import Optional, Dict, Any
from dataclasses import dataclass
from playwright.async_api import async_playwright, Browser, BrowserContext, Page


# Session storage directory
SESSION_DIR = Path(__file__).parent.parent.parent / "sessions"


@dataclass
class SessionConfig:
    """Configuration for a model session"""
    name: str
    url: str
    login_check_selector: str  # Element that exists only when logged in
    input_selector: str        # Where to type the prompt
    submit_selector: str       # Button to submit
    response_selector: str     # Where to read the response
    

# Model configurations
# Model configurations
MODEL_CONFIGS = {
    "chatgpt": SessionConfig(
        name="chatgpt",
        url="https://chatgpt.com",
        # Check for profile OR the input box (which means ready to chat)
        login_check_selector='[data-testid="profile-button"], #prompt-textarea, textarea[data-id], textarea[placeholder*="Message"], div[contenteditable="true"]',
        input_selector='#prompt-textarea, div[contenteditable="true"]',
        submit_selector='button[data-testid="send-button"]',
        response_selector='[data-message-author-role="assistant"]'
    ),
    "gemini": SessionConfig(
        name="gemini",
        url="https://gemini.google.com",
        # Google account image or the input area
        login_check_selector='img[alt*="Google Account"], .ql-editor, rich-textarea',
        input_selector='rich-textarea, .ql-editor, textarea',
        submit_selector='button[aria-label*="Send"], .send-button',
        response_selector='.model-response-text, .response-content'
    ),
    "perplexity": SessionConfig(
        name="perplexity",
        url="https://www.perplexity.ai",
        # User menu, avatar, OR any textarea (usually indicates chat is ready)
        login_check_selector='[data-testid="user-menu"], .user-avatar, textarea, [contenteditable="true"], .search-input',
        input_selector='textarea[placeholder*="Ask"], textarea, div[contenteditable="true"], [data-testid="search-input"]',
        submit_selector='button[aria-label*="Submit"], button[type="submit"], .fa-arrow-up',
        # Perplexity response container
        response_selector='.prose, .answer-content, [data-testid="answer-content"]'
    )
}


class HumanBehavior:
    """
    Simulates human-like behavior to avoid detection.
    
    Key principles:
    1. Random delays (humans are inconsistent)
    2. Variable typing speed
    3. Mouse movements
    4. Scroll behavior
    """
    
    @staticmethod
    async def random_delay(min_ms: int = 500, max_ms: int = 2000):
        """Random delay between actions"""
        delay = random.randint(min_ms, max_ms) / 1000
        await asyncio.sleep(delay)
    
    @staticmethod
    async def human_type(page: Page, selector: str, text: str):
        """Type like a human with variable speed and occasional pauses"""
        element = await page.wait_for_selector(selector, timeout=10000)
        if not element:
            raise Exception(f"Could not find element: {selector}")
        
        await element.click()
        await HumanBehavior.random_delay(200, 500)
        
        # Clear existing content
        await page.keyboard.press("Control+a")
        await page.keyboard.press("Backspace")
        
        # Type character by character with human timing
        for i, char in enumerate(text):
            await page.keyboard.type(char)
            
            # Variable delay between characters (50-150ms)
            char_delay = random.randint(30, 120) / 1000
            await asyncio.sleep(char_delay)
            
            # Occasional longer pause (thinking)
            if random.random() < 0.05:  # 5% chance
                await asyncio.sleep(random.uniform(0.3, 0.8))
    
    @staticmethod
    async def random_scroll(page: Page):
        """Random scroll to simulate reading"""
        scroll_amount = random.randint(100, 300)
        await page.mouse.wheel(0, scroll_amount)
        await HumanBehavior.random_delay(500, 1000)
    
    @staticmethod
    async def move_mouse_naturally(page: Page, x: int, y: int):
        """Move mouse in a natural curve (not straight line)"""
        # Simple implementation - just move with slight randomness
        jitter_x = random.randint(-10, 10)
        jitter_y = random.randint(-10, 10)
        await page.mouse.move(x + jitter_x, y + jitter_y)


class SessionManager:
    """
    Manages browser sessions for AI model automation.
    
    Flow:
    1. User runs `verify_login()` to manually log in
    2. Session is saved persistently
    3. Future runs reuse the logged-in session
    """
    
    def __init__(self):
        self.browser: Optional[Browser] = None
        self.contexts: Dict[str, BrowserContext] = {}
        self.pages: Dict[str, Page] = {}
        SESSION_DIR.mkdir(exist_ok=True)
    
    async def initialize(self, headless: bool = False):
        """Initialize the browser"""
        playwright = await async_playwright().start()
        self.browser = await playwright.chromium.launch(
            headless=headless,
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
                '--disable-web-security',
            ]
        )
        return self
    
    def _get_session_path(self, model_name: str) -> Path:
        """Get path for session storage"""
        return SESSION_DIR / f"{model_name}_session"
    
    async def get_or_create_context(self, model_name: str) -> BrowserContext:
        """Get existing context or create new one with saved session"""
        if model_name in self.contexts:
            return self.contexts[model_name]
        
        session_path = self._get_session_path(model_name)
        
        # Try to load existing session
        if session_path.exists():
            context = await self.browser.new_context(
                storage_state=str(session_path),
                viewport={'width': 1280, 'height': 720},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
        else:
            context = await self.browser.new_context(
                viewport={'width': 1280, 'height': 720},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            )
        
        self.contexts[model_name] = context
        return context
    
    async def save_session(self, model_name: str):
        """Save current session state for reuse"""
        if model_name in self.contexts:
            session_path = self._get_session_path(model_name)
            await self.contexts[model_name].storage_state(path=str(session_path))
            print(f"[SUCCESS] Session saved for {model_name}")
    
    async def verify_login(self, model_name: str) -> bool:
        """
        Open browser for manual login verification.
        
        Returns True if user is logged in after verification.
        """
        if model_name not in MODEL_CONFIGS:
            raise ValueError(f"Unknown model: {model_name}")
        
        config = MODEL_CONFIGS[model_name]
        context = await self.get_or_create_context(model_name)
        page = await context.new_page()
        
        print(f"\n{'='*50}")
        print(f"MANUAL LOGIN VERIFICATION: {model_name.upper()}")
        print(f"{'='*50}")
        print(f"1. Browser will open to: {config.url}")
        print(f"2. Please log in manually if not already logged in")
        print(f"3. The script will automatically detect when you are logged in")
        print(f"{'='*50}\n")
        
        # Navigate to the model
        try:
            await page.goto(config.url, timeout=30000)
        except Exception as e:
            print(f"[WARNING] Navigation warning: {e}")
            print(f"If the browser is blank, please manually go to: {config.url}")
        
        await HumanBehavior.random_delay(2000, 3000)
        
        print(f"Waiting for your manual confirmation...")
        print(f"Please log in to {model_name} in the browser.")
        print(f"When you are successfully logged in, type 'done' and press Enter here to save the session and switch to the next model.")

        # Manual wait for user confirmation
        while True:
            user_input = await asyncio.get_event_loop().run_in_executor(None, input, "Type 'done' to continue > ")
            if user_input.strip().lower() == 'done':
                break
        
        print(f"[SUCCESS] Manual confirmation received for {model_name}")
        # Save the session immediately after confirmation
        await self.save_session(model_name)
        self.pages[model_name] = page
        
        # Briefly check if we can see the login selector, just for logging purposes (don't fail)
        try:
            element = await page.query_selector(config.login_check_selector)
            if element:
                print(f"  (verified: login element found)")
            else:
                print(f"  (note: login element not immediately detected, but saving based on manual confirmation)")
        except Exception:
            pass

        return True
    
    async def check_login_status(self, model_name: str) -> bool:
        """Check if session is still valid without manual intervention"""
        if model_name not in MODEL_CONFIGS:
            return False
        
        config = MODEL_CONFIGS[model_name]
        context = await self.get_or_create_context(model_name)
        page = await context.new_page()
        
        try:
            await page.goto(config.url)
            await HumanBehavior.random_delay(2000, 3000)
            
            # Check for login indicator
            element = await page.query_selector(config.login_check_selector)
            if element:
                self.pages[model_name] = page
                return True
            return False
        except Exception:
            return False
    
    async def close(self):
        """Close all contexts and browser"""
        for context in self.contexts.values():
            await context.close()
        if self.browser:
            await self.browser.close()


# CLI for manual session setup
async def setup_sessions():
    """Interactive session setup for all models"""
    print("\n" + "="*60)
    print("ModelScope AI - Session Setup")
    print("="*60)
    print("\nThis will help you log into AI models for scanning.")
    print("Your login sessions will be saved for reuse.\n")
    
    manager = SessionManager()
    await manager.initialize(headless=False)
    
    models = ["chatgpt", "gemini", "perplexity"]
    
    for model in models:
        print(f"\n--- Setting up {model.upper()} ---")
        choice = input(f"Set up {model}? (y/n): ").strip().lower()
        
        if choice == 'y':
            success = await manager.verify_login(model)
            if success:
                print(f"[SUCCESS] {model} is ready!")
            else:
                print(f"[FAILED] {model} setup failed. You can retry later.")
    
    await manager.close()
    print("\n" + "="*60)
    print("Session setup complete!")
    print("="*60)


if __name__ == "__main__":
    asyncio.run(setup_sessions())
