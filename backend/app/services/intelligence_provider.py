"""
Intelligence Provider Service

Performs "Deep Scrape" of a website (Home, About, Pricing pages)
and uses Gemini 2.0 Flash to extract brand identity.

This replaces the `crawl4ai` dependency with `httpx` + `beautifulsoup4`.
"""

import os
import json
import asyncio
from typing import Optional, Dict, Any, List
from dataclasses import dataclass
from urllib.parse import urljoin, urlparse
from pathlib import Path

# Load .env file for API keys
from dotenv import load_dotenv
env_path = Path(__file__).resolve().parent.parent.parent / ".env"
print(f"[DEBUG] Loading .env from: {env_path}, Exists: {env_path.exists()}")
load_success = load_dotenv(env_path)
print(f"[DEBUG] load_dotenv result: {load_success}")

import httpx
from bs4 import BeautifulSoup

# OpenAI SDK (Compatible with DeepSeek)
from openai import AsyncOpenAI
import logging

# Setup Debug File Logging
debug_logger = logging.getLogger("debug_extraction")
debug_logger.setLevel(logging.DEBUG)
handler = logging.FileHandler(str(Path(__file__).resolve().parent.parent.parent / "debug_extraction.log"))
handler.setFormatter(logging.Formatter('%(asctime)s - %(levelname)s - %(message)s'))
debug_logger.addHandler(handler)

from ..logger import logger


@dataclass
class BrandIdentity:
    """Extracted brand identity from website analysis."""
    brand_name: str
    product_category: str
    primary_competitors: List[str]
    target_industry: str
    detected_region: str
    strategic_keywords: List[str]
    tech_stack_clues: List[str]
    reasoning_summary: str
    raw_content_length: int  # For debugging





EXTRACTION_PROMPT = """SYSTEM: You are a high-precision Market Intelligence Agent for the ModelScope v6 GEO Engine. 

PURPOSE: 
Transform unstructured HTML/Markdown website data into a structured Strategic Brand Profile. You must act as an industry analyst who can read between the lines to determine market positioning and high-level rivals.

TECHNICAL CONSTRAINTS:
1. OUTPUT ONLY VALID JSON. 
2. DO NOT include markdown code blocks (no ```json).
3. DO NOT include introductory or concluding remarks.
4. If a value is unknown, perform 'Inference Reasoning' based on context clues or return "null".
5. Use 2026 current market data to identify 'Inferred Opponents' if none are mentioned on-page.

EXTRACTION LOGIC:
- 'brand_name': Clean name (remove "Inc", "LLC", "Home").
- 'product_category': Use a "Job-to-be-Done" format (e.g., "Automated Lead Qualification for High-Volume B2B Sales").
- 'inferred_opponents': Based on the features and price point found on the site, identify 5 companies that compete for the same budget. (e.g., If I see SOC2 and 'Contact Sales' buttons, list Enterprise rivals like SAP or Salesforce).
- 'target_industry': Identify the specific vertical (e.g., Fintech, HealthTech, EduSaaS).
- 'detected_region': Analyze spelling (Color vs Colour), currency symbols, phone number formats, and legal footers.
- 'tech_stack_clues': Look for 'Integrates with...', 'Powered by...', or 'Available on Chrome Store'.

JSON STRUCTURE:
{{
  "brand_name": "string",
  "product_category": "string",
  "inferred_opponents": ["brand1", "brand2", "brand3", "brand4", "brand5"],
  "target_industry": "string",
  "detected_region": "string",
  "strategic_keywords": ["keyword1", "keyword2", "keyword3"],
  "tech_stack_clues": ["clue1", "clue2"],
  "reasoning_summary": "1-sentence explanation of why these opponents were chosen"
}}

CONTENT TO ANALYZE:
---
{content}
---
"""


class IntelligenceProvider:
    """
    Deep Scrape + Gemini Identity Extraction Service.
    """

    COMMON_PATHS = [
        "/",           # Homepage
        "/about",      # About Us
        "/about-us",
        "/pricing",    # Pricing
        "/features",   # Features
        "/product",    # Product
    ]

    def __init__(self):
        self.client = httpx.AsyncClient(
            timeout=15.0,
            follow_redirects=True,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
        )
        # Check API key at runtime, not module load time
        api_key = os.getenv("DEEPSEEK_API_KEY")
        base_url = os.getenv("DEEPSEEK_BASE_URL", "https://api.deepseek.com/v1")
        self.model_name = os.getenv("DEEPSEEK_MODEL", "deepseek-chat")
        
        if api_key:
            self.openai_client = AsyncOpenAI(api_key=api_key, base_url=base_url)
            logger.info(f"[IntelligenceProvider] DeepSeek API configured (Model: {self.model_name})")
            debug_logger.info(f"Initialized with Model: {self.model_name}, BaseURL: {base_url}")
        else:
            self.openai_client = None
            logger.warning("[IntelligenceProvider] DEEPSEEK_API_KEY not set - extraction will use fallback")
            debug_logger.error("DEEPSEEK_API_KEY missing.")

    async def close(self):
        await self.client.aclose()

    async def deep_analyze_brand(self, url: str) -> BrandIdentity:
        """
        Main entry point. Scrapes the website and extracts brand identity.
        
        Args:
            url: The base URL to analyze (e.g., "hubspot.com" or "https://hubspot.com")
        
        Returns:
            BrandIdentity dataclass with extracted information.
        """
        # Normalize URL
        if not url.startswith("http"):
            url = f"https://{url}"
        
        # Step 1: Deep Scrape
        logger.info(f"[IntelligenceProvider] Starting deep scrape of {url}")
        combined_content = await self._deep_scrape(url)
        
        if not combined_content or len(combined_content) < 100:
            logger.warning(f"[IntelligenceProvider] Insufficient content from {url}")
            # Return a fallback with just the domain as brand name
            parsed = urlparse(url)
            domain_parts = parsed.netloc.replace("www.", "").split(".")
            fallback_name = domain_parts[0].title() if domain_parts else "Unknown"
            return BrandIdentity(
                brand_name=fallback_name,
                product_category="Software",
                primary_competitors=[],
                target_industry="Technology",
                detected_region="Global",
                strategic_keywords=[],
                tech_stack_clues=[],
                reasoning_summary="Insufficient content to analyze.",
                raw_content_length=len(combined_content) if combined_content else 0
            )
        
        # Step 2: Gemini Extraction
        logger.info(f"[IntelligenceProvider] Sending {len(combined_content)} chars to Gemini")
        identity = await self._extract_identity(combined_content)
        
        return identity

    async def _deep_scrape(self, base_url: str) -> str:
        """
        Fetches multiple pages (Home, About, Pricing) and combines into markdown.
        """
        combined_parts = []
        
        for path in self.COMMON_PATHS:
            full_url = urljoin(base_url, path)
            try:
                response = await self.client.get(full_url)
                if response.status_code == 200:
                    text = self._extract_text(response.text)
                    if text and len(text) > 50:
                        combined_parts.append(f"## Page: {path}\n{text[:5000]}")  # Limit per page
                        logger.debug(f"[IntelligenceProvider] Scraped {path}: {len(text)} chars")
            except Exception as e:
                logger.debug(f"[IntelligenceProvider] Failed to fetch {full_url}: {e}")
                continue
        
        return "\n\n".join(combined_parts)

    def _extract_text(self, html: str) -> str:
        """
        Extracts readable text from HTML, removing scripts/styles.
        """
        soup = BeautifulSoup(html, "html.parser")
        
        # Remove unwanted tags
        for tag in soup(["script", "style", "nav", "footer", "header", "noscript", "iframe"]):
            tag.decompose()
        
        # Get text
        text = soup.get_text(separator="\n", strip=True)
        
        # Clean up whitespace
        lines = [line.strip() for line in text.split("\n") if line.strip()]
        return "\n".join(lines)

    async def _extract_identity(self, content: str) -> BrandIdentity:
        """
        Sends content to Gemini and parses the response.
        """
        if not self.openai_client:
            logger.error("[IntelligenceProvider] DeepSeek API key not configured!")
            return BrandIdentity(
                brand_name="Unknown",
                product_category="Software",
                primary_competitors=[],
                target_industry="Technology",
                detected_region="Global",
                strategic_keywords=[],
                tech_stack_clues=[],
                reasoning_summary="DeepSeek API key not configured.",
                raw_content_length=len(content)
            )
        
        # Truncate content slightly (DeepSeek contexts vary, usually 32k or 128k, safe to keep 30k)
        truncated_content = content[:30000]
        
        prompt = EXTRACTION_PROMPT.format(content=truncated_content)
        
        try:
            response = await self.openai_client.chat.completions.create(
                model=self.model_name,
                messages=[
                    {"role": "system", "content": "You are a helpful assistant."}, # System prompt is embedded in user prompt for DeepSeek usually, or separate. Let's send extraction prompt as user or system.
                    {"role": "user", "content": prompt}
                ],
                temperature=0.1,
                max_tokens=1000
            )
            
            # Parse JSON from response
            raw_text = response.choices[0].message.content.strip()
            debug_logger.info(f"Raw DeepSeek Response: {raw_text[:500]}...") # Log first 500 chars
            
            # Handle potential markdown code blocks
            if raw_text.startswith("```"):
                raw_text = raw_text.split("```")[1]
                if raw_text.startswith("json"):
                    raw_text = raw_text[4:]
            
            data = json.loads(raw_text)
            
            return BrandIdentity(
                brand_name=data.get("brand_name", "Unknown"),
                product_category=data.get("product_category", "Software"),
                primary_competitors=data.get("inferred_opponents", [])[:5],
                target_industry=data.get("target_industry", "Technology"),
                detected_region=data.get("detected_region", "Global"),
                strategic_keywords=data.get("strategic_keywords", []),
                tech_stack_clues=data.get("tech_stack_clues", []),
                reasoning_summary=data.get("reasoning_summary", "Analysis completed."),
                raw_content_length=len(content)
            )
            
        except json.JSONDecodeError as e:
            logger.error(f"[IntelligenceProvider] Failed to parse Gemini response: {e}")
            logger.debug(f"[IntelligenceProvider] Raw response: {response.text if response else 'None'}")
            return BrandIdentity(
                brand_name="Unknown",
                product_category="Software",
                primary_competitors=[],
                target_industry="Technology",
                detected_region="Global",
                strategic_keywords=[],
                tech_stack_clues=[],
                reasoning_summary=f"JSON Parse Error: {e}",
                raw_content_length=len(content)
            )
        except Exception as e:
            logger.error(f"[IntelligenceProvider] DeepSeek API error: {e}")
            debug_logger.exception("DeepSeek Extraction Failed")
            return BrandIdentity(
                brand_name="Unknown",
                product_category="Software",
                primary_competitors=[],
                target_industry="Technology",
                detected_region="Global",
                strategic_keywords=[],
                tech_stack_clues=[],
                reasoning_summary=f"API Error: {e}",
                raw_content_length=len(content)
            )


# Singleton instance for reuse
_provider_instance: Optional[IntelligenceProvider] = None


async def get_intelligence_provider() -> IntelligenceProvider:
    """Get or create the IntelligenceProvider instance."""
    global _provider_instance
    # Recreate if not exists OR if openai_client is not configured
    if _provider_instance is None or _provider_instance.openai_client is None:
        _provider_instance = IntelligenceProvider()
    return _provider_instance
