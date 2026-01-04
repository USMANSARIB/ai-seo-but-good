"""
Test suite for Prompt Generator
"""

import pytest
from app.services.prompt_generator import PromptGenerator, PromptTemplate


def test_basic_prompt_generation():
    """Test basic prompt generation"""
    generator = PromptGenerator()
    
    prompts = generator.generate_prompts(
        brand_name="HubSpot",
        product_category="CRM",
        competitors=["Salesforce"],
        max_prompts=20
    )
    
    assert len(prompts) > 0
    assert len(prompts) <= 20
    assert all(p.query_text for p in prompts)


def test_product_category_substitution():
    """Test that {product_category} is replaced"""
    generator = PromptGenerator()
    
    prompts = generator.generate_prompts(
        brand_name="HubSpot",
        product_category="CRM",
        competitors=[],
        max_prompts=10
    )
    
    # Should have prompts with "CRM" in them
    crm_prompts = [p for p in prompts if "CRM" in p.query_text]
    assert len(crm_prompts) > 0
    
    # Should NOT have template placeholders
    placeholder_prompts = [p for p in prompts if "{" in p.query_text]
    assert len(placeholder_prompts) == 0


def test_competitor_expansion():
    """Test that competitor comparisons are generated"""
    generator = PromptGenerator()
    
    prompts = generator.generate_prompts(
        brand_name="HubSpot",
        product_category="CRM",
        competitors=["Salesforce", "Zoho"],
        max_prompts=50
    )
    
    # Should have comparison prompts
    comparison_prompts = [p for p in prompts if "vs" in p.query_text]
    assert len(comparison_prompts) > 0
    
    # Should have competitor names
    competitor_prompts = [p for p in prompts if "Salesforce" in p.query_text or "Zoho" in p.query_text]
    assert len(competitor_prompts) > 0


def test_alternatives_prompts():
    """Test alternatives category"""
    generator = PromptGenerator()
    
    prompts = generator.generate_prompts(
        brand_name="HubSpot",
        product_category="CRM",
        competitors=["Salesforce"],
        max_prompts=30
    )
    
    alternatives = [p for p in prompts if "alternative" in p.query_text.lower()]
    assert len(alternatives) > 0


def test_prompt_weighting():
    """Test that prompts are sorted by weight"""
    generator = PromptGenerator()
    
    prompts = generator.generate_prompts(
        brand_name="HubSpot",
        product_category="CRM",
        competitors=["Salesforce"],
        max_prompts=50
    )
    
    # Check that weights are descending
    weights = [p.weight for p in prompts]
    assert weights == sorted(weights, reverse=True)


def test_minimal_set():
    """Test minimal prompt set generation"""
    generator = PromptGenerator()
    
    prompts = generator.generate_minimal_set(
        brand_name="HubSpot",
        product_category="CRM",
        competitors=["Salesforce"]
    )
    
    assert len(prompts) <= 20
    assert len(prompts) >= 5
    # All should be high priority
    assert all(p.weight >= 0.9 for p in prompts)


def test_max_prompts_limit():
    """Test that max_prompts is respected"""
    generator = PromptGenerator()
    
    prompts = generator.generate_prompts(
        brand_name="HubSpot",
        product_category="CRM",
        competitors=["Salesforce", "Zoho", "Pipedrive"],
        max_prompts=10
    )
    
    assert len(prompts) == 10


def test_unique_prompts():
    """Test that generated prompts are unique"""
    generator = PromptGenerator()
    
    prompts = generator.generate_prompts(
        brand_name="HubSpot",
        product_category="CRM",
        competitors=["Salesforce"],
        max_prompts=50
    )
    
    texts = [p.query_text for p in prompts]
    assert len(texts) == len(set(texts))  # No duplicates


def test_custom_templates():
    """Test using custom templates"""
    custom_templates = [
        PromptTemplate("test", "Test {product_category}", "general", "global", 1.0)
    ]
    
    generator = PromptGenerator(templates=custom_templates)
    
    prompts = generator.generate_prompts(
        brand_name="HubSpot",
        product_category="CRM",
        competitors=[],
        max_prompts=10
    )
    
    assert len(prompts) == 1
    assert prompts[0].query_text == "Test CRM"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
