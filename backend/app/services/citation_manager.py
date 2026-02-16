"""
Citation Manager & Heatmap Engine

Core component of the Overlay Causal Intelligence Upgrade.
Parses AI citations, fetches source content, and identifies exact text blocks
used by the AI model to construct its response.

Enables: "Why did the AI cite this page?"
"""

import re
import logging
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
import difflib
import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)


@dataclass
class CitationMatch:
    """A verified link between AI response text and source content"""
    citation_id: str  # e.g., "[1]"
    url: str
    ai_context: str  # The sentence in AI response citing this
    source_text_block: str  # The block in the source page that matches
    match_score: float  # 0-1 similarity score
    html_element: str  # e.g., "table", "li", "p" (if detectable)


class CitationManager:
    """
    Manages extraction and analysis of AI citations.
    Generates the "Citation Heatmap" data.
    """
    
    def __init__(self, timeout: int = 10):
        self.timeout = timeout
        self.headers = {
            "User-Agent": "Mozilla/5.0 (compatible; AnalyticsBot/1.0; +http://modelscope.ai)"
        }

    def process_response(
        self,
        response_text: str,
        source_links: Optional[List[str]] = None
    ) -> List[CitationMatch]:
        """
        Full pipeline:
        1. Parse citations from text (e.g. [1], [Source])
        2. Map to URLs
        3. Fetch source content
        4. Find matching text blocks (The "Heatmap")
        """
        # 1. Parse citations
        citation_map = self._parse_citations(response_text)
        
        # 2. Map to provided URLs if available (e.g. Perplexity API returns sources list)
        # If source_links provided, map [1] -> source_links[0]
        url_map = {}
        if source_links:
            for i, url in enumerate(source_links):
                key = f"[{i+1}]"
                url_map[key] = url
        
        results = []
        
        # 3. Analyze each citation
        for citation_id, context in citation_map.items():
            url = url_map.get(citation_id)
            if not url:
                continue
                
            # 4. Fetch and Match
            try:
                source_html = self._fetch_url(url)
                match = self._find_matching_block(context, source_html)
                
                if match:
                    results.append(CitationMatch(
                        citation_id=citation_id,
                        url=url,
                        ai_context=context,
                        source_text_block=match["text"],
                        match_score=match["score"],
                        html_element=match["element"]
                    ))
            except Exception as e:
                logger.error(f"Failed to analyze citation {url}: {e}")
                
        return results

    def _parse_citations(self, text: str) -> Dict[str, str]:
        """
        Extract citation markers and the sentence they belong to.
        Returns:Dict { "[1]": "sentence text..." }
        """
        # Regex for [1], [2], etc.
        # We split text by sentences first to attribute citation to immediate context
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        citation_map = {}
        
        for sentence in sentences:
            matches = re.findall(r'\[\d+\]', sentence)
            for m in matches:
                # If multiple citations in one sentence, map all to this sentence
                # DeepSeek/Perplexity often put [1][2] at end of sentence
                citation_map[m] = sentence
                
        return citation_map

    def _fetch_url(self, url: str) -> str:
        """Fetch URL content (simple wrapper)"""
        try:
            resp = requests.get(url, headers=self.headers, timeout=self.timeout)
            resp.raise_for_status()
            return resp.text
        except Exception as e:
            logger.warning(f"Fetch failed for {url}: {e}")
            return ""

    def _find_matching_block(self, query_text: str, html_content: str) -> Optional[Dict]:
        """
        Find the text block in HTML that best matches the query score.
        Uses Jaccard similarity / SequenceMatcher on text nodes.
        Returns: { "text": block, "score": float, "element": tag }
        """
        if not html_content:
            return None
            
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # Extract meaningful blocks: p, li, td, h1-h6
        # We process them as candidate blocks
        candidates = []
        
        for tag in ['p', 'li', 'td', 'h1', 'h2', 'h3', 'blockquote']:
            for node in soup.find_all(tag):
                text = node.get_text(strip=True)
                if len(text) > 20: # Filter tiny snippets
                    candidates.append({
                        "text": text,
                        "element": tag
                    })
        
        best_match = None
        best_score = 0.0
        
        # Clean query (remove citations)
        clean_query = re.sub(r'\[\d+\]', '', query_text).strip()
        
        for candidate in candidates:
            # Similarity check
            # simple diff ratio is usually enough for "did this text trigger that?"
            # For exact attribution, we might need embeddings, but SequenceMatcher is fast V1
            score = difflib.SequenceMatcher(None, clean_query, candidate["text"]).ratio()
            
            # Boost score if specific keywords overlap heavily
            # (Optional enhancement)
            
            if score > best_score:
                best_score = score
                best_match = candidate
        
        if best_match and best_score > 0.3: # Threshold for relevance
            return {
                "text": best_match["text"],
                "score": best_score,
                "element": best_match["element"]
            }
            
        return None
