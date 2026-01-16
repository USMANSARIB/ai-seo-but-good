"""
Entity Relationship Tracker (Phase 3: Extraction Upgrade)

Upgrades extraction from simple keyword matching to an Entity Relationship Tracker.
Quantifies the 'Narrative Profile' of brands using Co-Occurrence Matrices and NLP.
"""

import math
from typing import List, Dict, Optional, Tuple, Any
from collections import defaultdict
import re
from dataclasses import dataclass

# Dependency Guard for Demo Environments (Where C++ Build Tools might be missing)
try:
    import spacy
    import numpy as np
    import pandas as pd
    HAS_DEPS = True
except ImportError:
    HAS_DEPS = False
    print("Warning: NLP dependencies (spacy, numpy, pandas) not found. Switching to Regex 'Lite' Mode.")
    
    # Mock Pandas DataFrame for Type Hinting Compatibility
    class MockDataFrame:
        def __init__(self, data=None):
            self._data = data or {}
            self.columns = list(list(data.values())[0].keys()) if data else []
            self.index = list(data.keys()) if data else []
            
        def to_dict(self):
            return self._data
            
        def fillna(self, val):
            return self
            
        @property
        def T(self):
            # No-op for the dict structure we return in lite mode
            return self
            
        def loc(self, row, col=None):
            # Mock .loc[row, col] access
            # This is tricky without real pandas, so we'll implement a custom accessor
            pass
            
    pd = MockDataFrame # Alias for type hints to not crash

@dataclass
class AssociationScore:
    brand: str
    category: str
    score: float
    frequency: int
    avg_proximity: float

@dataclass
class GapInsight:
    category: str
    description: str
    winning_brand: Optional[str]
    opportunity_score: float

class EntityRelationshipTracker:
    """
    Tracks semantic associations between brands and concepts.
    """
    
    # Define Semantic Categories (The Columns of our Matrix)
    SENTIMENT_CATEGORIES = {
        "security": ["secure", "compliant", "soc2", "encrypt", "vuln", "safety", "privacy"],
        "cost": ["cheap", "expensive", "afford", "pric", "budget", "cost", "free"],
        "ease_of_use": ["easy", "simple", "intuitive", "beginner", "user-friendly", "clean"],
        "complexity": ["complex", "difficult", "confusing", "technical", "hard", "steep"],
        "performance": ["fast", "slow", "lag", "speed", "performan", "latency"],
        "innovation": ["innovat", "ai", "modern", "future", "cutting-edge", "new"],
        "support": ["support", "help", "doc", "service", "community"]
    }

    def __init__(self, spacy_model: str = "en_core_web_sm"):
        self.nlp = None
        if HAS_DEPS:
            try:
                self.nlp = spacy.load(spacy_model)
            except:
                print("Spacy model not found. Run: python -m spacy download en_core_web_sm")

    def process_text(self, text: str, brands: List[str]):
        """
        Generates the Co-Occurrence Matrix.
        Returns a Pandas DataFrame (or MockDataFrame in Lite Mode).
        """
        if HAS_DEPS and self.nlp:
            return self._process_with_spacy(text, brands)
        else:
            return self._process_with_regex(text, brands)

    def _process_with_spacy(self, text: str, brands: List[str]):
        doc = self.nlp(text)
        matrix_data = defaultdict(lambda: defaultdict(float))
        
        # 1. Identify Brand Occurrences
        brand_spans = []
        for brand in brands:
            for match in re.finditer(re.escape(brand), text, re.IGNORECASE):
                span = doc.char_span(match.start(), match.end())
                if span:
                    brand_spans.append((brand, span))

        # 2. Sliding Window Analysis
        window_size = 15
        for brand_name, brand_token in brand_spans:
            start_i = max(0, brand_token.start - window_size)
            end_i = min(len(doc), brand_token.end + window_size)
            window_text = doc[start_i:end_i].text.lower()
            
            for category, keywords in self.SENTIMENT_CATEGORIES.items():
                for keyword in keywords:
                    if keyword in window_text:
                        matrix_data[brand_name][category] += 1.0
                        break 
        
        # Normalize
        final_matrix = {}
        total_mentions = len(brand_spans) if brand_spans else 1
        return self._build_matrix(brands, matrix_data, total_mentions)

    def _process_with_regex(self, text: str, brands: List[str]):
        """Fallback Regex Logic for Lite Mode"""
        matrix_data = defaultdict(lambda: defaultdict(float))
        
        # Split text into "chunks" (approximate sentences)
        chunks = re.split(r'[.!?]', text)
        
        total_occurrences = 0
        for chunk in chunks:
            chunk_lower = chunk.lower()
            for brand in brands:
                if brand.lower() in chunk_lower:
                    total_occurrences += 1
                    # Check co-occurrence in this sentence
                    for category, keywords in self.SENTIMENT_CATEGORIES.items():
                        for keyword in keywords:
                            if keyword in chunk_lower:
                                matrix_data[brand][category] += 1.0
                                break
        
        # Normalize
        total_mentions = total_occurrences if total_occurrences > 0 else 1
        return self._build_matrix(brands, matrix_data, total_mentions)

    def _build_matrix(self, brands, matrix_data, total_mentions):
        final_matrix = {}
        for brand in brands:
            final_matrix[brand] = {}
            for cat in self.SENTIMENT_CATEGORIES.keys():
                raw_score = matrix_data[brand][cat]
                norm_score = (raw_score / total_mentions) * 10
                final_matrix[brand][cat] = round(norm_score, 2)
        
        if HAS_DEPS:
            # Return real transposed DataFrame
            return pd.DataFrame(final_matrix).fillna(0).T
        else:
            # Return Mock DataFrame wrapper around the dict
            # The structure is {brand: {cat: score}}
            # To match the DataFrame structure (Rows=Brands), we keep it as is
            # (Because calling code expects .to_dict() which creates {Brand: {Cat: Val}})
            # Wait, standard to_dict of DF gives {Col: {Row: Val}}. 
            # If we returned {Brand: {Cat: Val}}, that matches a "Transposed" DF where Index=Brand.
            return pd(final_matrix) # Returns MockDataFrame

    def analyze_gaps(self, matrix, your_brand: str, competitor: str) -> List[GapInsight]:
        """
        Compares Your Brand vs Competitor.
        Handles both Real DF and Mock Wrapper.
        """
        insights = []
        
        # Handle Data Access
        if HAS_DEPS:
            # Real Pandas logic
            if your_brand not in matrix.index or competitor not in matrix.index:
                return []
            
            categories = matrix.columns
            def get_score(b, c): return matrix.loc[b, c]
        else:
            # Mock Dict logic (matrix._data is {Brand: {Cat: Val}})
            data = matrix.to_dict()
            if your_brand not in data or competitor not in data:
                return []
            
            categories = self.SENTIMENT_CATEGORIES.keys()
            def get_score(b, c): return data.get(b, {}).get(c, 0.0)

        for category in categories:
            your_score = get_score(your_brand, category)
            comp_score = get_score(competitor, category)
            
            diff = comp_score - your_score
            
            if diff > 2.0:
                insights.append(GapInsight(
                    category=category,
                    description=f"{competitor} owns '{category}' (Score: {comp_score} vs {your_score}).",
                    winning_brand=competitor,
                    opportunity_score=diff
                ))
            elif your_score < 1.0 and comp_score < 1.0:
                 insights.append(GapInsight(
                    category=category,
                    description=f"Semantic Vacuum: No brand is associated with '{category}'. Opportunity to claim.",
                    winning_brand=None,
                    opportunity_score=5.0
                ))
                 
        return sorted(insights, key=lambda x: x.opportunity_score, reverse=True)

    def generate_perceptual_map_data(self, matrix) -> Dict[str, List[Dict]]:
        """
        Generates X,Y coordinates.
        """
        plot_data = []
        
        # Access Logic
        if HAS_DEPS:
            brands = matrix.index
            def get_val(b, c): return matrix.loc[b].get(c, 0)
        else:
            data = matrix.to_dict()
            brands = data.keys()
            def get_val(b, c): return data.get(b, {}).get(c, 0)
        
        for brand in brands:
            ease = get_val(brand, "ease_of_use")
            complexity = get_val(brand, "complexity")
            x_val = ease - complexity
            
            innov = get_val(brand, "innovation")
            cost = get_val(brand, "cost")
            y_val = innov - (cost * 0.5)
            
            # Sum for bubble size
            size = sum([get_val(brand, c) for c in self.SENTIMENT_CATEGORIES.keys()])
            
            plot_data.append({
                "brand": brand,
                "x": round(x_val, 2),
                "y": round(y_val, 2),
                "size": round(size, 2)
            })
            
        return {"data": plot_data}
