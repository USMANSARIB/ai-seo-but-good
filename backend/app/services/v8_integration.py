"""
V8 Integration Layer

Connects new ML extraction and probabilistic SoM to existing system.
Provides backward-compatible API while enabling new features.
"""

from typing import List, Dict, Optional
import logging
from datetime import datetime

from backend.app.services.extraction_engine_v2 import MLExtractionEngine, extract_with_ml
from backend.app.services.som_calculator_v2 import ProbabilisticSoMCalculator, SoMSnapshot
from backend.app.services.llm_verifier import verify_with_llm

logger = logging.getLogger(__name__)


class V8IntegrationService:
    """
    Integration service for V8 features.
    
    Provides unified interface for:
    - ML extraction with optional LLM verification
    - Probabilistic SoM calculation
    - Backward compatibility with V7 API
    """
    
    def __init__(
        self,
        use_ml_extraction: bool = True,
        use_llm_verification: bool = False,
        use_probabilistic_som: bool = True
    ):
        """
        Initialize V8 integration service.
        
        Args:
            use_ml_extraction: Use ML extraction (vs old regex)
            use_llm_verification: Enable LLM verification layer
            use_probabilistic_som: Use probabilistic SoM (vs simple average)
        """
        self.use_ml_extraction = use_ml_extraction
        self.use_llm_verification = use_llm_verification
        self.use_probabilistic_som = use_probabilistic_som
        
        # Initialize engines
        if use_ml_extraction:
            self.extraction_engine = MLExtractionEngine(
                use_llm_verification=use_llm_verification
            )
        
        if use_probabilistic_som:
            self.som_calculator = ProbabilisticSoMCalculator()
    
    def extract_from_response(
        self,
        response_text: str,
        target_brand: str,
        competitor_brands: List[str],
        model_name: str = "chatgpt"
    ) -> Dict:
        """
        Extract brand mentions from AI response.
        
        Compatible with V7 API, enhanced with V8 features.
        
        Args:
            response_text: AI model response
            target_brand: Primary brand
            competitor_brands: Known competitors
            model_name: AI model name
            
        Returns:
            Extraction result with V8 enhancements
        """
        if self.use_ml_extraction:
            # V8: ML extraction
            results = self.extraction_engine.extract(
                response_text,
                target_brand,
                competitor_brands
            )
            
            # Convert to V7-compatible format
            brands = []
            for r in results:
                brands.append({
                    "name": r.brand_name,
                    "rank": r.rank,
                    "strength": r.recommendation_strength,
                    "is_recommended": r.is_recommended,
                    "citations": r.citations,
                    "context": r.context[:100],
                    # V8 enhancements
                    "sentiment_score": r.sentiment_score,
                    "confidence": r.confidence,
                    "verification_status": r.verification_status,
                    "comparative_framing": r.comparative_framing
                })
            
            return {
                "model_name": model_name,
                "brands": brands,
                "extraction_method": "ml_hybrid",
                "overall_confidence": sum(r.confidence for r in results) / len(results) if results else 0.0
            }
        else:
            # V7: Legacy regex extraction
            from backend.app.services.extraction_engine import extract_from_response as legacy_extract
            return legacy_extract(response_text, target_brand, competitor_brands)
    
    def calculate_som(
        self,
        brand_name: str,
        scan_results: List[Dict],
        competitor_results: Optional[Dict[str, List[Dict]]] = None
    ) -> Dict:
        """
        Calculate Share of Model.
        
        Compatible with V7 API, enhanced with V8 probabilistic features.
        
        Args:
            brand_name: Target brand
            scan_results: List of scan result dicts
            competitor_results: Dict of {competitor: [results]}
            
        Returns:
            SoM result with V8 enhancements
        """
        if not scan_results:
            return {
                "brand_name": brand_name,
                "som_percentage": 0.0,
                "method": "none"
            }
        
        if self.use_probabilistic_som and len(scan_results) >= 3:
            # V8: Probabilistic SoM
            
            # Convert to SoMSnapshot objects
            snapshots = []
            for result in scan_results:
                # Calculate weighted mentions for this result
                mentions = result.get("mentions", [])
                weighted = self.som_calculator.calculate_weighted_mentions(
                    mentions,
                    use_exponential_decay=True
                )
                total_prompts = result.get("total_prompts", 1)
                som_pct = (weighted / total_prompts * 100) if total_prompts > 0 else 0.0
                
                snapshot = SoMSnapshot(
                    timestamp=datetime.fromisoformat(result.get("timestamp", datetime.now().isoformat())),
                    brand_name=brand_name,
                    model_name=result.get("model_name", "unknown"),
                    weighted_mentions=weighted,
                    total_prompts=total_prompts,
                    som_percentage=som_pct
                )
                snapshots.append(snapshot)
            
            # Convert competitor results
            comp_snapshots = None
            if competitor_results:
                comp_snapshots = {}
                for comp, results in competitor_results.items():
                    comp_snaps = []
                    for result in results:
                        mentions = result.get("mentions", [])
                        weighted = self.som_calculator.calculate_weighted_mentions(
                            mentions,
                            use_exponential_decay=True
                        )
                        total_prompts = result.get("total_prompts", 1)
                        som_pct = (weighted / total_prompts * 100) if total_prompts > 0 else 0.0
                        
                        comp_snaps.append(SoMSnapshot(
                            timestamp=datetime.fromisoformat(result.get("timestamp", datetime.now().isoformat())),
                            brand_name=comp,
                            model_name=result.get("model_name", "unknown"),
                            weighted_mentions=weighted,
                            total_prompts=total_prompts,
                            som_percentage=som_pct
                        ))
                    comp_snapshots[comp] = comp_snaps
            
            # Calculate probabilistic SoM
            result = self.som_calculator.calculate_som(
                brand_name,
                snapshots,
                comp_snapshots
            )
            
            return {
                "brand_name": brand_name,
                "som_percentage": result.rolling_average_som,
                "method": "probabilistic",
                # V8 enhancements
                "current_som": result.current_som,
                "confidence_interval": {
                    "lower": result.confidence_interval_lower,
                    "upper": result.confidence_interval_upper,
                    "margin": (result.confidence_interval_upper - result.confidence_interval_lower) / 2
                },
                "stability_score": result.stability_score,
                "competitive_metrics": {
                    "pressure_index": result.competitive_pressure_index,
                    "rank": result.rank_among_competitors
                },
                "trend": result.trend,
                "scan_count": result.scan_count,
                "model_breakdown": result.model_breakdown
            }
        else:
            # V7: Simple average (fallback for < 3 scans)
            total_weighted = 0.0
            total_prompts = 0
            
            for result in scan_results:
                mentions = result.get("mentions", [])
                weighted = sum(
                    1.0 if m.get("strength") == "high" else
                    0.6 if m.get("strength") == "medium" else
                    0.3
                    for m in mentions
                )
                total_weighted += weighted
                total_prompts += result.get("total_prompts", 1)
            
            som = (total_weighted / total_prompts * 100) if total_prompts > 0 else 0.0
            
            return {
                "brand_name": brand_name,
                "som_percentage": som,
                "method": "simple_average"
            }
    
    def process_scan_result(
        self,
        scan_result: Dict,
        target_brand: str,
        competitor_brands: List[str]
    ) -> Dict:
        """
        Process a complete scan result (extraction + SoM).
        
        Args:
            scan_result: Raw scan result with response_text
            target_brand: Primary brand
            competitor_brands: Known competitors
            
        Returns:
            Processed result with extraction and SoM
        """
        response_text = scan_result.get("response_text", "")
        model_name = scan_result.get("model_name", "chatgpt")
        
        # Extract mentions
        extraction = self.extract_from_response(
            response_text,
            target_brand,
            competitor_brands,
            model_name
        )
        
        # Add to scan result
        scan_result["extraction"] = extraction
        scan_result["mentions"] = extraction.get("brands", [])
        
        return scan_result


# Singleton instance
_v8_service = None


def get_v8_service(
    use_ml_extraction: bool = True,
    use_llm_verification: bool = False,
    use_probabilistic_som: bool = True
) -> V8IntegrationService:
    """Get or create V8 integration service singleton"""
    global _v8_service
    
    if _v8_service is None:
        _v8_service = V8IntegrationService(
            use_ml_extraction=use_ml_extraction,
            use_llm_verification=use_llm_verification,
            use_probabilistic_som=use_probabilistic_som
        )
    
    return _v8_service


# Convenience functions for backward compatibility

def extract_with_v8(
    response_text: str,
    target_brand: str,
    competitor_brands: List[str],
    use_verification: bool = False
) -> Dict:
    """
    Extract brands using V8 ML engine.
    
    Backward-compatible with V7 extract_from_response.
    """
    service = get_v8_service(
        use_ml_extraction=True,
        use_llm_verification=use_verification
    )
    return service.extract_from_response(
        response_text,
        target_brand,
        competitor_brands
    )


def calculate_som_v8(
    brand_name: str,
    scan_results: List[Dict],
    competitor_results: Optional[Dict[str, List[Dict]]] = None
) -> Dict:
    """
    Calculate SoM using V8 probabilistic calculator.
    
    Backward-compatible with V7 calculate_som.
    """
    service = get_v8_service(use_probabilistic_som=True)
    return service.calculate_som(brand_name, scan_results, competitor_results)
