"""
Tests for LLM Verification Layer
"""

import pytest
from unittest.mock import Mock, patch, MagicMock
from backend.app.services.llm_verifier import (
    LLMVerifier,
    LLMVerificationResult,
    verify_with_llm
)


@pytest.fixture
def mock_ml_result():
    """Create mock ML extraction result"""
    result = Mock()
    result.brand_name = "HubSpot"
    result.rank = 1
    result.recommendation_strength = "strong_positive"
    result.confidence = 0.9
    result.verification_status = "unverified"
    return result


@pytest.fixture
def mock_openai_client():
    """Mock OpenAI client for DeepSeek"""
    with patch('backend.app.services.llm_verifier.OpenAI') as mock:
        client = MagicMock()
        mock.return_value = client
        yield client


class TestLLMVerifier:
    """Test LLM verification functionality"""
    
    def test_initialization_with_api_key(self, mock_openai_client):
        """Test verifier initialization with API key"""
        verifier = LLMVerifier(api_key="test-key")
        
        assert verifier.available is True
        assert verifier.api_key == "test-key"
    
    def test_initialization_without_dependencies(self):
        """Test graceful degradation without OpenAI client"""
        with patch('backend.app.services.llm_verifier.OpenAI', side_effect=ImportError):
            verifier = LLMVerifier(api_key="test-key")
            assert verifier.available is False
    
    def test_parse_llm_response_valid_json(self):
        """Test parsing valid LLM JSON response"""
        verifier = LLMVerifier(api_key="test-key")
        
        response = '''
        ```json
        [
          {
            "brand_name": "HubSpot",
            "rank": 1,
            "recommendation_strength": "strong_positive",
            "confidence": 0.95,
            "reasoning": "Explicitly recommended as best choice"
          }
        ]
        ```
        '''
        
        results = verifier._parse_llm_response(response)
        
        assert len(results) == 1
        assert results[0].brand_name == "HubSpot"
        assert results[0].rank == 1
        assert results[0].recommendation_strength == "strong_positive"
        assert results[0].confidence == 0.95
    
    def test_parse_llm_response_without_code_block(self):
        """Test parsing JSON without markdown code block"""
        verifier = LLMVerifier(api_key="test-key")
        
        response = '''
        [{"brand_name": "HubSpot", "rank": 1, "recommendation_strength": "positive", "confidence": 0.8, "reasoning": "Good option"}]
        '''
        
        results = verifier._parse_llm_response(response)
        
        assert len(results) == 1
        assert results[0].brand_name == "HubSpot"
    
    def test_parse_llm_response_invalid_json(self):
        """Test handling of invalid JSON"""
        verifier = LLMVerifier(api_key="test-key")
        
        response = "This is not valid JSON"
        
        results = verifier._parse_llm_response(response)
        
        assert len(results) == 0
    
    def test_find_llm_match(self):
        """Test finding matching brand in LLM results"""
        verifier = LLMVerifier(api_key="test-key")
        
        llm_results = [
            LLMVerificationResult("HubSpot", 1, "strong_positive", 0.9, "test"),
            LLMVerificationResult("Salesforce", 2, "positive", 0.8, "test")
        ]
        
        match = verifier._find_llm_match("hubspot", llm_results)
        
        assert match is not None
        assert match.brand_name == "HubSpot"
    
    def test_find_llm_match_not_found(self):
        """Test when brand not found in LLM results"""
        verifier = LLMVerifier(api_key="test-key")
        
        llm_results = [
            LLMVerificationResult("Salesforce", 1, "positive", 0.8, "test")
        ]
        
        match = verifier._find_llm_match("HubSpot", llm_results)
        
        assert match is None
    
    def test_detect_mismatch_significant_difference(self):
        """Test detection of significant mismatch"""
        verifier = LLMVerifier(api_key="test-key")
        
        ml_result = Mock()
        ml_result.recommendation_strength = "strong_positive"
        
        llm_result = LLMVerificationResult(
            "HubSpot", 1, "negative", 0.8, "test"
        )
        
        mismatch = verifier._detect_mismatch(ml_result, llm_result)
        
        assert mismatch is True
    
    def test_detect_mismatch_agreement(self):
        """Test when ML and LLM agree"""
        verifier = LLMVerifier(api_key="test-key")
        
        ml_result = Mock()
        ml_result.recommendation_strength = "strong_positive"
        
        llm_result = LLMVerificationResult(
            "HubSpot", 1, "strong_positive", 0.9, "test"
        )
        
        mismatch = verifier._detect_mismatch(ml_result, llm_result)
        
        assert mismatch is False
    
    def test_detect_mismatch_minor_difference(self):
        """Test when difference is within threshold"""
        verifier = LLMVerifier(api_key="test-key")
        
        ml_result = Mock()
        ml_result.recommendation_strength = "strong_positive"
        
        llm_result = LLMVerificationResult(
            "HubSpot", 1, "positive", 0.85, "test"
        )
        
        mismatch = verifier._detect_mismatch(ml_result, llm_result)
        
        # Should not be flagged as mismatch (within threshold)
        assert mismatch is False
    
    def test_verification_summary(self):
        """Test verification summary statistics"""
        verifier = LLMVerifier(api_key="test-key")
        
        ml_results = [
            Mock(verification_status="verified"),
            Mock(verification_status="verified"),
            Mock(verification_status="uncertain"),
            Mock(verification_status="conflicting")
        ]
        
        summary = verifier.get_verification_summary(ml_results)
        
        assert summary["total"] == 4
        assert summary["verified"] == 2
        assert summary["uncertain"] == 1
        assert summary["conflicting"] == 1
        assert summary["verification_rate"] == 0.5
    
    def test_verification_summary_empty(self):
        """Test verification summary with no results"""
        verifier = LLMVerifier(api_key="test-key")
        
        summary = verifier.get_verification_summary([])
        
        assert summary["total"] == 0
        assert summary["verification_rate"] == 0.0


class TestVerificationIntegration:
    """Integration tests for verification workflow"""
    
    def test_verify_extraction_marks_verified(self, mock_openai_client, mock_ml_result):
        """Test that matching results are marked as verified"""
        # Mock LLM response
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = '''
        [{"brand_name": "HubSpot", "rank": 1, "recommendation_strength": "strong_positive", "confidence": 0.95, "reasoning": "test"}]
        '''
        mock_openai_client.chat.completions.create.return_value = mock_response
        
        verifier = LLMVerifier(api_key="test-key")
        results = verifier.verify_extraction(
            "HubSpot is the best CRM.",
            [mock_ml_result],
            "HubSpot"
        )
        
        assert results[0].verification_status == "verified"
    
    def test_verify_extraction_marks_uncertain(self, mock_openai_client, mock_ml_result):
        """Test that unmatched results are marked as uncertain"""
        # Mock LLM response with different brand
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = '''
        [{"brand_name": "Salesforce", "rank": 1, "recommendation_strength": "positive", "confidence": 0.8, "reasoning": "test"}]
        '''
        mock_openai_client.chat.completions.create.return_value = mock_response
        
        verifier = LLMVerifier(api_key="test-key")
        results = verifier.verify_extraction(
            "Salesforce is good.",
            [mock_ml_result],
            "HubSpot"
        )
        
        assert results[0].verification_status == "uncertain"
    
    def test_verify_extraction_marks_conflicting(self, mock_openai_client, mock_ml_result):
        """Test that mismatched results are marked as conflicting"""
        # Mock LLM response with conflicting strength
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = '''
        [{"brand_name": "HubSpot", "rank": 1, "recommendation_strength": "negative", "confidence": 0.9, "reasoning": "test"}]
        '''
        mock_openai_client.chat.completions.create.return_value = mock_response
        
        verifier = LLMVerifier(api_key="test-key")
        results = verifier.verify_extraction(
            "HubSpot is expensive.",
            [mock_ml_result],
            "HubSpot"
        )
        
        assert results[0].verification_status == "conflicting"
    
    def test_verify_with_llm_convenience_function(self, mock_openai_client, mock_ml_result):
        """Test convenience function"""
        mock_response = MagicMock()
        mock_response.choices = [MagicMock()]
        mock_response.choices[0].message.content = '''
        [{"brand_name": "HubSpot", "rank": 1, "recommendation_strength": "strong_positive", "confidence": 0.95, "reasoning": "test"}]
        '''
        mock_openai_client.chat.completions.create.return_value = mock_response
        
        results, summary = verify_with_llm(
            "HubSpot is the best.",
            [mock_ml_result],
            "HubSpot",
            api_key="test-key"
        )
        
        assert len(results) == 1
        assert results[0].verification_status == "verified"
        assert summary["verification_rate"] == 1.0


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
