"""
Extraction Engine

Transforms raw AI responses into structured brand mentions.
Rule-based (no ML) for MVP stability.

Extracts:
1. Brand mentions with position
2. Recommendation strength (High/Medium/Low)
3. Citations and links
4. Ranking order
"""

import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum


class MentionStrength(Enum):
    HIGH = "high"       # First recommendation, "best choice", "top pick"
    MEDIUM = "medium"   # In a list, "also consider"
    LOW = "low"         # Passing mention, "others include"


@dataclass
class BrandMention:
    """A single brand mention extracted from a response"""
    name: str
    rank: int                      # 1 = first mentioned, 2 = second, etc.
    strength: MentionStrength
    context: str                   # Surrounding text
    is_recommended: bool           # Explicit recommendation vs just mentioned
    citations: List[str] = field(default_factory=list)


@dataclass
class ExtractionResult:
    """Complete extraction from a single response"""
    response_text: str
    brands: List[BrandMention]
    all_citations: List[str]
    has_recommendations: bool
    confidence: float              # 0-1, how confident we are in extraction


class ExtractionEngine:
    """
    Rule-based extraction of brand mentions from AI responses.
    
    Scoring Logic:
    - First recommendation: HIGH strength
    - In numbered/bullet list (top 3): MEDIUM strength  
    - Just mentioned: LOW strength
    """
    
    # Common SaaS/Tech brand names to look for
    KNOWN_BRANDS = {
        # CRM
        "hubspot", "salesforce", "zoho", "pipedrive", "freshsales", 
        "monday", "notion", "airtable", "clickup",
        # Productivity
        "slack", "microsoft teams", "discord", "zoom", "google meet",
        # Marketing
        "mailchimp", "klaviyo", "sendgrid", "constant contact",
        # Analytics
        "google analytics", "mixpanel", "amplitude", "segment",
        # E-commerce
        "shopify", "woocommerce", "bigcommerce", "magento",
        # Payment
        "stripe", "paypal", "square", "razorpay",
        # Cloud
        "aws", "azure", "google cloud", "digitalocean", "vercel",
    }
    
    # Patterns that indicate high-strength recommendations
    HIGH_STRENGTH_PATTERNS = [
        r"(?:my )?(?:top|best|#1|number one) (?:pick|choice|recommendation)",
        r"(?:i|we) (?:highly )?recommend",
        r"(?:the )?best (?:option|choice|solution)",
        r"stands out",
        r"clear winner",
        r"my favorite",
        r"can't go wrong with",
    ]
    
    # Patterns for medium-strength (in a list context)
    MEDIUM_PATTERNS = [
        r"(?:also|other) (?:great|good) options?",
        r"(?:you )?(?:could|might|should) also (?:consider|try|look at)",
        r"alternatives? include",
        r"(?:here are|some) (?:other|more) options",
    ]
    
    def __init__(self, custom_brands: Optional[List[str]] = None):
        """
        Initialize with optional custom brand list.
        
        Args:
            custom_brands: Additional brand names to look for
        """
        self.brands_to_find = set(self.KNOWN_BRANDS)
        if custom_brands:
            self.brands_to_find.update(b.lower() for b in custom_brands)
    
    def extract(
        self, 
        response_text: str,
        target_brand: Optional[str] = None,
        competitor_brands: Optional[List[str]] = None
    ) -> ExtractionResult:
        """
        Extract brand mentions from an AI response.
        
        Args:
            response_text: The raw text from the AI model
            target_brand: The brand we're tracking (for prioritized detection)
            competitor_brands: Known competitors to track
        
        Returns:
            ExtractionResult with all extracted data
        """
        if not response_text:
            return ExtractionResult(
                response_text="",
                brands=[],
                all_citations=[],
                has_recommendations=False,
                confidence=0.0
            )
        
        # Build search list
        brands_to_search = set(self.brands_to_find)
        if target_brand:
            brands_to_search.add(target_brand.lower())
        if competitor_brands:
            brands_to_search.update(b.lower() for b in competitor_brands)
        
        # Extract mentions
        mentions = self._find_brand_mentions(response_text, brands_to_search)
        
        # Extract citations
        citations = self._extract_citations(response_text)
        
        # Assign citations to brands
        self._assign_citations_to_brands(mentions, citations, response_text)
        
        # Check if response contains recommendations
        has_recs = self._has_recommendations(response_text)
        
        # Calculate confidence
        confidence = self._calculate_confidence(mentions, response_text)
        
        return ExtractionResult(
            response_text=response_text,
            brands=mentions,
            all_citations=citations,
            has_recommendations=has_recs,
            confidence=confidence
        )
    
    def _find_brand_mentions(
        self, 
        text: str, 
        brands: set
    ) -> List[BrandMention]:
        """Find all brand mentions with their positions and context"""
        mentions = []
        text_lower = text.lower()
        
        # Track positions for ranking
        brand_positions = []
        
        for brand in brands:
            # Find all occurrences
            pattern = r'\b' + re.escape(brand) + r'\b'
            matches = list(re.finditer(pattern, text_lower, re.IGNORECASE))
            
            if matches:
                # Get first occurrence position
                first_pos = matches[0].start()
                brand_positions.append((brand, first_pos, matches))
        
        # Sort by first appearance
        brand_positions.sort(key=lambda x: x[1])
        
        # Create mentions with rank
        for rank, (brand, pos, matches) in enumerate(brand_positions, 1):
            # Get context (50 chars before and after)
            start = max(0, pos - 50)
            end = min(len(text), pos + len(brand) + 50)
            context = text[start:end]
            
            # Determine strength
            strength = self._determine_strength(text, brand, rank)
            
            # Check if explicitly recommended
            is_recommended = self._is_explicitly_recommended(text, brand)
            
            mentions.append(BrandMention(
                name=brand.title(),  # Proper case
                rank=rank,
                strength=strength,
                context=context.strip(),
                is_recommended=is_recommended
            ))
        
        return mentions
    
    def _determine_strength(self, text: str, brand: str, rank: int) -> MentionStrength:
        """Determine the strength of a brand mention"""
        text_lower = text.lower()
        brand_lower = brand.lower()
        
        # Check for high-strength patterns near the brand
        for pattern in self.HIGH_STRENGTH_PATTERNS:
            # Look for pattern within 100 chars of brand mention
            full_pattern = rf'(?:.{{0,100}}){re.escape(brand_lower)}(?:.{{0,100}})'
            match = re.search(full_pattern, text_lower)
            if match:
                context = match.group()
                if re.search(pattern, context, re.IGNORECASE):
                    return MentionStrength.HIGH
        
        # First mentioned brand often gets higher weight
        if rank == 1:
            # Check if it's in a recommendation context
            if self._has_recommendations(text):
                return MentionStrength.HIGH
        
        # Top 3 in a list context
        if rank <= 3:
            # Check for list patterns
            if re.search(r'(?:here are|top \d|best \d|\d\.|•|-).*' + re.escape(brand_lower), 
                        text_lower, re.IGNORECASE):
                return MentionStrength.MEDIUM
            return MentionStrength.MEDIUM
        
        return MentionStrength.LOW
    
    def _is_explicitly_recommended(self, text: str, brand: str) -> bool:
        """Check if the brand is explicitly recommended"""
        text_lower = text.lower()
        brand_lower = brand.lower()
        
        recommend_patterns = [
            rf'recommend.*{re.escape(brand_lower)}',
            rf'{re.escape(brand_lower)}.*recommend',
            rf'(?:best|top|#1).*{re.escape(brand_lower)}',
            rf'{re.escape(brand_lower)}.*(?:best|top|#1)',
            rf'go with.*{re.escape(brand_lower)}',
            rf'choose.*{re.escape(brand_lower)}',
        ]
        
        for pattern in recommend_patterns:
            if re.search(pattern, text_lower, re.IGNORECASE):
                # CHECK FOR NEGATIVE SENTIMENT
                # If "not", "don't" is near the recommendation, skip it
                match = re.search(pattern, text_lower, re.IGNORECASE)
                if match:
                    context = match.group()
                    if re.search(r'\b(not|do not|don\'t|avoid|stay away|laggy|slow|expensive)\b', context, re.IGNORECASE):
                        return False
                return True
        
        return False
    
    def _extract_citations(self, text: str) -> List[str]:
        """Extract URLs and bracketed citations from text"""
        # URL pattern
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        urls = re.findall(url_pattern, text)
        
        # Bracketed citation pattern (e.g. [1], [2], [Source])
        bracket_pattern = r'\[(?:[\d]{1,2}|Source|Ref|Link)\]'
        brackets = re.findall(bracket_pattern, text)
        
        # Clean URLs and collect unique citations
        citations = []
        for url in urls:
            # Remove trailing punctuation
            url = re.sub(r'[.,;:!?)]+$', '', url)
            if url not in citations:
                citations.append(url)
        
        for bracket in brackets:
            if bracket not in citations:
                citations.append(bracket)
        
        return citations
    
    def _assign_citations_to_brands(
        self, 
        mentions: List[BrandMention], 
        citations: List[str], 
        text: str
    ):
        """Assign citations to brands based on proximity"""
        for mention in mentions:
            brand_lower = mention.name.lower()
            for citation in citations:
                # Check if citation is near the brand mention
                # or if citation domain matches brand
                if brand_lower in citation.lower():
                    mention.citations.append(citation)
                else:
                    # Check proximity in text
                    brand_pos = text.lower().find(brand_lower)
                    cite_pos = text.find(citation)
                    if abs(brand_pos - cite_pos) < 200:  # Within 200 chars
                        mention.citations.append(citation)
    
    def _has_recommendations(self, text: str) -> bool:
        """Check if text contains recommendation language"""
        rec_patterns = [
            r'recommend',
            r'suggest',
            r'best (?:option|choice|pick)',
            r'top (?:pick|choice)',
            r'go with',
            r'you should (?:try|use|consider)',
        ]
        
        for pattern in rec_patterns:
            if re.search(pattern, text, re.IGNORECASE):
                return True
        
        return False
    
    def _calculate_confidence(
        self, 
        mentions: List[BrandMention], 
        text: str
    ) -> float:
        """Calculate confidence in extraction quality"""
        if not mentions:
            return 0.3  # Low confidence if no brands found
        
        confidence = 0.5  # Base confidence
        
        # Boost for finding brands
        confidence += min(len(mentions) * 0.1, 0.3)
        
        # Boost for explicit recommendations
        if any(m.is_recommended for m in mentions):
            confidence += 0.1
        
        # Boost for citations
        if any(m.citations for m in mentions):
            confidence += 0.1
        
        return min(confidence, 1.0)


def extract_from_response(
    response_text: str,
    target_brand: str,
    competitors: List[str]
) -> Dict:
    """
    Convenience function for extraction.
    
    Returns dict format for API response.
    """
    engine = ExtractionEngine(custom_brands=[target_brand] + competitors)
    result = engine.extract(response_text, target_brand, competitors)
    
    return {
        "brands": [
            {
                "name": m.name,
                "rank": m.rank,
                "strength": m.strength.value,
                "is_recommended": m.is_recommended,
                "citations": m.citations,
                "context": m.context[:100]
            }
            for m in result.brands
        ],
        "all_citations": result.all_citations,
        "has_recommendations": result.has_recommendations,
        "confidence": result.confidence
    }
