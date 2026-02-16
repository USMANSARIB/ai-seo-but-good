"""
LLM Verification Layer for Extraction Engine

Uses DeepSeek R1 to verify and cross-check ML extraction results.
Flags uncertain extractions and provides self-healing capabilities.
"""

import json
import logging
from typing import List, Dict, Optional
from dataclasses import dataclass, asdict
import re

logger = logging.getLogger(__name__)


@dataclass
class LLMVerificationResult:
    """Result from LLM verification"""
    brand_name: str
    rank: int
    recommendation_strength: str
    confidence: float
    reasoning: str


class LLMVerifier:
    """
    LLM-based verification layer for extraction results.
    
    Uses DeepSeek R1 to:
    1. Extract brands independently
    2. Compare with ML extraction
    3. Flag mismatches
    4. Provide reasoning for discrepancies
    """
    
    def __init__(self, api_key: Optional[str] = None, model: str = "deepseek-chat"):
        """
        Initialize LLM verifier.
        
        Args:
            api_key: DeepSeek API key (or set DEEPSEEK_API_KEY env var)
            model: Model to use (deepseek-chat or deepseek-reasoner)
        """
        self.api_key = api_key
        self.model = model
        self.mismatch_threshold = 0.3  # Flag if confidence delta > 30%
        
        # Try to import DeepSeek client
        try:
            from openai import OpenAI
            self.client = OpenAI(
                api_key=api_key or self._get_api_key(),
                base_url="https://api.deepseek.com"
            )
            self.available = True
        except ImportError:
            logger.warning("OpenAI client not installed. LLM verification disabled.")
            self.available = False
        except Exception as e:
            logger.warning(f"Failed to initialize DeepSeek client: {e}")
            self.available = False
    
    def _get_api_key(self) -> str:
        """Get API key from environment"""
        import os
        api_key = os.getenv("DEEPSEEK_API_KEY")
        if not api_key:
            raise ValueError(
                "DEEPSEEK_API_KEY environment variable not set. "
                "Set it or pass api_key parameter."
            )
        return api_key
    
    def verify_extraction(
        self,
        response_text: str,
        ml_results: List,
        target_brand: str
    ) -> List:
        """
        Verify ML extraction results using LLM.
        
        Args:
            response_text: Original AI response text
            ml_results: List of MLExtractionResult objects
            target_brand: Primary brand being tracked
            
        Returns:
            Updated ml_results with verification_status set
        """
        if not self.available:
            logger.warning("LLM verification not available. Skipping.")
            return ml_results
        
        if not ml_results:
            return ml_results
        
        # Get LLM extraction
        llm_results = self._extract_with_llm(response_text, target_brand)
        
        if not llm_results:
            logger.warning("LLM extraction failed. Skipping verification.")
            return ml_results
        
        # Cross-check each ML result
        for ml_result in ml_results:
            llm_match = self._find_llm_match(ml_result.brand_name, llm_results)
            
            if not llm_match:
                # Brand detected by ML but not LLM
                ml_result.verification_status = "uncertain"
                logger.info(f"Brand {ml_result.brand_name} not confirmed by LLM")
                continue
            
            # Check for mismatches
            mismatch = self._detect_mismatch(ml_result, llm_match)
            
            if mismatch:
                ml_result.verification_status = "conflicting"
                logger.warning(
                    f"Mismatch for {ml_result.brand_name}: "
                    f"ML={ml_result.recommendation_strength}, "
                    f"LLM={llm_match.recommendation_strength}"
                )
            else:
                ml_result.verification_status = "verified"
        
        return ml_results
    
    def _extract_with_llm(
        self,
        response_text: str,
        target_brand: str
    ) -> List[LLMVerificationResult]:
        """
        Extract brands using LLM.
        
        Returns:
            List of LLMVerificationResult objects
        """
        prompt = self._build_extraction_prompt(response_text, target_brand)
        
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": "You are a precise brand mention extraction system. Extract brand names, rankings, and recommendation strength from text. Return only valid JSON."
                    },
                    {
                        "role": "user",
                        "content": prompt
                    }
                ],
                temperature=0.1,  # Low temperature for consistency
                max_tokens=1000
            )
            
            content = response.choices[0].message.content
            
            # Parse JSON response
            results = self._parse_llm_response(content)
            
            return results
            
        except Exception as e:
            logger.error(f"LLM extraction failed: {e}")
            return []
    
    def _build_extraction_prompt(self, response_text: str, target_brand: str) -> str:
        """Build extraction prompt for LLM"""
        return f"""
Extract all brand mentions from the following text and analyze their recommendation strength.

Target brand: {target_brand}

Text:
\"\"\"
{response_text[:2000]}
\"\"\"

Return a JSON array with this exact format:
[
  {{
    "brand_name": "BrandName",
    "rank": 1,
    "recommendation_strength": "strong_positive|positive|neutral|negative",
    "confidence": 0.95,
    "reasoning": "Brief explanation of why this strength was assigned"
  }}
]

Rules:
1. rank = order of first mention (1 = first)
2. recommendation_strength must be one of: strong_positive, positive, neutral, negative
3. confidence = 0.0 to 1.0
4. reasoning = 1-2 sentences explaining the classification

Return ONLY the JSON array, no other text.
"""
    
    def _parse_llm_response(self, content: str) -> List[LLMVerificationResult]:
        """Parse LLM JSON response"""
        try:
            # Extract JSON from response (handle markdown code blocks)
            json_match = re.search(r'```(?:json)?\s*(\[.*?\])\s*```', content, re.DOTALL)
            if json_match:
                json_str = json_match.group(1)
            else:
                # Try to find JSON array directly
                json_match = re.search(r'\[.*?\]', content, re.DOTALL)
                if json_match:
                    json_str = json_match.group(0)
                else:
                    logger.error(f"No JSON found in LLM response: {content[:200]}")
                    return []
            
            data = json.loads(json_str)
            
            results = []
            for item in data:
                result = LLMVerificationResult(
                    brand_name=item.get("brand_name", ""),
                    rank=item.get("rank", 0),
                    recommendation_strength=item.get("recommendation_strength", "neutral"),
                    confidence=item.get("confidence", 0.5),
                    reasoning=item.get("reasoning", "")
                )
                results.append(result)
            
            return results
            
        except json.JSONDecodeError as e:
            logger.error(f"Failed to parse LLM JSON: {e}\nContent: {content[:200]}")
            return []
        except Exception as e:
            logger.error(f"Failed to parse LLM response: {e}")
            return []
    
    def _find_llm_match(
        self,
        brand_name: str,
        llm_results: List[LLMVerificationResult]
    ) -> Optional[LLMVerificationResult]:
        """Find matching brand in LLM results"""
        brand_lower = brand_name.lower()
        
        for llm_result in llm_results:
            if llm_result.brand_name.lower() == brand_lower:
                return llm_result
        
        return None
    
    def _detect_mismatch(
        self,
        ml_result,
        llm_result: LLMVerificationResult
    ) -> bool:
        """
        Detect significant mismatch between ML and LLM results.
        
        Checks:
        1. Recommendation strength disagreement
        2. Confidence delta > threshold
        """
        # Map strengths to numeric scores for comparison
        strength_scores = {
            "strong_positive": 1.0,
            "positive": 0.6,
            "neutral": 0.3,
            "negative": 0.0
        }
        
        ml_score = strength_scores.get(ml_result.recommendation_strength, 0.3)
        llm_score = strength_scores.get(llm_result.recommendation_strength, 0.3)
        
        # Check if scores differ significantly
        score_delta = abs(ml_score - llm_score)
        
        if score_delta > self.mismatch_threshold:
            return True
        
        # Check if one says positive and other says negative
        if (ml_score >= 0.6 and llm_score <= 0.3) or (llm_score >= 0.6 and ml_score <= 0.3):
            return True
        
        return False
    
    def get_verification_summary(self, ml_results: List) -> Dict:
        """
        Generate verification summary statistics.
        
        Returns:
            Dict with verification metrics
        """
        if not ml_results:
            return {
                "total": 0,
                "verified": 0,
                "uncertain": 0,
                "conflicting": 0,
                "verification_rate": 0.0
            }
        
        total = len(ml_results)
        verified = sum(1 for r in ml_results if r.verification_status == "verified")
        uncertain = sum(1 for r in ml_results if r.verification_status == "uncertain")
        conflicting = sum(1 for r in ml_results if r.verification_status == "conflicting")
        
        return {
            "total": total,
            "verified": verified,
            "uncertain": uncertain,
            "conflicting": conflicting,
            "verification_rate": verified / total if total > 0 else 0.0
        }


def verify_with_llm(
    response_text: str,
    ml_results: List,
    target_brand: str,
    api_key: Optional[str] = None
) -> tuple:
    """
    Convenience function for LLM verification.
    
    Returns:
        (verified_results, verification_summary)
    """
    verifier = LLMVerifier(api_key=api_key)
    
    verified_results = verifier.verify_extraction(
        response_text,
        ml_results,
        target_brand
    )
    
    summary = verifier.get_verification_summary(verified_results)
    
    return verified_results, summary
