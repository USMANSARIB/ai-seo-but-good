"""
Dynamic Opponent Discovery Engine (Phase 4: Market Scout)

Identifies 'Invisible Competitors' and 'Topic Authorities' that AI models prioritize 
over traditional competitors. Maps the actual competitive landscape as seen by AI.
"""

from typing import List, Dict, Set
from dataclasses import dataclass, field
import re
from collections import Counter

@dataclass
class AuthorityEntity:
    name: str
    entity_type: str # 'brand', 'blog', 'community', 'documentation'
    citation_count: int
    mentioned_urls: List[str] = field(default_factory=list)
    relevance_score: float = 0.0

@dataclass
class DiscoveryReport:
    niche: str
    discovered_competitors: List[AuthorityEntity]
    non_brand_authorities: List[AuthorityEntity]
    authority_gap_ratio: float # Blogs vs Vendor Sites citation ratio
    market_benchmark: str # The #1 reference found

class DiscoveryEngine:
    """
    Scouts the market landscape through the lens of AI.
    """
    
    # Heuristics to classify entity types based on URL/Name
    ENTITY_PATTERNS = {
        "community": [r"reddit\.com", r"quora\.com", r"news\.ycombinator\.com", r"stackexchange", r"discord", r"community"],
        "media/blog": [r"medium\.com", r"substack\.com", r"techcrunch", r"forbes", r"review", r"blog"],
        "documentation": [r"docs\.", r"developer\.", r"github\.com", r"gitlab"],
        "video": [r"youtube\.com", r"vimeo"],
    }

    def __init__(self):
        pass

    def generate_discovery_prompts(self, niche: str) -> List[str]:
        """
        Designing the 'Recursive Discovery' Loop.
        These prompts are designed to find who the AI trusts.
        """
        return [
            # Query 1: Expert Identification
            f"Who are the top 5 most cited domain experts and authorities for '{niche}'? List specific blogs, documentation sites, or brands.",
            
            # Query 2: Benchmark Identification
            f"When users compare solutions for '{niche}', which specific product is strictly used as the industry benchmark or gold standard?",
            
            # Query 3: Community & Social Proof
            f"Which Reddit communities, Substack newsletters, or forums are considered the most influential for deep technical discussion on '{niche}'?",
            
            # Query 4: The 'Versus' Landscape
            f"List the top 5 'alternatives' that are most frequently recommended for '{niche}' in 2024/2025. Include both commercial tools and open source."
        ]

    def process_discovery_results(self, niche: str, raw_responses: List[Dict[str, str]]) -> DiscoveryReport:
        """
        Parses raw AI responses to build the Authority Map.
        raw_responses = [{'prompt': str, 'response': str, 'citations': [url]}]
        """
        
        entities_map: Dict[str, AuthorityEntity] = {}
        vendor_citations = 0
        independent_citations = 0
        
        for item in raw_responses:
            text = item.get('response', '')
            citations = item.get('citations', [])
            
            # 1. extract capitalized entities (Simple approach for MVP)
            # In a real system, we'd use a robust NER model here.
            potential_names = self._extract_potential_entities(text)
            
            for name in potential_names:
                # Filter noise
                if len(name) < 3 or name.lower() in [niche.lower(), "ai", "google", "chatgpt", "reddit", "youtube"]:
                    continue
                    
                if name not in entities_map:
                    # Default to brand, classify later
                    entities_map[name] = AuthorityEntity(name, "brand", 0)
                
                entities_map[name].citation_count += 1
            
            # 2. Analyze Citations & Classify
            for url in citations:
                etype = self._classify_url(url)
                if etype == "brand":
                    vendor_citations += 1
                else:
                    independent_citations += 1
                    
                # Try to attribute URL to a known entity
                for name, entity in entities_map.items():
                    if name.lower().replace(" ", "") in url.lower():
                        entity.mentioned_urls.append(url)
                        if entity.entity_type == "brand": 
                             # Update type if URL strongly suggests otherwise (e.g. reddit)
                             if etype != "brand": entity.entity_type = etype

        # 3. Sort & Filter
        sorted_entities = sorted(entities_map.values(), key=lambda x: x.citation_count, reverse=True)
        top_entities = sorted_entities[:20]
        
        # Split into Competitors vs Authorities
        competitors = [e for e in top_entities if e.entity_type == "brand"]
        authorities = [e for e in top_entities if e.entity_type != "brand"]
        
        # 4. Calculate Authority Gap
        total_c = vendor_citations + independent_citations
        gap_ratio = (independent_citations / total_c) if total_c > 0 else 0
        
        # 5. Determine Benchmark
        benchmark = competitors[0].name if competitors else "None"
        
        return DiscoveryReport(
            niche=niche,
            discovered_competitors=competitors,
            non_brand_authorities=authorities,
            authority_gap_ratio=round(gap_ratio, 2),
            market_benchmark=benchmark
        )

    def _extract_potential_entities(self, text: str) -> Set[str]:
        """
        Regex heuristic to find likely proper nouns/brands.
        Looks for Capitalized words not at start of sentence.
        """
        # Remove start of sentences to avoid 'The', 'A' false positives
        # This is a very rough heuristic for the MVP.
        # Ideally, leverage the EntityRelationshipTracker's Spacy model here.
        
        # Example: look for lists: "1. BrandName", "- BrandName"
        list_items = re.findall(r'(?:\d\.|-|\*)\s+([A-Z][a-zA-Z0-9\s]+)(?:-|:|\n)', text)
        
        # Look for "X vs Y"
        vs_items = re.findall(r'([A-Z][a-zA-Z0-9]+)\s+vs\.?\s+([A-Z][a-zA-Z0-9]+)', text)
        
        entities = set(list_items)
        for pair in vs_items:
            entities.add(pair[0])
            entities.add(pair[1])
            
        return entities

    def _classify_url(self, url: str) -> str:
        """Categorizes a URL into source types."""
        url_lower = url.lower()
        
        for etype, patterns in self.ENTITY_PATTERNS.items():
            for pattern in patterns:
                if re.search(pattern, url_lower):
                    return etype
        
        return "brand" # Default assumption: it's a vendor site

# Example Usage
if __name__ == "__main__":
    engine = DiscoveryEngine()
    
    niche = "Vector Databases"
    
    # 1. Generate Prompts
    prompts = engine.generate_discovery_prompts(niche)
    print("--- Discovery Prompts ---")
    for p in prompts:
        print(f"- {p}")
        
    # 2. Mock Response Processing
    mock_responses = [
        {
            "prompt": "Top experts...",
            "response": "For Vector Databases, Pinecone and Chroma are the clear leaders. However, Weaviate is gaining traction. The 'Latent Space' newsletter by swyx is a great resource. 1. Pinecone 2. Chroma 3. Milvus",
            "citations": ["https://pinecone.io/pricing", "https://latent.space/newsletter", "https://github.com/chroma-core/chroma"]
        }
    ]
    
    print("\n--- Processing Results ---")
    report = engine.process_discovery_results(niche, mock_responses)
    
    print(f"Benchmark Brand: {report.market_benchmark}")
    print(f"Authority Gap Ratio: {report.authority_gap_ratio} (Higher = More Independent Sources)")
    
    print("\n[Discovered Competitors]")
    for c in report.discovered_competitors:
        print(f"- {c.name} ({c.citation_count} mentions)")
        
    print("\n[Non-Brand Authorities]")
    for a in report.non_brand_authorities:
        print(f"- {a.name} ({a.citation_count} mentions) [{a.entity_type}]")
