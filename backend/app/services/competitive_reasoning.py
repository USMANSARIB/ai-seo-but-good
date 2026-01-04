"""
Competitive Reasoning Engine

THE DIFFERENTIATOR - Explains WHY competitors win.

Analyzes:
1. Citation patterns (what AI cites for competitors)
2. Feature language (what terms are associated)
3. Narrative gaps (what you're missing)

Output: Human-readable insights like:
"Competitor A wins because AI cites their GitHub repo and pricing page."
"""

from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from collections import Counter
import re


@dataclass
class CompetitiveInsight:
    """A single insight about why a competitor wins"""
    insight_type: str           # citation_advantage, feature_gap, narrative_gap
    competitor: str
    description: str            # Human-readable explanation
    confidence: float           # 0-1
    evidence: List[str]         # Supporting data points
    action_suggestion: str      # What to do about it


@dataclass
class CompetitiveAnalysis:
    """Full competitive analysis for your brand"""
    your_brand: str
    your_som: float
    top_insights: List[CompetitiveInsight]
    competitor_advantages: Dict[str, List[str]]
    your_strengths: List[str]
    your_gaps: List[str]
    summary: str                # Executive summary


class CompetitiveReasoningEngine:
    """
    Analyzes extraction results to explain competitive dynamics.
    
    Key question: "Why is Competitor X recommended more than us?"
    """
    
    # Feature categories to track
    FEATURE_PATTERNS = {
        "pricing": [r"pric", r"cost", r"free", r"cheap", r"afford", r"budget"],
        "ease_of_use": [r"easy", r"simple", r"intuitive", r"user.?friendly", r"beginner"],
        "integration": [r"integrat", r"connect", r"api", r"plugin", r"extension"],
        "support": [r"support", r"help", r"document", r"community", r"forum"],
        "features": [r"feature", r"powerful", r"robust", r"comprehensive"],
        "scale": [r"scale", r"enterprise", r"large", r"grow"],
        "open_source": [r"open.?source", r"github", r"self.?host"],
        "security": [r"secur", r"complian", r"gdpr", r"hipaa", r"soc"],
    }
    
    def __init__(self, your_brand: str, competitors: List[str]):
        self.your_brand = your_brand.lower()
        self.competitors = [c.lower() for c in competitors]
    
    def analyze(
        self,
        extraction_results: List[Dict],
        som_data: Dict
    ) -> CompetitiveAnalysis:
        """
        Perform competitive analysis.
        
        Args:
            extraction_results: All extraction outputs
            som_data: SoM calculation output
        
        Returns:
            CompetitiveAnalysis with insights
        """
        # Gather data per brand
        brand_data = self._gather_brand_data(extraction_results)
        
        # Analyze citation patterns
        citation_insights = self._analyze_citations(brand_data)
        
        # Analyze feature mentions
        feature_insights = self._analyze_features(brand_data)
        
        # Identify narrative gaps
        gap_insights = self._identify_gaps(brand_data)
        
        # Combine and rank insights
        all_insights = citation_insights + feature_insights + gap_insights
        all_insights.sort(key=lambda x: x.confidence, reverse=True)
        
        # Get your strengths
        your_strengths = self._identify_strengths(brand_data)
        
        # Get your gaps
        your_gaps = self._identify_your_gaps(brand_data)
        
        # Build competitor advantages dict
        competitor_advantages = {}
        for insight in all_insights:
            if insight.competitor:
                if insight.competitor not in competitor_advantages:
                    competitor_advantages[insight.competitor] = []
                competitor_advantages[insight.competitor].append(insight.description)
        
        # Generate summary
        summary = self._generate_summary(som_data, all_insights)
        
        return CompetitiveAnalysis(
            your_brand=self.your_brand.title(),
            your_som=som_data.get("your_som", 0),
            top_insights=all_insights[:5],  # Top 5 insights
            competitor_advantages=competitor_advantages,
            your_strengths=your_strengths,
            your_gaps=your_gaps,
            summary=summary
        )
    
    def _gather_brand_data(self, results: List[Dict]) -> Dict:
        """Aggregate data per brand"""
        data = {}
        
        for result in results:
            for brand_info in result.get("brands", []):
                name = brand_info["name"].lower()
                
                if name not in data:
                    data[name] = {
                        "contexts": [],
                        "citations": [],
                        "strengths": [],
                        "features_mentioned": Counter(),
                        "recommendation_count": 0,
                        "first_position_count": 0
                    }
                
                brand_data = data[name]
                brand_data["contexts"].append(brand_info.get("context", ""))
                brand_data["citations"].extend(brand_info.get("citations", []))
                
                if brand_info.get("is_recommended"):
                    brand_data["recommendation_count"] += 1
                
                if brand_info.get("rank") == 1:
                    brand_data["first_position_count"] += 1
                
                # Analyze context for features
                context = brand_info.get("context", "").lower()
                for feature, patterns in self.FEATURE_PATTERNS.items():
                    for pattern in patterns:
                        if re.search(pattern, context):
                            brand_data["features_mentioned"][feature] += 1
                            break
        
        return data
    
    def _analyze_citations(self, brand_data: Dict) -> List[CompetitiveInsight]:
        """Analyze citation patterns"""
        insights = []
        
        your_citations = set(brand_data.get(self.your_brand, {}).get("citations", []))
        
        for competitor in self.competitors:
            if competitor not in brand_data:
                continue
            
            comp_citations = set(brand_data[competitor].get("citations", []))
            
            # Competitor has more citations
            if len(comp_citations) > len(your_citations):
                diff = len(comp_citations) - len(your_citations)
                
                # Identify what types of pages are cited
                citation_types = self._categorize_citations(list(comp_citations))
                
                insights.append(CompetitiveInsight(
                    insight_type="citation_advantage",
                    competitor=competitor.title(),
                    description=f"{competitor.title()} has {diff} more AI-cited sources. AI frequently cites their {', '.join(citation_types[:2])}.",
                    confidence=min(0.9, 0.5 + diff * 0.1),
                    evidence=list(comp_citations)[:5],
                    action_suggestion=f"Create more linkable content: {', '.join(citation_types[:2])}"
                ))
        
        return insights
    
    def _categorize_citations(self, citations: List[str]) -> List[str]:
        """Categorize citations by page type"""
        categories = []
        
        patterns = {
            "pricing page": r"pric",
            "documentation": r"doc|guide|tutorial",
            "GitHub repo": r"github",
            "blog": r"blog|article",
            "comparison page": r"vs|compar|alternative",
            "features page": r"feature",
        }
        
        for citation in citations:
            citation_lower = citation.lower()
            for category, pattern in patterns.items():
                if re.search(pattern, citation_lower):
                    if category not in categories:
                        categories.append(category)
                    break
        
        return categories if categories else ["web pages"]
    
    def _analyze_features(self, brand_data: Dict) -> List[CompetitiveInsight]:
        """Analyze feature mention patterns"""
        insights = []
        
        your_features = brand_data.get(self.your_brand, {}).get("features_mentioned", Counter())
        
        for competitor in self.competitors:
            if competitor not in brand_data:
                continue
            
            comp_features = brand_data[competitor].get("features_mentioned", Counter())
            
            # Find features competitor is mentioned for but you're not
            for feature, count in comp_features.items():
                your_count = your_features.get(feature, 0)
                
                if count > your_count + 1:  # Significant difference
                    insights.append(CompetitiveInsight(
                        insight_type="feature_gap",
                        competitor=competitor.title(),
                        description=f"{competitor.title()} is associated with '{feature}' {count} times, you only {your_count} times.",
                        confidence=min(0.85, 0.4 + (count - your_count) * 0.1),
                        evidence=[f"{feature}: {competitor.title()}={count}, You={your_count}"],
                        action_suggestion=f"Strengthen your '{feature}' narrative in public content"
                    ))
        
        return insights
    
    def _identify_gaps(self, brand_data: Dict) -> List[CompetitiveInsight]:
        """Identify narrative gaps"""
        insights = []
        
        if self.your_brand not in brand_data:
            return [CompetitiveInsight(
                insight_type="narrative_gap",
                competitor=None,
                description="Your brand was not mentioned in any AI responses. You have zero visibility.",
                confidence=0.95,
                evidence=[],
                action_suggestion="Create authoritative content that AI models can cite"
            )]
        
        your_data = brand_data[self.your_brand]
        
        # Check if not recommended
        if your_data["recommendation_count"] == 0:
            insights.append(CompetitiveInsight(
                insight_type="narrative_gap",
                competitor=None,
                description="You are mentioned but never explicitly recommended. AI sees you but doesn't endorse you.",
                confidence=0.85,
                evidence=[],
                action_suggestion="Create clearer product positioning and comparison content"
            ))
        
        # Check if never first
        if your_data["first_position_count"] == 0 and your_data["recommendation_count"] > 0:
            insights.append(CompetitiveInsight(
                insight_type="narrative_gap",
                competitor=None,
                description="You are recommended but never as the first choice. AI considers you a secondary option.",
                confidence=0.75,
                evidence=[],
                action_suggestion="Identify what makes #1 choices stand out and address those gaps"
            ))
        
        return insights
    
    def _identify_strengths(self, brand_data: Dict) -> List[str]:
        """Identify your strengths"""
        strengths = []
        
        if self.your_brand not in brand_data:
            return strengths
        
        your_data = brand_data[self.your_brand]
        
        if your_data["first_position_count"] > 0:
            strengths.append(f"First choice in {your_data['first_position_count']} responses")
        
        if your_data["recommendation_count"] > 0:
            strengths.append(f"Explicitly recommended {your_data['recommendation_count']} times")
        
        top_features = your_data["features_mentioned"].most_common(3)
        for feature, count in top_features:
            if count > 0:
                strengths.append(f"Known for {feature}")
        
        if your_data["citations"]:
            strengths.append(f"{len(your_data['citations'])} unique citations")
        
        return strengths
    
    def _identify_your_gaps(self, brand_data: Dict) -> List[str]:
        """Identify areas for improvement"""
        gaps = []
        
        if self.your_brand not in brand_data:
            return ["No visibility in AI responses"]
        
        your_data = brand_data[self.your_brand]
        
        # Compare features with all competitors combined
        all_competitor_features = Counter()
        for competitor in self.competitors:
            if competitor in brand_data:
                all_competitor_features.update(brand_data[competitor]["features_mentioned"])
        
        your_features = your_data["features_mentioned"]
        
        for feature, count in all_competitor_features.most_common():
            if feature not in your_features or your_features[feature] < count // 2:
                gaps.append(f"Weak on '{feature}' compared to competitors")
        
        if not your_data["citations"]:
            gaps.append("No citations - your content isn't being referenced")
        
        return gaps[:5]  # Top 5 gaps
    
    def _generate_summary(self, som_data: Dict, insights: List[CompetitiveInsight]) -> str:
        """Generate executive summary"""
        your_som = som_data.get("your_som", 0)
        top_competitor = som_data.get("top_competitor", "Unknown")
        top_som = som_data.get("top_competitor_som", 0)
        
        if your_som >= top_som:
            return f"You lead with {your_som}% Share of Model. Maintain authority by strengthening cited content."
        
        gap = top_som - your_som
        
        if not insights:
            return f"You trail {top_competitor} by {gap:.1f}%. More data needed for specific recommendations."
        
        top_insight = insights[0]
        return f"You trail {top_competitor} by {gap:.1f}%. Primary gap: {top_insight.description}"


def analyze_competition(
    extraction_results: List[Dict],
    som_data: Dict,
    your_brand: str,
    competitors: List[str]
) -> Dict:
    """
    Convenience function for competitive analysis.
    
    Returns dict for API.
    """
    engine = CompetitiveReasoningEngine(your_brand, competitors)
    analysis = engine.analyze(extraction_results, som_data)
    
    return {
        "your_brand": analysis.your_brand,
        "your_som": analysis.your_som,
        "summary": analysis.summary,
        "top_insights": [
            {
                "type": i.insight_type,
                "competitor": i.competitor,
                "description": i.description,
                "confidence": i.confidence,
                "action": i.action_suggestion
            }
            for i in analysis.top_insights
        ],
        "your_strengths": analysis.your_strengths,
        "your_gaps": analysis.your_gaps,
        "competitor_advantages": analysis.competitor_advantages
    }
