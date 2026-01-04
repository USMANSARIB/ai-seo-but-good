"""
Share of Model (SoM) Calculator

Computes the key metric:
> "What % of AI responses recommend your brand?"

Core formula:
SoM = (mentions where brand is recommended) / (total prompts) * 100
"""

from typing import List, Dict, Optional
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


@dataclass
class BrandSoM:
    """SoM data for a single brand"""
    name: str
    total_mentions: int
    recommended_count: int      # Times explicitly recommended
    first_position_count: int   # Times mentioned first
    som_percentage: float       # The key metric
    strength_breakdown: Dict[str, int] = field(default_factory=dict)
    model_breakdown: Dict[str, float] = field(default_factory=dict)


@dataclass
class SoMSnapshot:
    """A point-in-time SoM calculation"""
    scan_id: str
    timestamp: str
    total_prompts: int
    brands: List[BrandSoM]
    your_brand: str
    your_som: float
    top_competitor: Optional[str]
    top_competitor_som: float


class SoMCalculator:
    """
    Calculates Share of Model from extraction results.
    
    SoM is calculated as:
    - Basic: % of prompts where brand is mentioned
    - Weighted: Factors in recommendation strength and position
    """
    
    def __init__(self, your_brand: str, competitors: List[str]):
        self.your_brand = your_brand.lower()
        self.competitors = [c.lower() for c in competitors]
        self.all_brands = [self.your_brand] + self.competitors
    
    def calculate(
        self,
        extraction_results: List[Dict],
        scan_id: str = "manual"
    ) -> SoMSnapshot:
        """
        Calculate SoM from a list of extraction results.
        
        Args:
            extraction_results: List of extraction outputs (from ExtractionEngine)
            scan_id: Unique scan identifier
        
        Returns:
            SoMSnapshot with complete metrics
        """
        total_prompts = len(extraction_results)
        
        if total_prompts == 0:
            return self._empty_snapshot(scan_id)
        
        # Initialize counters
        brand_stats = {brand: {
            "mentions": 0,
            "recommended": 0,
            "first_position": 0,
            "strength_high": 0,
            "strength_medium": 0,
            "strength_low": 0,
            "by_model": {}
        } for brand in self.all_brands}
        
        # Process each result
        for result in extraction_results:
            model = result.get("model", "unknown")
            
            for brand_data in result.get("brands", []):
                brand_name = brand_data["name"].lower()
                
                if brand_name not in brand_stats:
                    continue
                
                stats = brand_stats[brand_name]
                stats["mentions"] += 1
                
                # Count recommendations
                if brand_data.get("is_recommended", False):
                    stats["recommended"] += 1
                
                # Track position
                if brand_data.get("rank") == 1:
                    stats["first_position"] += 1
                
                # Track strength
                strength = brand_data.get("strength", "low")
                stats[f"strength_{strength}"] += 1
                
                # Track by model
                if model not in stats["by_model"]:
                    stats["by_model"][model] = 0
                stats["by_model"][model] += 1
        
        # Calculate SoM for each brand
        brand_soms = []
        for brand in self.all_brands:
            stats = brand_stats[brand]
            
            # Weighted SoM calculation
            # High strength = 1.0, Medium = 0.6, Low = 0.3
            weighted_mentions = (
                stats["strength_high"] * 1.0 +
                stats["strength_medium"] * 0.6 +
                stats["strength_low"] * 0.3
            )
            
            # SoM = weighted mentions / total prompts
            som = (weighted_mentions / total_prompts) * 100 if total_prompts > 0 else 0
            
            # Model breakdown
            model_som = {}
            for model, count in stats["by_model"].items():
                model_som[model] = (count / total_prompts) * 100
            
            brand_soms.append(BrandSoM(
                name=brand.title(),
                total_mentions=stats["mentions"],
                recommended_count=stats["recommended"],
                first_position_count=stats["first_position"],
                som_percentage=round(som, 2),
                strength_breakdown={
                    "high": stats["strength_high"],
                    "medium": stats["strength_medium"],
                    "low": stats["strength_low"]
                },
                model_breakdown=model_som
            ))
        
        # Sort by SoM descending
        brand_soms.sort(key=lambda x: x.som_percentage, reverse=True)
        
        # Find your brand and top competitor
        your_som_data = next((b for b in brand_soms if b.name.lower() == self.your_brand), None)
        your_som = your_som_data.som_percentage if your_som_data else 0.0
        
        competitors_som = [b for b in brand_soms if b.name.lower() != self.your_brand]
        top_competitor = competitors_som[0] if competitors_som else None
        
        return SoMSnapshot(
            scan_id=scan_id,
            timestamp=datetime.now().isoformat(),
            total_prompts=total_prompts,
            brands=brand_soms,
            your_brand=self.your_brand.title(),
            your_som=your_som,
            top_competitor=top_competitor.name if top_competitor else None,
            top_competitor_som=top_competitor.som_percentage if top_competitor else 0.0
        )
    
    def _empty_snapshot(self, scan_id: str) -> SoMSnapshot:
        """Create empty snapshot when no data"""
        return SoMSnapshot(
            scan_id=scan_id,
            timestamp=datetime.now().isoformat(),
            total_prompts=0,
            brands=[],
            your_brand=self.your_brand.title(),
            your_som=0.0,
            top_competitor=None,
            top_competitor_som=0.0
        )
    
    def compare_snapshots(
        self,
        current: SoMSnapshot,
        previous: SoMSnapshot
    ) -> Dict:
        """
        Compare two snapshots to show trends.
        
        Returns:
            Dict with change metrics
        """
        your_change = current.your_som - previous.your_som
        
        brand_changes = {}
        for current_brand in current.brands:
            prev_brand = next(
                (b for b in previous.brands if b.name == current_brand.name), 
                None
            )
            if prev_brand:
                change = current_brand.som_percentage - prev_brand.som_percentage
                brand_changes[current_brand.name] = {
                    "current": current_brand.som_percentage,
                    "previous": prev_brand.som_percentage,
                    "change": round(change, 2),
                    "trend": "up" if change > 0 else ("down" if change < 0 else "stable")
                }
        
        return {
            "your_brand": self.your_brand.title(),
            "your_change": round(your_change, 2),
            "your_trend": "up" if your_change > 0 else ("down" if your_change < 0 else "stable"),
            "brand_changes": brand_changes,
            "time_delta": f"{previous.timestamp} → {current.timestamp}"
        }


def calculate_som(
    extraction_results: List[Dict],
    your_brand: str,
    competitors: List[str],
    scan_id: str = "manual"
) -> Dict:
    """
    Convenience function for SoM calculation.
    
    Returns dict format for API.
    """
    calculator = SoMCalculator(your_brand, competitors)
    snapshot = calculator.calculate(extraction_results, scan_id)
    
    return {
        "scan_id": snapshot.scan_id,
        "timestamp": snapshot.timestamp,
        "total_prompts": snapshot.total_prompts,
        "your_brand": snapshot.your_brand,
        "your_som": snapshot.your_som,
        "top_competitor": snapshot.top_competitor,
        "top_competitor_som": snapshot.top_competitor_som,
        "brands": [
            {
                "name": b.name,
                "som": b.som_percentage,
                "mentions": b.total_mentions,
                "recommended": b.recommended_count,
                "first_position": b.first_position_count,
                "model_breakdown": b.model_breakdown
            }
            for b in snapshot.brands
        ]
    }
