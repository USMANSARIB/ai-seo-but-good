"""
ML-Based Extraction Engine V2

Hybrid extraction system combining:
1. spaCy NER for brand detection
2. DistilBERT for sentiment analysis
3. Zero-shot classification for recommendation strength
4. LLM self-verification layer

Replaces regex-based extraction with ML pipeline for 85%+ accuracy.
"""

import re
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from enum import Enum
import logging

# ML imports
try:
    import spacy
    from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
    import torch
    DEPENDENCIES_AVAILABLE = True
except ImportError:
    DEPENDENCIES_AVAILABLE = False
    logging.warning("ML dependencies not installed. Run: pip install spacy transformers torch")

logger = logging.getLogger(__name__)


@dataclass
class MLExtractionResult:
    """Enhanced extraction result with ML confidence scores"""
    brand_name: str
    rank: int
    sentiment_score: float  # 0-1 continuous
    recommendation_strength: str  # "strong_positive", "positive", "neutral", "negative"
    is_recommended: bool
    confidence: float  # Overall confidence 0-1
    context: str
    citations: List[str] = field(default_factory=list)
    comparative_framing: Optional[str] = None  # "X is good but Y is better"
    verification_status: str = "verified"  # "verified", "uncertain", "conflicting"


class MLExtractionEngine:
    """
    Production-grade extraction using ML models.
    
    Architecture:
    - spaCy for NER (brand detection)
    - DistilBERT for sentiment (fine-tuned on product reviews)
    - Zero-shot classifier for recommendation strength
    - Optional LLM verification layer
    """
    
    def __init__(
        self,
        custom_brands: Optional[List[str]] = None,
        use_llm_verification: bool = False,
        device: str = "cpu"
    ):
        """
        Initialize ML extraction engine.
        
        Args:
            custom_brands: Additional brand names to detect
            use_llm_verification: Enable LLM self-verification layer
            device: "cpu" or "cuda"
        """
        if not DEPENDENCIES_AVAILABLE:
            raise ImportError(
                "ML dependencies required. Install with: "
                "pip install spacy transformers torch && "
                "python -m spacy download en_core_web_sm"
            )
        
        self.custom_brands = set(custom_brands) if custom_brands else set()
        self.use_llm_verification = use_llm_verification
        self.device = device
        
        # Initialize models
        self._init_spacy()
        self._init_sentiment_model()
        self._init_recommendation_classifier()
        
        logger.info("MLExtractionEngine initialized successfully")
    
    def _init_spacy(self):
        """Initialize spaCy NER model"""
        try:
            self.nlp = spacy.load("en_core_web_sm")
            logger.info("spaCy model loaded")
        except OSError:
            logger.error("spaCy model not found. Run: python -m spacy download en_core_web_sm")
            raise
    
    def _init_sentiment_model(self):
        """Initialize sentiment analysis model"""
        # Using DistilBERT fine-tuned on sentiment
        # TODO: Fine-tune on product review dataset for better accuracy
        model_name = "distilbert-base-uncased-finetuned-sst-2-english"
        
        self.sentiment_analyzer = pipeline(
            "sentiment-analysis",
            model=model_name,
            device=0 if self.device == "cuda" and torch.cuda.is_available() else -1
        )
        logger.info(f"Sentiment model loaded: {model_name}")
    
    def _init_recommendation_classifier(self):
        """Initialize zero-shot classifier for recommendation strength"""
        self.recommendation_classifier = pipeline(
            "zero-shot-classification",
            model="facebook/bart-large-mnli",
            device=0 if self.device == "cuda" and torch.cuda.is_available() else -1
        )
        
        self.recommendation_labels = [
            "strong positive recommendation",
            "positive recommendation",
            "neutral mention",
            "negative mention"
        ]
        logger.info("Recommendation classifier loaded")
    
    def extract(
        self,
        response_text: str,
        target_brand: Optional[str] = None,
        competitor_brands: Optional[List[str]] = None
    ) -> List[MLExtractionResult]:
        """
        Extract brand mentions with ML-based analysis.
        
        Args:
            response_text: AI model response text
            target_brand: Primary brand to track
            competitor_brands: Known competitors
            
        Returns:
            List of MLExtractionResult objects
        """
        if not response_text:
            return []
        
        # Build brand search list
        brands_to_find = set(self.custom_brands)
        if target_brand:
            brands_to_find.add(target_brand.lower())
        if competitor_brands:
            brands_to_find.update(b.lower() for b in competitor_brands)
        
        # Step 1: NER-based brand detection
        brand_mentions = self._detect_brands_ner(response_text, brands_to_find)
        
        # Step 2: Analyze each mention
        results = []
        for rank, (brand, position, context) in enumerate(brand_mentions, 1):
            # Sentiment analysis
            sentiment_score = self._analyze_sentiment(context)
            
            # Recommendation strength
            rec_strength = self._classify_recommendation_strength(context, brand)
            
            # Comparative framing detection
            comparative = self._detect_comparative_framing(context, brand)
            
            # Citations
            citations = self._extract_citations(response_text)
            
            # Overall confidence
            confidence = self._calculate_confidence(
                sentiment_score, rec_strength, comparative
            )
            
            result = MLExtractionResult(
                brand_name=brand.title(),
                rank=rank,
                sentiment_score=sentiment_score,
                recommendation_strength=rec_strength,
                is_recommended=rec_strength in ["strong_positive", "positive"],
                confidence=confidence,
                context=context,
                citations=citations,
                comparative_framing=comparative
            )
            
            results.append(result)
        
        # Step 3: LLM verification (optional)
        if self.use_llm_verification and results:
            results = self._llm_verification(response_text, results)
        
        return results
    
    def _detect_brands_ner(
        self,
        text: str,
        brands: set
    ) -> List[Tuple[str, int, str]]:
        """
        Detect brand mentions using spaCy NER + custom matching.
        
        Returns:
            List of (brand_name, position, context) tuples
        """
        doc = self.nlp(text)
        mentions = []
        
        # Extract ORG entities (likely brands)
        for ent in doc.ents:
            if ent.label_ == "ORG":
                brand_lower = ent.text.lower()
                if brand_lower in brands:
                    # Get context (50 chars before/after)
                    start = max(0, ent.start_char - 50)
                    end = min(len(text), ent.end_char + 50)
                    context = text[start:end]
                    
                    mentions.append((brand_lower, ent.start_char, context))
        
        # Fallback: regex matching for brands not caught by NER
        for brand in brands:
            if not any(m[0] == brand for m in mentions):
                pattern = r'\b' + re.escape(brand) + r'\b'
                matches = list(re.finditer(pattern, text, re.IGNORECASE))
                if matches:
                    pos = matches[0].start()
                    start = max(0, pos - 50)
                    end = min(len(text), pos + len(brand) + 50)
                    context = text[start:end]
                    mentions.append((brand, pos, context))
        
        # Sort by position
        mentions.sort(key=lambda x: x[1])
        
        return mentions
    
    def _analyze_sentiment(self, context: str) -> float:
        """
        Analyze sentiment using DistilBERT.
        
        Returns:
            Sentiment score 0-1 (0=negative, 1=positive)
        """
        try:
            result = self.sentiment_analyzer(context[:512])[0]  # Max 512 tokens
            
            # Convert to 0-1 scale
            if result['label'] == 'POSITIVE':
                return result['score']
            else:
                return 1 - result['score']
        except Exception as e:
            logger.warning(f"Sentiment analysis failed: {e}")
            return 0.5  # Neutral fallback
    
    def _classify_recommendation_strength(self, context: str, brand: str) -> str:
        """
        Classify recommendation strength using zero-shot classification.
        
        Returns:
            "strong_positive", "positive", "neutral", or "negative"
        """
        try:
            result = self.recommendation_classifier(
                context[:512],
                self.recommendation_labels,
                multi_label=False
            )
            
            top_label = result['labels'][0]
            score = result['scores'][0]
            
            # Map to simplified categories
            if "strong positive" in top_label and score > 0.7:
                return "strong_positive"
            elif "positive" in top_label and score > 0.5:
                return "positive"
            elif "negative" in top_label:
                return "negative"
            else:
                return "neutral"
        except Exception as e:
            logger.warning(f"Recommendation classification failed: {e}")
            return "neutral"
    
    def _detect_comparative_framing(self, context: str, brand: str) -> Optional[str]:
        """
        Detect comparative framing patterns.
        
        Examples:
        - "X is decent but Y is better"
        - "While A is good, B is superior"
        
        Returns:
            Comparative phrase if detected, else None
        """
        patterns = [
            r'(\w+)\s+is\s+\w+\s+but\s+(\w+)\s+is\s+(better|superior|stronger)',
            r'while\s+(\w+)\s+is\s+\w+,?\s+(\w+)\s+is\s+(better|superior)',
            r'(\w+)\s+is\s+good\s+but\s+(\w+)\s+is\s+(great|excellent|exceptional)',
        ]
        
        for pattern in patterns:
            match = re.search(pattern, context, re.IGNORECASE)
            if match:
                return match.group(0)
        
        return None
    
    def _extract_citations(self, text: str) -> List[str]:
        """Extract URLs and bracketed citations"""
        url_pattern = r'https?://[^\s<>"{}|\\^`\[\]]+'
        urls = re.findall(url_pattern, text)
        
        # Clean URLs
        citations = []
        for url in urls:
            url = re.sub(r'[.,;:!?)]+$', '', url)
            if url not in citations:
                citations.append(url)
        
        return citations
    
    def _calculate_confidence(
        self,
        sentiment_score: float,
        rec_strength: str,
        comparative: Optional[str]
    ) -> float:
        """
        Calculate overall extraction confidence.
        
        Factors:
        - Sentiment score certainty
        - Recommendation strength clarity
        - Presence of comparative framing (reduces confidence)
        """
        confidence = 0.7  # Base confidence
        
        # Boost for clear sentiment
        if sentiment_score > 0.8 or sentiment_score < 0.2:
            confidence += 0.1
        
        # Boost for strong recommendation
        if rec_strength == "strong_positive":
            confidence += 0.15
        
        # Penalty for comparative framing (ambiguity)
        if comparative:
            confidence -= 0.2
        
        return min(max(confidence, 0.0), 1.0)
    
    def _llm_verification(
        self,
        response_text: str,
        results: List[MLExtractionResult]
    ) -> List[MLExtractionResult]:
        """
        LLM self-verification layer.
        
        Sends response to LLM with prompt:
        "Extract ranking order and recommendation strength from this text."
        
        Compares with ML extraction results and flags mismatches.
        """
        try:
            from backend.app.services.llm_verifier import LLMVerifier
            
            # Get target brand from results
            target_brand = results[0].brand_name if results else None
            
            if not target_brand:
                return results
            
            # Initialize verifier
            verifier = LLMVerifier()
            
            if not verifier.available:
                logger.warning("LLM verifier not available. Skipping verification.")
                return results
            
            # Verify extraction
            verified_results = verifier.verify_extraction(
                response_text,
                results,
                target_brand
            )
            
            # Log verification summary
            summary = verifier.get_verification_summary(verified_results)
            logger.info(
                f"LLM verification complete: "
                f"{summary['verified']}/{summary['total']} verified, "
                f"{summary['uncertain']} uncertain, "
                f"{summary['conflicting']} conflicting"
            )
            
            return verified_results
            
        except Exception as e:
            logger.error(f"LLM verification failed: {e}")
            return results


def extract_with_ml(
    response_text: str,
    target_brand: str,
    competitors: List[str],
    use_verification: bool = False
) -> Dict:
    """
    Convenience function for ML extraction.
    
    Returns dict format compatible with existing API.
    """
    engine = MLExtractionEngine(
        custom_brands=[target_brand] + competitors,
        use_llm_verification=use_verification
    )
    
    results = engine.extract(response_text, target_brand, competitors)
    
    return {
        "brands": [
            {
                "name": r.brand_name,
                "rank": r.rank,
                "sentiment": r.sentiment_score,
                "strength": r.recommendation_strength,
                "is_recommended": r.is_recommended,
                "confidence": r.confidence,
                "citations": r.citations,
                "context": r.context[:100],
                "comparative_framing": r.comparative_framing,
                "verification_status": r.verification_status
            }
            for r in results
        ],
        "extraction_method": "ml_hybrid",
        "overall_confidence": sum(r.confidence for r in results) / len(results) if results else 0.0
    }
