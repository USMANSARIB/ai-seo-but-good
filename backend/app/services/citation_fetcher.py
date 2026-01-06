"""
Citation Content Fetcher Service

Fetches and analyzes the actual content of cited URLs to enable true causal analysis.
Part of the Overlay Analysis pipeline to understand WHY AI models cite specific sources.
"""

import httpx
from typing import List, Dict, Optional
from bs4 import BeautifulSoup
import asyncio
from datetime import datetime

class CitationContentFetcher:
    """
    Fetches content from URLs cited by AI models.
    Extracts key metrics: word count, sentiment, brand mentions, authority signals.
    """
    
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.user_agent = "ModelScope-AI-Analyzer/1.0 (Citation Research Bot)"
        
    async def fetch_citation_content(self, url: str) -> Optional[Dict]:
        """
        Fetches content from a single citation URL.
        
        Returns:
            {
                "url": str,
                "status": int,
                "title": str,
                "content": str (cleaned text),
                "word_count": int,
                "brand_mentions": List[str],
                "publish_date": Optional[str],
                "authority_signals": Dict (domain, backlinks proxy, etc.)
            }
        """
        try:
            async with httpx.AsyncClient(timeout=self.timeout) as client:
                headers = {"User-Agent": self.user_agent}
                response = await client.get(url, headers=headers, follow_redirects=True)
                
                if response.status_code != 200:
                    return {
                        "url": url,
                        "status": response.status_code,
                        "error": f"HTTP {response.status_code}",
                        "fetched_at": datetime.utcnow().isoformat()
                    }
                
                # Parse HTML
                soup = BeautifulSoup(response.text, 'html.parser')
                
                # Extract title
                title = soup.find('title')
                title_text = title.get_text(strip=True) if title else "No Title"
                
                # Extract main content (heuristic: strip scripts, styles, nav)
                for tag in soup(['script', 'style', 'nav', 'header', 'footer']):
                    tag.decompose()
                
                content = soup.get_text(separator=' ', strip=True)
                
                # Extract metadata
                publish_date = self._extract_publish_date(soup)
                
                return {
                    "url": url,
                    "status": 200,
                    "title": title_text,
                    "content": content[:10000],  # Limit to first 10k chars for storage
                    "word_count": len(content.split()),
                    "publish_date": publish_date,
                    "fetched_at": datetime.utcnow().isoformat(),
                    "domain": httpx.URL(url).host
                }
                
        except httpx.TimeoutException:
            return {
                "url": url,
                "status": 0,
                "error": "Timeout",
                "fetched_at": datetime.utcnow().isoformat()
            }
        except Exception as e:
            return {
                "url": url,
                "status": 0,
                "error": str(e),
                "fetched_at": datetime.utcnow().isoformat()
            }
    
    async def fetch_multiple_citations(self, urls: List[str]) -> List[Dict]:
        """
        Fetches content from multiple citation URLs concurrently.
        """
        tasks = [self.fetch_citation_content(url) for url in urls]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # Filter out exceptions
        valid_results = []
        for result in results:
            if isinstance(result, dict):
                valid_results.append(result)
            else:
                # Log exception (in production, use logger)
                print(f"Citation fetch error: {result}")
        
        return valid_results
    
    def _extract_publish_date(self, soup: BeautifulSoup) -> Optional[str]:
        """
        Attempts to extract publish date from common meta tags.
        """
        # Check common meta tags
        date_selectors = [
            ('meta', {'property': 'article:published_time'}),
            ('meta', {'name': 'publish_date'}),
            ('meta', {'name': 'date'}),
            ('time', {'itemprop': 'datePublished'})
        ]
        
        for tag, attrs in date_selectors:
            element = soup.find(tag, attrs)
            if element:
                content = element.get('content') or element.get('datetime') or element.get_text()
                if content:
                    return content.strip()
        
        return None
    
    def analyze_citation_for_brand(self, citation_content: Dict, brand_name: str) -> Dict:
        """
        Analyzes fetched citation content for brand presence and context.
        
        Returns:
            {
                "brand_mentioned": bool,
                "mention_count": int,
                "context_snippets": List[str],
                "sentiment_proxy": str ("positive", "neutral", "negative")
            }
        """
        content = citation_content.get("content", "").lower()
        brand_lower = brand_name.lower()
        
        # Count mentions
        mention_count = content.count(brand_lower)
        
        # Extract context snippets (100 chars around each mention)
        snippets = []
        if mention_count > 0:
            start = 0
            for _ in range(min(mention_count, 3)):  # Max 3 snippets
                idx = content.find(brand_lower, start)
                if idx == -1:
                    break
                snippet_start = max(0, idx - 50)
                snippet_end = min(len(content), idx + len(brand_lower) + 50)
                snippets.append(content[snippet_start:snippet_end])
                start = idx + len(brand_lower)
        
        # Simple sentiment proxy (keyword-based)
        sentiment = "neutral"
        if any(word in content for word in ["excellent", "best", "recommended", "leading"]):
            sentiment = "positive"
        elif any(word in content for word in ["poor", "avoid", "worst", "disappointing"]):
            sentiment = "negative"
        
        return {
            "brand_mentioned": mention_count > 0,
            "mention_count": mention_count,
            "context_snippets": snippets,
            "sentiment_proxy": sentiment,
            "word_count": citation_content.get("word_count", 0),
            "title": citation_content.get("title", "")
        }
