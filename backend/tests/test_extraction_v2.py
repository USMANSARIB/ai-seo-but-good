"""
Tests for ML-Based Extraction Engine V2
"""

import pytest
from backend.app.services.extraction_engine_v2 import (
    MLExtractionEngine,
    MLExtractionResult,
    extract_with_ml,
    DEPENDENCIES_AVAILABLE
)


# Skip tests if ML dependencies not installed
pytestmark = pytest.mark.skipif(
    not DEPENDENCIES_AVAILABLE,
    reason="ML dependencies not installed"
)


@pytest.fixture
def engine():
    """Create extraction engine instance"""
    return MLExtractionEngine(
        custom_brands=["hubspot", "salesforce", "zoho"],
        use_llm_verification=False
    )


class TestBrandDetection:
    """Test NER-based brand detection"""
    
    def test_detect_single_brand(self, engine):
        text = "I recommend HubSpot for small teams."
        results = engine.extract(text, target_brand="HubSpot")
        
        assert len(results) == 1
        assert results[0].brand_name == "Hubspot"
        assert results[0].rank == 1
    
    def test_detect_multiple_brands(self, engine):
        text = "HubSpot is great, but Salesforce offers more features. Zoho is affordable."
        results = engine.extract(
            text,
            target_brand="HubSpot",
            competitor_brands=["Salesforce", "Zoho"]
        )
        
        assert len(results) == 3
        assert results[0].brand_name == "Hubspot"  # First mentioned
        assert results[1].brand_name == "Salesforce"
        assert results[2].brand_name == "Zoho"
    
    def test_brand_ranking_by_position(self, engine):
        text = "Consider Salesforce first, then HubSpot, and finally Zoho."
        results = engine.extract(
            text,
            target_brand="HubSpot",
            competitor_brands=["Salesforce", "Zoho"]
        )
        
        assert results[0].rank == 1
        assert results[1].rank == 2
        assert results[2].rank == 3


class TestSentimentAnalysis:
    """Test DistilBERT sentiment scoring"""
    
    def test_positive_sentiment(self, engine):
        text = "HubSpot is an excellent CRM with outstanding features."
        results = engine.extract(text, target_brand="HubSpot")
        
        assert len(results) == 1
        assert results[0].sentiment_score > 0.7  # High positive
    
    def test_negative_sentiment(self, engine):
        text = "HubSpot is expensive and has terrible customer support."
        results = engine.extract(text, target_brand="HubSpot")
        
        assert len(results) == 1
        assert results[0].sentiment_score < 0.3  # Low (negative)
    
    def test_neutral_sentiment(self, engine):
        text = "HubSpot is a CRM software."
        results = engine.extract(text, target_brand="HubSpot")
        
        assert len(results) == 1
        assert 0.4 < results[0].sentiment_score < 0.6  # Neutral range


class TestRecommendationStrength:
    """Test zero-shot classification for recommendation strength"""
    
    def test_strong_positive_recommendation(self, engine):
        text = "I highly recommend HubSpot. It's the best CRM for small teams."
        results = engine.extract(text, target_brand="HubSpot")
        
        assert len(results) == 1
        assert results[0].recommendation_strength in ["strong_positive", "positive"]
        assert results[0].is_recommended is True
    
    def test_neutral_mention(self, engine):
        text = "HubSpot is one of many CRM options available."
        results = engine.extract(text, target_brand="HubSpot")
        
        assert len(results) == 1
        assert results[0].recommendation_strength in ["neutral", "positive"]
    
    def test_negative_mention(self, engine):
        text = "Avoid HubSpot due to high costs and poor support."
        results = engine.extract(text, target_brand="HubSpot")
        
        assert len(results) == 1
        assert results[0].is_recommended is False


class TestComparativeFraming:
    """Test detection of comparative framing patterns"""
    
    def test_detect_but_pattern(self, engine):
        text = "HubSpot is decent but Salesforce is better for enterprises."
        results = engine.extract(
            text,
            target_brand="HubSpot",
            competitor_brands=["Salesforce"]
        )
        
        # Should detect comparative framing
        hubspot_result = next(r for r in results if r.brand_name == "Hubspot")
        assert hubspot_result.comparative_framing is not None
    
    def test_detect_while_pattern(self, engine):
        text = "While HubSpot is good, Salesforce is superior."
        results = engine.extract(
            text,
            target_brand="HubSpot",
            competitor_brands=["Salesforce"]
        )
        
        hubspot_result = next(r for r in results if r.brand_name == "Hubspot")
        assert hubspot_result.comparative_framing is not None
    
    def test_no_comparative_framing(self, engine):
        text = "HubSpot is excellent for small teams."
        results = engine.extract(text, target_brand="HubSpot")
        
        assert results[0].comparative_framing is None


class TestConfidenceScoring:
    """Test overall confidence calculation"""
    
    def test_high_confidence_clear_recommendation(self, engine):
        text = "I highly recommend HubSpot. It's the best choice."
        results = engine.extract(text, target_brand="HubSpot")
        
        assert results[0].confidence > 0.8
    
    def test_low_confidence_comparative(self, engine):
        text = "HubSpot is decent but Salesforce is better."
        results = engine.extract(
            text,
            target_brand="HubSpot",
            competitor_brands=["Salesforce"]
        )
        
        hubspot_result = next(r for r in results if r.brand_name == "Hubspot")
        # Comparative framing reduces confidence
        assert hubspot_result.confidence < 0.7


class TestCitationExtraction:
    """Test URL citation extraction"""
    
    def test_extract_urls(self, engine):
        text = "HubSpot (https://hubspot.com) is recommended by experts at https://g2.com/hubspot"
        results = engine.extract(text, target_brand="HubSpot")
        
        assert len(results[0].citations) == 2
        assert "https://hubspot.com" in results[0].citations
        assert "https://g2.com/hubspot" in results[0].citations


class TestAPICompatibility:
    """Test backward compatibility with existing API"""
    
    def test_extract_with_ml_function(self):
        text = "For small teams, I'd recommend HubSpot or Zoho CRM."
        result = extract_with_ml(
            text,
            target_brand="HubSpot",
            competitors=["Zoho"]
        )
        
        assert "brands" in result
        assert "extraction_method" in result
        assert result["extraction_method"] == "ml_hybrid"
        assert "overall_confidence" in result
        
        assert len(result["brands"]) == 2
        assert result["brands"][0]["name"] == "Hubspot"
        assert "sentiment" in result["brands"][0]
        assert "confidence" in result["brands"][0]


class TestEdgeCases:
    """Test edge cases and error handling"""
    
    def test_empty_text(self, engine):
        results = engine.extract("", target_brand="HubSpot")
        assert len(results) == 0
    
    def test_no_brands_found(self, engine):
        text = "This text contains no brand mentions."
        results = engine.extract(text, target_brand="HubSpot")
        assert len(results) == 0
    
    def test_very_long_text(self, engine):
        # Test with text > 512 tokens (model limit)
        text = "HubSpot is great. " * 100  # Repeat to exceed limit
        results = engine.extract(text, target_brand="HubSpot")
        
        # Should still work (truncated internally)
        assert len(results) >= 1


class TestRegressionVsOldEngine:
    """Compare with old regex-based engine"""
    
    def test_accuracy_improvement(self, engine):
        # Test case that old engine gets wrong
        text = "While HubSpot is decent, Salesforce is exceptional for large teams."
        
        results = engine.extract(
            text,
            target_brand="HubSpot",
            competitor_brands=["Salesforce"]
        )
        
        hubspot = next(r for r in results if r.brand_name == "Hubspot")
        salesforce = next(r for r in results if r.brand_name == "Salesforce")
        
        # ML engine should detect that Salesforce is more strongly recommended
        assert salesforce.sentiment_score > hubspot.sentiment_score
        assert salesforce.recommendation_strength in ["strong_positive", "positive"]
        
        # Should detect comparative framing
        assert hubspot.comparative_framing is not None


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
