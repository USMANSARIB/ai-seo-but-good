"""
Probabilistic Share of Model (SoM) Calculator V2

Upgrades from simple weighted average to probabilistic scoring with:
1. Rolling average over last N scans
2. Confidence intervals (±X%)
3. Stability scoring (0-100)
4. Competitive Pressure Index (CPI)
5. Exponential decay weighting by rank

Eliminates ±10% per-scan volatility with statistical smoothing.
"""

import math
import statistics
from typing import List, Dict, Optional, Tuple
from dataclasses import dataclass, field
from datetime import datetime
import logging

logger = logging.getLogger(__name__)


@dataclass
class SoMSnapshot:
    """Single SoM measurement at a point in time"""
    timestamp: datetime
    brand_name: str
    model_name: str
    weighted_mentions: float
    total_prompts: int
    som_percentage: float
    strength_breakdown: Dict[str, int] = field(default_factory=dict)


@dataclass
class ProbabilisticSoMResult:
    """Enhanced SoM result with statistical measures"""
    brand_name: str
    
    # Core metrics
    current_som: float  # Latest scan SoM
    rolling_average_som: float  # Mean over last N scans
    
    # Statistical measures
    confidence_interval_lower: float  # Lower bound (e.g., -4.2%)
    confidence_interval_upper: float  # Upper bound (e.g., +4.2%)
    standard_deviation: float
    stability_score: float  # 0-100 (100 = very stable)
    
    # Competitive metrics
    competitive_pressure_index: float  # Your SoM / Top Competitor SoM
    rank_among_competitors: int
    
    # Historical data
    trend: str  # "increasing", "stable", "decreasing"
    scan_count: int  # Number of scans in rolling window
    
    # Per-model breakdown
    model_breakdown: Dict[str, float] = field(default_factory=dict)


class ProbabilisticSoMCalculator:
    """
    Production-grade SoM calculator with statistical rigor.
    
    Features:
    - Rolling average over configurable window
    - Confidence intervals (95% by default)
    - Stability scoring
    - Exponential decay rank weighting
    - Competitive Pressure Index
    """
    
    def __init__(
        self,
        rolling_window: int = 10,
        confidence_level: float = 0.95,
        min_scans_for_stats: int = 3
    ):
        """
        Initialize probabilistic SoM calculator.
        
        Args:
            rolling_window: Number of recent scans to include (default: 10)
            confidence_level: Confidence level for intervals (default: 0.95)
            min_scans_for_stats: Minimum scans needed for statistics (default: 3)
        """
        self.rolling_window = rolling_window
        self.confidence_level = confidence_level
        self.min_scans_for_stats = min_scans_for_stats
        
        # Z-score for 95% confidence interval
        self.z_score = 1.96 if confidence_level == 0.95 else 2.576
    
    def calculate_som(
        self,
        brand_name: str,
        historical_snapshots: List[SoMSnapshot],
        competitor_snapshots: Optional[Dict[str, List[SoMSnapshot]]] = None
    ) -> ProbabilisticSoMResult:
        """
        Calculate probabilistic SoM with statistical measures.
        
        Upgrade V8.1 (Statistical Integrity Layer):
        - Uses T-Distribution for small N confidence intervals
        - Calculates Signal Strength Index (SSI)
        - Implements Volume-Aware CPI capping
        """
        if not historical_snapshots:
            return self._empty_result(brand_name)
        
        # Limit to rolling window
        recent_snapshots = historical_snapshots[:self.rolling_window]
        
        # Extract SoM values
        som_values = [s.som_percentage for s in recent_snapshots]
        n_samples = len(som_values)
        
        # Current (latest) SoM
        current_som = som_values[0]
        
        # Rolling average
        rolling_avg = statistics.mean(som_values)
        
        # Standard deviation
        std_dev = statistics.stdev(som_values) if n_samples > 1 else 0.0
        
        # Confidence interval (T-Distribution for small N)
        ci_lower, ci_upper = self._calculate_confidence_interval_t_dist(
            rolling_avg, std_dev, n_samples
        )
        
        # Stability score
        stability = self._calculate_stability_score(std_dev, rolling_avg)
        
        # Trend analysis
        trend = self._analyze_trend(som_values)
        
        # Per-model breakdown
        model_breakdown = self._calculate_model_breakdown(recent_snapshots)
        
        # Signal Strength Index (SSI) - V8.1 Upgrade
        ssi_score, ssi_label = self._calculate_signal_strength_index(rolling_avg, n_samples, std_dev)

        # Competitive metrics (Volume-Aware)
        cpi = 1.0
        rank = 1
        if competitor_snapshots:
            cpi, rank = self._calculate_competitive_metrics_volume_aware(
                rolling_avg, competitor_snapshots, ssi_score
            )
        
        return ProbabilisticSoMResult(
            brand_name=brand_name,
            current_som=current_som,
            rolling_average_som=rolling_avg,
            confidence_interval_lower=ci_lower,
            confidence_interval_upper=ci_upper,
            standard_deviation=std_dev,
            stability_score=stability,
            competitive_pressure_index=cpi,
            rank_among_competitors=rank,
            trend=trend,
            scan_count=n_samples,
            model_breakdown=model_breakdown
        )

    def _calculate_confidence_interval_t_dist(
        self,
        mean: float,
        std_dev: float,
        n: int
    ) -> Tuple[float, float]:
        """
        Calculate confidence interval using Student's t-distribution.
        Corrects for small sample sizes (N < 30).
        """
        if n < 2:
            return (0.0, 100.0)  # Maximum uncertainty
            
        if n < self.min_scans_for_stats:
             # Fallback wide interval if very few samples, but better than hardcoded ±10
             # Using t-critical for N=2 at 95% is ~12.7, which is huge.
             # We cap the margin at 20% for usability unless variance is massive.
             margin = 20.0
        else:
            # Standard error
            se = std_dev / math.sqrt(n)
            
            # Degrees of freedom
            df = n - 1
            
            # T-critical value (two-tailed, alpha=0.05 for 95% CI)
            # We use a lookup table for common DF to avoid scipy dependency in core logic if possible, 
            # or use scipy if available. For robustness, we implement a small lookup table here.
            # 95% Confidence Level
            t_table = {
                1: 12.706, 2: 4.303, 3: 3.182, 4: 2.776, 5: 2.571,
                6: 2.447, 7: 2.365, 8: 2.306, 9: 2.262, 10: 2.228,
                15: 2.131, 20: 2.086, 30: 2.042, 100: 1.984
            }
            
            # simple nearest key lookup
            t_crit = t_table.get(df, 1.96) 
            if df > 30 and df not in t_table:
                 t_crit = 1.96 # Converges to Z-score
            elif df not in t_table:
                 # Find nearest key
                 nearest_df = min(t_table.keys(), key=lambda k: abs(k-df))
                 t_crit = t_table[nearest_df]
            
            margin = t_crit * se
        
        return (
            max(0.0, mean - margin),
            min(100.0, mean + margin)
        )

    def _calculate_signal_strength_index(
        self,
        mean_som: float,
        n_samples: int,
        std_dev: float
    ) -> Tuple[float, str]:
        """
        Calculate Signal Strength Index (SSI).
        Prevents over-interpretation of low-volume or high-variance data.
        
        Returns:
            (score 0-100, label)
        """
        # Base score starts high
        score = 100.0
        
        # Penalize for low sample size
        if n_samples < 5:
            score -= (5 - n_samples) * 10  # -10 per missing sample below 5
            
        # Penalize for extreme low SoM (noise floor)
        # If SoM < 5%, it's mostly noise/randomness
        if mean_som < 5.0:
            score -= 50.0  # Increased penalty: < 5% is very low signal
        elif mean_som < 10.0:
            score -= 20.0
            
        # Penalize for high variance (CV > 0.5 is noisy)
        if mean_som > 0:
            cv = std_dev / mean_som
            if cv > 0.5:
                score -= 30.0
            elif cv > 0.2:
                score -= 10.0
                
        score = max(0.0, min(100.0, score))
        
        if score > 80:
            return score, "High Signal"
        elif score > 50:
            return score, "Medium Signal"
        else:
            return score, "Low Signal (Noise Risk)"

    def _calculate_competitive_metrics_volume_aware(
        self,
        your_som: float,
        competitor_snapshots: Dict[str, List[SoMSnapshot]],
        ssi_score: float
    ) -> Tuple[float, int]:
        """
        Calculate CPI with volume awareness.
        Prevents "infinite ratio" illusion when competitor SoM is near zero.
        
        If SSI is Low, CPI is damped towards 1.0 (neutral).
        """
        # Standard CPI Calculation
        cpi, rank = self._calculate_competitive_metrics(your_som, competitor_snapshots)
        
        # Volume/Signal Capping
        # If signal is low, we don't trust the ratio.
        # Damping factor: 0.0 (trust fully) to 1.0 (force to 1.0)
        
        damping = 0.0
        if ssi_score < 40:
            damping = 0.8  # Heavily damp (Low Signal)
        elif ssi_score < 70:  # Relaxed threshold to catch Medium-Low signal
            damping = 0.4  # Moderately damp
            
        # Apply damping: CPI_damped = CPI * (1 - damping) + 1.0 * damping
        cpi_damped = cpi * (1.0 - damping) + 1.0 * damping
        
        # Hard cap for extreme outliers (e.g. 50x)
        cpi_capped = min(10.0, max(0.1, cpi_damped))
        
        return round(cpi_capped, 2), rank

    
    def calculate_weighted_mentions(
        self,
        mentions: List[Dict],
        use_exponential_decay: bool = True
    ) -> float:
        """
        Calculate weighted mentions with optional exponential decay.
        
        Args:
            mentions: List of mention dicts with 'rank' and 'strength'
            use_exponential_decay: Use 1/log(rank+1) instead of linear weights
            
        Returns:
            Weighted mention count
        """
        if not mentions:
            return 0.0
        
        # Strength weights
        strength_weights = {
            "high": 1.0,
            "strong_positive": 1.0,
            "medium": 0.6,
            "positive": 0.6,
            "low": 0.3,
            "neutral": 0.3,
            "negative": 0.0
        }
        
        total_weight = 0.0
        
        for mention in mentions:
            rank = mention.get("rank", 1)
            strength = mention.get("strength", "medium")
            
            # Get strength weight
            strength_weight = strength_weights.get(strength, 0.3)
            
            # Calculate rank weight
            if use_exponential_decay:
                # Exponential decay: 1/log(rank+1)
                # Rank 1 → 1.0, Rank 2 → 0.63, Rank 3 → 0.5, Rank 4 → 0.43
                rank_weight = 1.0 / math.log(rank + 1) if rank > 0 else 1.0
            else:
                # Linear (old method)
                rank_weight = 1.0
            
            total_weight += strength_weight * rank_weight
        
        return total_weight
    
    def _calculate_confidence_interval(
        self,
        mean: float,
        std_dev: float,
        n: int
    ) -> Tuple[float, float]:
        """
        Calculate confidence interval.
        
        Returns:
            (lower_bound, upper_bound)
        """
        if n < self.min_scans_for_stats:
            # Not enough data for reliable CI
            return (mean - 10.0, mean + 10.0)  # Wide interval
        
        # Standard error
        se = std_dev / math.sqrt(n)
        
        # Margin of error
        margin = self.z_score * se
        
        return (
            max(0.0, mean - margin),  # Lower bound (can't be negative)
            min(100.0, mean + margin)  # Upper bound (can't exceed 100%)
        )
    
    def _calculate_stability_score(
        self,
        std_dev: float,
        mean: float
    ) -> float:
        """
        Calculate stability score (0-100).
        
        Lower std_dev = higher stability
        
        Returns:
            Stability score (100 = very stable, 0 = very volatile)
        """
        if mean == 0:
            return 0.0
        
        # Coefficient of variation (CV)
        cv = (std_dev / mean) * 100 if mean > 0 else 100
        
        # Convert to stability score (inverse of CV)
        # CV of 0% → 100 stability
        # CV of 50%+ → 0 stability
        stability = max(0.0, 100.0 - (cv * 2))
        
        return round(stability, 1)
    
    def _analyze_trend(self, som_values: List[float]) -> str:
        """
        Analyze SoM trend.
        
        Returns:
            "increasing", "stable", or "decreasing"
        """
        if len(som_values) < 3:
            return "stable"
        
        # Compare recent half vs older half
        mid = len(som_values) // 2
        recent_avg = statistics.mean(som_values[:mid])
        older_avg = statistics.mean(som_values[mid:])
        
        diff = recent_avg - older_avg
        
        # Threshold: 5% change
        if diff > 5.0:
            return "increasing"
        elif diff < -5.0:
            return "decreasing"
        else:
            return "stable"
    
    def _calculate_model_breakdown(
        self,
        snapshots: List[SoMSnapshot]
    ) -> Dict[str, float]:
        """
        Calculate average SoM per model.
        
        Returns:
            Dict of {model_name: avg_som}
        """
        model_soms = {}
        
        for snapshot in snapshots:
            model = snapshot.model_name
            if model not in model_soms:
                model_soms[model] = []
            model_soms[model].append(snapshot.som_percentage)
        
        # Average per model
        return {
            model: statistics.mean(soms)
            for model, soms in model_soms.items()
        }
    
    def _calculate_competitive_metrics(
        self,
        your_som: float,
        competitor_snapshots: Dict[str, List[SoMSnapshot]]
    ) -> Tuple[float, int]:
        """
        Calculate Competitive Pressure Index and rank.
        
        Args:
            your_som: Your rolling average SoM
            competitor_snapshots: Dict of {competitor: [snapshots]}
            
        Returns:
            (CPI, rank)
        """
        # Calculate competitor rolling averages
        competitor_soms = {}
        for competitor, snapshots in competitor_snapshots.items():
            if snapshots:
                recent = snapshots[:self.rolling_window]
                competitor_soms[competitor] = statistics.mean(
                    [s.som_percentage for s in recent]
                )
        
        if not competitor_soms:
            return (1.0, 1)
        
        # Find top competitor
        top_competitor_som = max(competitor_soms.values())
        
        # CPI = Your SoM / Top Competitor SoM
        cpi = your_som / top_competitor_som if top_competitor_som > 0 else 1.0
        
        # Rank (1 = highest SoM)
        all_soms = list(competitor_soms.values()) + [your_som]
        all_soms.sort(reverse=True)
        rank = all_soms.index(your_som) + 1
        
        return (round(cpi, 2), rank)
    
    def _empty_result(self, brand_name: str) -> ProbabilisticSoMResult:
        """Return empty result when no data available"""
        return ProbabilisticSoMResult(
            brand_name=brand_name,
            current_som=0.0,
            rolling_average_som=0.0,
            confidence_interval_lower=0.0,
            confidence_interval_upper=0.0,
            standard_deviation=0.0,
            stability_score=0.0,
            competitive_pressure_index=0.0,
            rank_among_competitors=0,
            trend="stable",
            scan_count=0
        )


def calculate_probabilistic_som(
    brand_name: str,
    historical_snapshots: List[Dict],
    competitor_snapshots: Optional[Dict[str, List[Dict]]] = None,
    rolling_window: int = 10
) -> Dict:
    """
    Convenience function for probabilistic SoM calculation.
    
    Args:
        brand_name: Target brand
        historical_snapshots: List of snapshot dicts
        competitor_snapshots: Dict of {competitor: [snapshots]}
        rolling_window: Number of scans to include
        
    Returns:
        Dict with all SoM metrics
    """
    # Convert dicts to SoMSnapshot objects
    snapshots = [
        SoMSnapshot(
            timestamp=datetime.fromisoformat(s.get("timestamp", datetime.now().isoformat())),
            brand_name=s.get("brand_name", brand_name),
            model_name=s.get("model_name", "unknown"),
            weighted_mentions=s.get("weighted_mentions", 0.0),
            total_prompts=s.get("total_prompts", 1),
            som_percentage=s.get("som_percentage", 0.0),
            strength_breakdown=s.get("strength_breakdown", {})
        )
        for s in historical_snapshots
    ]
    
    # Convert competitor snapshots
    comp_snapshots = None
    if competitor_snapshots:
        comp_snapshots = {
            comp: [
                SoMSnapshot(
                    timestamp=datetime.fromisoformat(s.get("timestamp", datetime.now().isoformat())),
                    brand_name=s.get("brand_name", comp),
                    model_name=s.get("model_name", "unknown"),
                    weighted_mentions=s.get("weighted_mentions", 0.0),
                    total_prompts=s.get("total_prompts", 1),
                    som_percentage=s.get("som_percentage", 0.0)
                )
                for s in snapshots_list
            ]
            for comp, snapshots_list in competitor_snapshots.items()
        }
    
    calculator = ProbabilisticSoMCalculator(rolling_window=rolling_window)
    result = calculator.calculate_som(brand_name, snapshots, comp_snapshots)
    
    return {
        "brand_name": result.brand_name,
        "current_som": result.current_som,
        "rolling_average_som": result.rolling_average_som,
        "confidence_interval": {
            "lower": result.confidence_interval_lower,
            "upper": result.confidence_interval_upper,
            "margin": (result.confidence_interval_upper - result.confidence_interval_lower) / 2
        },
        "standard_deviation": result.standard_deviation,
        "stability_score": result.stability_score,
        "competitive_metrics": {
            "pressure_index": result.competitive_pressure_index,
            "rank": result.rank_among_competitors
        },
        "trend": result.trend,
        "scan_count": result.scan_count,
        "model_breakdown": result.model_breakdown
    }
