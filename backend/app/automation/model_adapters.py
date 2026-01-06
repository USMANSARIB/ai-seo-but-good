"""
Model Adapters - ChatGPT, Gemini, Perplexity

Each adapter knows how to:
1. Send a prompt to the model UI
2. Wait for response completion
3. Extract the response text
4. Handle model-specific quirks

Human behavior is baked in at every step.
"""

import asyncio
import random
from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from dataclasses import dataclass
from datetime import datetime
from playwright.async_api import Page

from .session_manager import HumanBehavior, MODEL_CONFIGS


@dataclass
class ModelResponse:
    """Response from an AI model"""
    model_name: str
    prompt: str
    response_text: str
    timestamp: str
    execution_time_ms: int
    success: bool
    error_message: Optional[str] = None


class BaseModelAdapter(ABC):
    """Base class for all model adapters"""
    
    def __init__(self, page: Page, model_name: str):
        self.page = page
        self.model_name = model_name
        self.config = MODEL_CONFIGS.get(model_name)
        if not self.config:
            raise ValueError(f"Unknown model: {model_name}")
    
    @abstractmethod
    async def send_prompt(self, prompt: str) -> ModelResponse:
        """Send a prompt and get response"""
        pass
    
    async def _wait_for_response_completion(self, timeout_ms: int = 60000) -> bool:
        """Wait for the model to finish generating response"""
        # Proactively handle any pop-ups that might block interaction
        await self._handle_popups()
        
        # Default implementation - can be overridden
        start_time = asyncio.get_event_loop().time()
        
        while True:
            await asyncio.sleep(1)
            
            # Check for stop/regenerate button absence (means done generating)
            # This is a heuristic - override in subclasses for better detection
            elapsed = (asyncio.get_event_loop().time() - start_time) * 1000
            
            if elapsed > timeout_ms:
                return False
            
            # Look for completion indicators
            # This varies by model - check for absence of typing indicator
            try:
                # If we can find a stable response, we're done
                response = await self.page.query_selector(self.config.response_selector)
                if response:
                    # Wait a bit more to ensure it's done
                    await asyncio.sleep(2)
                    return True
            except Exception:
                continue
        
        return True

    async def _handle_popups(self):
        """Detect and close common pop-ups and dialogs"""
        # List of common pop-up selectors (buttons to click to dismiss)
        common_popups = [
            'button:has-text("Got it")',
            'button:has-text("I agree")',
            'button:has-text("Stay on free")',
            'button:has-text("Maybe later")',
            'button:has-text("Remind me later")',
            '.modal-close-button',
            'button[aria-label="Close"]',
            'button:has-text("Dismiss")',
            'button:has-text("Skip")',
            'svg[data-icon="xmark"]'
            '.pop-up-close-icon'
        ]
        
        for selector in common_popups:
            try:
                # Use a very short timeout to avoid slowing down the flow
                popup = await self.page.query_selector(selector)
                if popup and await popup.is_visible():
                    print(f"[POPUPS] Dismissing pop-up identified by: {selector}")
                    await popup.click()
                    await asyncio.sleep(0.5)
            except Exception:
                continue


class ChatGPTAdapter(BaseModelAdapter):
    """Adapter for ChatGPT (chat.openai.com / chatgpt.com)"""
    
    def __init__(self, page: Page):
        super().__init__(page, "chatgpt")
    
    async def send_prompt(self, prompt: str) -> ModelResponse:
        start_time = datetime.now()
        
        try:
            # Human delay before starting
            await HumanBehavior.random_delay(1000, 2000)
            
            # Dismiss pop-ups before trying to interact
            await self._handle_popups()
            
            # Find and click the input area
            input_selectors = [
                '#prompt-textarea',
                'textarea[placeholder*="Message"]',
                'div[contenteditable="true"]'
            ]
            
            input_element = None
            for selector in input_selectors:
                try:
                    input_element = await self.page.wait_for_selector(selector, timeout=5000)
                    if input_element:
                        break
                except Exception:
                    continue
            
            if not input_element:
                raise Exception("Could not find ChatGPT input field")
            
            # Click and type like a human
            await input_element.click()
            await HumanBehavior.random_delay(300, 600)
            
            # Type the prompt with human-like timing
            await HumanBehavior.human_type(self.page, '#prompt-textarea, textarea', prompt)
            
            await HumanBehavior.random_delay(500, 1000)
            
            # Find and click send button
            send_selectors = [
                'button[data-testid="send-button"]',
                'button[aria-label="Send prompt"]',
                'button[aria-label="Send"]'
            ]
            
            for selector in send_selectors:
                try:
                    send_btn = await self.page.wait_for_selector(selector, timeout=3000)
                    if send_btn and await send_btn.is_enabled():
                        await send_btn.click()
                        break
                except Exception:
                    continue
            
            # Wait for response to complete
            await self._wait_for_chatgpt_response()
            
            # Extract response
            response_text = await self._extract_response()
            
            execution_time = int((datetime.now() - start_time).total_seconds() * 1000)
            
            return ModelResponse(
                model_name="chatgpt",
                prompt=prompt,
                response_text=response_text,
                timestamp=datetime.now().isoformat(),
                execution_time_ms=execution_time,
                success=True
            )
            
        except Exception as e:
            execution_time = int((datetime.now() - start_time).total_seconds() * 1000)
            return ModelResponse(
                model_name="chatgpt",
                prompt=prompt,
                response_text="",
                timestamp=datetime.now().isoformat(),
                execution_time_ms=execution_time,
                success=False,
                error_message=str(e)
            )
    
    async def _wait_for_chatgpt_response(self, timeout_seconds: int = 90):
        """Wait for ChatGPT to finish generating"""
        # Wait for response to start appearing
        await asyncio.sleep(3)
        
        # Wait for the stop button to disappear (means generation done)
        stop_selectors = [
            'button[aria-label="Stop generating"]',
            'button[data-testid="stop-button"]'
        ]
        
        start = asyncio.get_event_loop().time()
        while True:
            still_generating = False
            
            for selector in stop_selectors:
                try:
                    stop_btn = await self.page.query_selector(selector)
                    if stop_btn and await stop_btn.is_visible():
                        still_generating = True
                        break
                except Exception:
                    pass
            
            if not still_generating:
                await asyncio.sleep(1)  # Buffer time
                return
            
            elapsed = asyncio.get_event_loop().time() - start
            if elapsed > timeout_seconds:
                return
            
            await asyncio.sleep(1)
    
    async def _extract_response(self) -> str:
        """Extract the latest response from ChatGPT"""
        # Get all assistant messages
        response_selectors = [
            '[data-message-author-role="assistant"]',
            '.markdown.prose',
            '.agent-turn .markdown'
        ]
        
        for selector in response_selectors:
            try:
                elements = await self.page.query_selector_all(selector)
                if elements:
                    # Get the last (most recent) response
                    last_element = elements[-1]
                    text = await last_element.inner_text()
                    return text.strip()
            except Exception:
                continue
        
        return ""


class GeminiAdapter(BaseModelAdapter):
    """Adapter for Google Gemini"""
    
    def __init__(self, page: Page):
        super().__init__(page, "gemini")
    
    async def send_prompt(self, prompt: str) -> ModelResponse:
        start_time = datetime.now()
        
        try:
            await HumanBehavior.random_delay(1000, 2000)
            
            # Dismiss pop-ups
            await self._handle_popups()
            
            # Find input area
            input_selectors = [
                'rich-textarea',
                '.ql-editor',
                'textarea',
                'div[contenteditable="true"][role="textbox"]'
            ]
            
            input_element = None
            for selector in input_selectors:
                try:
                    input_element = await self.page.wait_for_selector(selector, timeout=5000)
                    if input_element:
                        break
                except Exception:
                    continue
            
            if not input_element:
                raise Exception("Could not find Gemini input field")
            
            await input_element.click()
            await HumanBehavior.random_delay(300, 500)
            
            # Type prompt
            await self.page.keyboard.type(prompt, delay=random.randint(30, 80))
            
            await HumanBehavior.random_delay(500, 1000)
            
            # Press Enter to send (Gemini often uses Enter)
            await self.page.keyboard.press('Enter')
            
            # Wait for response
            await self._wait_for_gemini_response()
            
            # Extract response
            response_text = await self._extract_response()
            
            execution_time = int((datetime.now() - start_time).total_seconds() * 1000)
            
            return ModelResponse(
                model_name="gemini",
                prompt=prompt,
                response_text=response_text,
                timestamp=datetime.now().isoformat(),
                execution_time_ms=execution_time,
                success=True
            )
            
        except Exception as e:
            execution_time = int((datetime.now() - start_time).total_seconds() * 1000)
            return ModelResponse(
                model_name="gemini",
                prompt=prompt,
                response_text="",
                timestamp=datetime.now().isoformat(),
                execution_time_ms=execution_time,
                success=False,
                error_message=str(e)
            )
    
    async def _wait_for_gemini_response(self, timeout_seconds: int = 90):
        """Wait for Gemini to finish generating"""
        await asyncio.sleep(3)
        
        start = asyncio.get_event_loop().time()
        while True:
            # Look for loading indicators
            try:
                loading = await self.page.query_selector('.loading-indicator, .thinking-indicator')
                if not loading or not await loading.is_visible():
                    await asyncio.sleep(1)
                    return
            except Exception:
                pass
            
            elapsed = asyncio.get_event_loop().time() - start
            if elapsed > timeout_seconds:
                return
            
            await asyncio.sleep(1)
    
    async def _extract_response(self) -> str:
        """Extract response from Gemini"""
        response_selectors = [
            '.model-response-text',
            '.response-content',
            '.message-content',
            '[data-message-author="model"]'
        ]
        
        for selector in response_selectors:
            try:
                elements = await self.page.query_selector_all(selector)
                if elements:
                    last_element = elements[-1]
                    text = await last_element.inner_text()
                    return text.strip()
            except Exception:
                continue
        
        return ""


class PerplexityAdapter(BaseModelAdapter):
    """Adapter for Perplexity AI"""
    
    def __init__(self, page: Page):
        super().__init__(page, "perplexity")
    
    async def send_prompt(self, prompt: str) -> ModelResponse:
        start_time = datetime.now()
        
        try:
            await HumanBehavior.random_delay(1000, 2000)
            
            # Dismiss pop-ups
            await self._handle_popups()
            
            # Find input
            input_selectors = [
                'textarea[placeholder*="Ask"]',
                'textarea',
                'input[type="text"]'
            ]
            
            input_element = None
            for selector in input_selectors:
                try:
                    input_element = await self.page.wait_for_selector(selector, timeout=5000)
                    if input_element:
                        break
                except Exception:
                    continue
            
            if not input_element:
                raise Exception("Could not find Perplexity input field")
            
            await input_element.click()
            await HumanBehavior.random_delay(300, 500)
            
            # Type prompt
            await self.page.keyboard.type(prompt, delay=random.randint(30, 80))
            
            await HumanBehavior.random_delay(500, 800)
            
            # Submit
            await self.page.keyboard.press('Enter')
            
            # Wait for response
            await self._wait_for_perplexity_response()
            
            # Extract response
            response_text = await self._extract_response()
            
            execution_time = int((datetime.now() - start_time).total_seconds() * 1000)
            
            return ModelResponse(
                model_name="perplexity",
                prompt=prompt,
                response_text=response_text,
                timestamp=datetime.now().isoformat(),
                execution_time_ms=execution_time,
                success=True
            )
            
        except Exception as e:
            execution_time = int((datetime.now() - start_time).total_seconds() * 1000)
            return ModelResponse(
                model_name="perplexity",
                prompt=prompt,
                response_text="",
                timestamp=datetime.now().isoformat(),
                execution_time_ms=execution_time,
                success=False,
                error_message=str(e)
            )
    
    async def _wait_for_perplexity_response(self, timeout_seconds: int = 90):
        """Wait for Perplexity to finish"""
        await asyncio.sleep(3)
        
        start = asyncio.get_event_loop().time()
        while True:
            elapsed = asyncio.get_event_loop().time() - start
            if elapsed > timeout_seconds:
                return
            
            # Check for streaming completion
            try:
                # Perplexity shows sources when done
                sources = await self.page.query_selector('[class*="source"], .citation')
                if sources:
                    await asyncio.sleep(2)
                    return
            except Exception:
                pass
            
            await asyncio.sleep(1)
    
    async def _extract_response(self) -> str:
        """Extract response from Perplexity"""
        response_selectors = [
            '.prose',
            '.answer-content',
            '[class*="response"]',
            '.markdown'
        ]
        
        for selector in response_selectors:
            try:
                elements = await self.page.query_selector_all(selector)
                if elements:
                    last_element = elements[-1]
                    text = await last_element.inner_text()
                    return text.strip()
            except Exception:
                continue
        
        return ""


def get_adapter(page: Page, model_name: str) -> BaseModelAdapter:
    """Factory function to get the right adapter"""
    adapters = {
        "chatgpt": ChatGPTAdapter,
        "gemini": GeminiAdapter,
        "perplexity": PerplexityAdapter
    }
    
    if model_name not in adapters:
        raise ValueError(f"Unknown model: {model_name}. Available: {list(adapters.keys())}")
    
    return adapters[model_name](page)
