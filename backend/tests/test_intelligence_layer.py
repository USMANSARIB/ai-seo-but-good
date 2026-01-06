
import pytest
from app.services.action_center import ActionCenter
from app.services.knowledge_patcher import KnowledgePatcher
from app.services.extraction_engine import ExtractionEngine, ExtractionResult, BrandMention

# --- QA-KNW-01 & QA-KNW-02: Knowledge Patching Tests ---

def test_hallucinations_pricing():
    """Verify detection of pricing hallucinations"""
    brand_info = {
        "name": "ModelScope AI",
        "domain": "modelscope.ai",
        "pricing": "Contact Sales"
    }
    patcher = KnowledgePatcher(brand_info)
    
    # Text with incorrect pricing
    response_text = "ModelScope AI is a great tool effectively priced at $500/month for startups."
    
    hallucinations = patcher.detect_hallucinations(response_text)
    
    assert len(hallucinations) == 1
    assert hallucinations[0]["type"] == "pricing_hallucination"
    assert "$500" in hallucinations[0]["detected_claim"]

def test_hallucinations_negation():
    """Verify detection of missing feature claims (negation)"""
    brand_info = {
        "name": "ModelScope AI",
        "domain": "modelscope.ai",
        "features": ["API Access", "SSO"]
    }
    patcher = KnowledgePatcher(brand_info)
    
    # Text claiming feature is missing
    response_text = "While powerful, ModelScope AI does not have API access currently."
    
    hallucinations = patcher.detect_hallucinations(response_text)
    
    assert len(hallucinations) == 1
    assert hallucinations[0]["type"] == "feature_negation"
    assert "API access" in hallucinations[0]["detected_claim"].lower() or "api access" in hallucinations[0]["detected_claim"].lower()

# --- QA-EXT-01 & QA-EXT-02: Extraction Accuracy Tests ---

def test_extraction_citations():
    """Verify citation extraction accuracy"""
    text = "Salesforce is great [1]. Visit https://salesforce.com."
    engine = ExtractionEngine()
    
    # We must mock the extraction context usually provided by Playwright, 
    # but here we test the internal _extract_citations logic via the public method if exposed,
    # or recreate the regex logic consistent with the engine.
    # Since _extract_citations is internal, we use the public extract() method.
    
    result = engine.extract(text, "Salesforce", [])
    
    # Check "all_citations" or similar field if available, or check brand-specific citations
    # Based on previous implementation, citations are attached to brands
    
    sf_brand = next((b for b in result.brands if b.name.lower() == "salesforce"), None)
    assert sf_brand is not None
    
    # Check if citations were captured
    # Note: The engine might need the citations to be near the brand name or just present in text
    # Let's inspect the `citations` list in the BrandInfo object
    
    assert len(sf_brand.citations) >= 2
    assert "[1]" in sf_brand.citations
    assert "https://salesforce.com" in sf_brand.citations

def test_extraction_sentiment():
    """Verify negative sentiment extraction"""
    text = "This tool is laggy, slow, and expensive. I do not recommend it."
    engine = ExtractionEngine()
    
    result = engine.extract(text, "Tool", [])
    tool_brand = next((b for b in result.brands if b.name.lower() == "tool"), None)
    
    assert tool_brand is not None
    # Assuming "Strength" enum or score. 
    # If using regex keyword matching for strength:
    # "laggy", "expensive" might not be in the default positive dictionary,
    # so it should default to neutral or be explicitly negative if implemented.
    # Checking if `is_recommended` is False is a good proxy for negative/neutral.
    
    assert tool_brand.is_recommended == False

# --- ACT-01: Action Center Logic ---

def test_action_checklist_generation():
    """Verify Action Center transforms insights into prioritized tasks"""
    center = ActionCenter("MyBrand")
    
    # Mock Analysis Data
    analysis = {
        "top_insights": [
            {
                "type": "narrative_gap",
                "competitor": None,
                "description": "You are invisible.",
                "action": "Fix SEO"
            },
            {
                "type": "citation_advantage",
                "competitor": "CompetitorX",
                "description": "They have more links.",
                "action": "Get links"
            }
        ]
    }
    
    checklist = center.generate_checklist(analysis)
    
    assert len(checklist) >= 2
    
    # Check Priority Sort (Narrative Gap should be critical/higher than Citation Advantage)
    assert checklist[0].category == "narrative" # Critical
    assert checklist[0].priority == "critical"
    
