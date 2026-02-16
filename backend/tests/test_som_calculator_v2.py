"""
Tests for Probabilistic SoM Calculator V2
"""

import pytest
from datetime import datetime, timedelta
from backend.app.services.som_calculator_v2 import (
    ProbabilisticSoMCalculator,
    SoMSnapshot,
    calculate_probabilistic_som
)


@pytest.fixture
def calculator():
    """Create calculator instance"""
    return ProbabilisticSoMCalculator(rolling_window=10)


@pytest.fixture
def stable_snapshots():
    """Create stable SoM snapshots (low variance)"""
    base_time = datetime.now()
    return [
        SoMSnapshot(
            timestamp=base_time - timedelta(days=i),
            brand_name="HubSpot",
            model_name="chatgpt",
            weighted_mentions=6.0,
            total_prompts=10,
            som_percentage=60.0 + (i % 3)  # 60-62% (stable)
        )
        for i in range(10)
    ]


@pytest.fixture
def volatile_snapshots():
    """Create volatile SoM snapshots (high variance)"""
    base_time = datetime.now()
    values = [45, 70, 50, 65, 48, 72, 52, 68, 47, 71]  # High variance
    return [
        SoMSnapshot(
            timestamp=base_time - timedelta(days=i),
            brand_name="HubSpot",
            model_name="chatgpt",
            weighted_mentions=v / 10,
            total_prompts=10,
            som_percentage=v
        )
        for i, v in enumerate(values)
    ]


class TestRollingAverage:
    """Test rolling average calculation"""
    
    def test_rolling_average_stable(self, calculator, stable_snapshots):
        """Test rolling average with stable data"""
        result = calculator.calculate_som("HubSpot", stable_snapshots)
        
        # Should be around 60-61%
        assert 59.0 < result.rolling_average_som < 62.0
        assert result.scan_count == 10
    
    def test_rolling_average_volatile(self, calculator, volatile_snapshots):
        """Test rolling average with volatile data"""
        result = calculator.calculate_som("HubSpot", volatile_snapshots)
        
        # Should average out volatility
        assert 55.0 < result.rolling_average_som < 65.0
    
    def test_rolling_window_limit(self, calculator):
        """Test that only recent scans are included"""
        # Create 20 snapshots
        base_time = datetime.now()
        snapshots = [
            SoMSnapshot(
                timestamp=base_time - timedelta(days=i),
                brand_name="HubSpot",
                model_name="chatgpt",
                weighted_mentions=5.0,
                total_prompts=10,
                som_percentage=50.0
            )
            for i in range(20)
        ]
        
        result = calculator.calculate_som("HubSpot", snapshots)
        
        # Should only use 10 most recent
        assert result.scan_count == 10


class TestConfidenceIntervals:
    """Test confidence interval calculation"""
    
    def test_confidence_interval_stable(self, calculator, stable_snapshots):
        """Test CI with stable data (narrow interval)"""
        result = calculator.calculate_som("HubSpot", stable_snapshots)
        
        # Stable data → narrow CI
        margin = result.confidence_interval_upper - result.confidence_interval_lower
        assert margin < 5.0  # Less than 5% margin
    
    def test_confidence_interval_volatile(self, calculator, volatile_snapshots):
        """Test CI with volatile data (wide interval)"""
        result = calculator.calculate_som("HubSpot", volatile_snapshots)
        
        # Volatile data → wide CI
        margin = result.confidence_interval_upper - result.confidence_interval_lower
        assert margin > 10.0  # More than 10% margin
    
    def test_confidence_interval_bounds(self, calculator, stable_snapshots):
        """Test CI stays within 0-100%"""
        result = calculator.calculate_som("HubSpot", stable_snapshots)
        
        assert result.confidence_interval_lower >= 0.0
        assert result.confidence_interval_upper <= 100.0
    
    def test_confidence_interval_insufficient_data(self, calculator):
        """Test CI with insufficient data"""
        # Only 2 snapshots
        snapshots = [
            SoMSnapshot(
                timestamp=datetime.now(),
                brand_name="HubSpot",
                model_name="chatgpt",
                weighted_mentions=5.0,
                total_prompts=10,
                som_percentage=50.0
            )
            for _ in range(2)
        ]
        
        result = calculator.calculate_som("HubSpot", snapshots)
        
        # Should have wide default interval
        margin = result.confidence_interval_upper - result.confidence_interval_lower
        assert margin >= 10.0


class TestStabilityScore:
    """Test stability scoring"""
    
    def test_stability_high_for_stable_data(self, calculator, stable_snapshots):
        """Test high stability score for stable data"""
        result = calculator.calculate_som("HubSpot", stable_snapshots)
        
        # Stable data → high score
        assert result.stability_score > 80.0
    
    def test_stability_low_for_volatile_data(self, calculator, volatile_snapshots):
        """Test low stability score for volatile data"""
        result = calculator.calculate_som("HubSpot", volatile_snapshots)
        
        # Volatile data → low score
        assert result.stability_score < 50.0
    
    def test_stability_score_range(self, calculator, stable_snapshots):
        """Test stability score is 0-100"""
        result = calculator.calculate_som("HubSpot", stable_snapshots)
        
        assert 0.0 <= result.stability_score <= 100.0


class TestTrendAnalysis:
    """Test trend detection"""
    
    def test_trend_increasing(self, calculator):
        """Test detection of increasing trend"""
        base_time = datetime.now()
        # Increasing: 40% → 70%
        values = [70, 68, 65, 62, 60, 58, 55, 52, 48, 40]
        snapshots = [
            SoMSnapshot(
                timestamp=base_time - timedelta(days=i),
                brand_name="HubSpot",
                model_name="chatgpt",
                weighted_mentions=v / 10,
                total_prompts=10,
                som_percentage=v
            )
            for i, v in enumerate(values)
        ]
        
        result = calculator.calculate_som("HubSpot", snapshots)
        
        assert result.trend == "increasing"
    
    def test_trend_decreasing(self, calculator):
        """Test detection of decreasing trend"""
        base_time = datetime.now()
        # Decreasing: 70% → 40%
        values = [40, 42, 45, 48, 50, 52, 55, 58, 62, 70]
        snapshots = [
            SoMSnapshot(
                timestamp=base_time - timedelta(days=i),
                brand_name="HubSpot",
                model_name="chatgpt",
                weighted_mentions=v / 10,
                total_prompts=10,
                som_percentage=v
            )
            for i, v in enumerate(values)
        ]
        
        result = calculator.calculate_som("HubSpot", snapshots)
        
        assert result.trend == "decreasing"
    
    def test_trend_stable(self, calculator, stable_snapshots):
        """Test detection of stable trend"""
        result = calculator.calculate_som("HubSpot", stable_snapshots)
        
        assert result.trend == "stable"


class TestExponentialDecayWeighting:
    """Test exponential decay rank weighting"""
    
    def test_exponential_decay_formula(self, calculator):
        """Test exponential decay weights"""
        mentions = [
            {"rank": 1, "strength": "high"},
            {"rank": 2, "strength": "high"},
            {"rank": 3, "strength": "high"},
            {"rank": 4, "strength": "high"}
        ]
        
        weight = calculator.calculate_weighted_mentions(mentions, use_exponential_decay=True)
        
        # Rank 1 should contribute most
        # Expected: 1.0 + 0.63 + 0.5 + 0.43 ≈ 2.56
        assert 2.4 < weight < 2.7
    
    def test_exponential_vs_linear(self, calculator):
        """Test exponential decay vs linear weighting"""
        mentions = [
            {"rank": 1, "strength": "high"},
            {"rank": 2, "strength": "high"},
            {"rank": 3, "strength": "high"}
        ]
        
        exponential = calculator.calculate_weighted_mentions(mentions, use_exponential_decay=True)
        linear = calculator.calculate_weighted_mentions(mentions, use_exponential_decay=False)
        
        # Exponential should weight rank 1 more heavily
        assert exponential < linear  # Lower total because rank 2-3 get less weight
    
    def test_rank_1_gets_full_weight(self, calculator):
        """Test rank 1 gets full weight"""
        mentions = [{"rank": 1, "strength": "high"}]
        
        weight = calculator.calculate_weighted_mentions(mentions, use_exponential_decay=True)
        
        assert weight == 1.0


class TestCompetitivePressureIndex:
    """Test CPI calculation"""
    
    def test_cpi_dominant_position(self, calculator, stable_snapshots):
        """Test CPI when you're dominant"""
        # Your SoM: 60%
        # Competitor: 30%
        base_time = datetime.now()
        competitor_snapshots = {
            "Salesforce": [
                SoMSnapshot(
                    timestamp=base_time - timedelta(days=i),
                    brand_name="Salesforce",
                    model_name="chatgpt",
                    weighted_mentions=3.0,
                    total_prompts=10,
                    som_percentage=30.0
                )
                for i in range(10)
            ]
        }
        
        result = calculator.calculate_som("HubSpot", stable_snapshots, competitor_snapshots)
        
        # CPI = 60 / 30 = 2.0
        assert result.competitive_pressure_index > 1.5
        assert result.rank_among_competitors == 1
    
    def test_cpi_underdog_position(self, calculator, stable_snapshots):
        """Test CPI when competitor is dominant"""
        # Your SoM: 60%
        # Competitor: 80%
        base_time = datetime.now()
        competitor_snapshots = {
            "Salesforce": [
                SoMSnapshot(
                    timestamp=base_time - timedelta(days=i),
                    brand_name="Salesforce",
                    model_name="chatgpt",
                    weighted_mentions=8.0,
                    total_prompts=10,
                    som_percentage=80.0
                )
                for i in range(10)
            ]
        }
        
        result = calculator.calculate_som("HubSpot", stable_snapshots, competitor_snapshots)
        
        # CPI = 60 / 80 = 0.75
        assert result.competitive_pressure_index < 1.0
        assert result.rank_among_competitors == 2
    
    def test_cpi_multiple_competitors(self, calculator, stable_snapshots):
        """Test CPI with multiple competitors"""
        base_time = datetime.now()
        competitor_snapshots = {
            "Salesforce": [
                SoMSnapshot(
                    timestamp=base_time - timedelta(days=i),
                    brand_name="Salesforce",
                    model_name="chatgpt",
                    weighted_mentions=7.0,
                    total_prompts=10,
                    som_percentage=70.0
                )
                for i in range(10)
            ],
            "Zoho": [
                SoMSnapshot(
                    timestamp=base_time - timedelta(days=i),
                    brand_name="Zoho",
                    model_name="chatgpt",
                    weighted_mentions=4.0,
                    total_prompts=10,
                    som_percentage=40.0
                )
                for i in range(10)
            ]
        }
        
        result = calculator.calculate_som("HubSpot", stable_snapshots, competitor_snapshots)
        
        # CPI based on top competitor (Salesforce: 70%)
        # CPI = 60 / 70 ≈ 0.86
        assert 0.8 < result.competitive_pressure_index < 0.9
        assert result.rank_among_competitors == 2  # Behind Salesforce


class TestModelBreakdown:
    """Test per-model SoM breakdown"""
    
    def test_model_breakdown_single_model(self, calculator, stable_snapshots):
        """Test breakdown with single model"""
        result = calculator.calculate_som("HubSpot", stable_snapshots)
        
        assert "chatgpt" in result.model_breakdown
        assert 59.0 < result.model_breakdown["chatgpt"] < 62.0
    
    def test_model_breakdown_multiple_models(self, calculator):
        """Test breakdown with multiple models"""
        base_time = datetime.now()
        snapshots = []
        
        # ChatGPT: 60%
        for i in range(5):
            snapshots.append(SoMSnapshot(
                timestamp=base_time - timedelta(days=i),
                brand_name="HubSpot",
                model_name="chatgpt",
                weighted_mentions=6.0,
                total_prompts=10,
                som_percentage=60.0
            ))
        
        # Gemini: 50%
        for i in range(5):
            snapshots.append(SoMSnapshot(
                timestamp=base_time - timedelta(days=i+5),
                brand_name="HubSpot",
                model_name="gemini",
                weighted_mentions=5.0,
                total_prompts=10,
                som_percentage=50.0
            ))
        
        result = calculator.calculate_som("HubSpot", snapshots)
        
        assert "chatgpt" in result.model_breakdown
        assert "gemini" in result.model_breakdown
        assert result.model_breakdown["chatgpt"] == 60.0
        assert result.model_breakdown["gemini"] == 50.0


class TestEdgeCases:
    """Test edge cases"""
    
    def test_empty_snapshots(self, calculator):
        """Test with no snapshots"""
        result = calculator.calculate_som("HubSpot", [])
        
        assert result.current_som == 0.0
        assert result.rolling_average_som == 0.0
        assert result.scan_count == 0
    
    def test_single_snapshot(self, calculator):
        """Test with single snapshot"""
        snapshot = SoMSnapshot(
            timestamp=datetime.now(),
            brand_name="HubSpot",
            model_name="chatgpt",
            weighted_mentions=6.0,
            total_prompts=10,
            som_percentage=60.0
        )
        
        result = calculator.calculate_som("HubSpot", [snapshot])
        
        assert result.current_som == 60.0
        assert result.rolling_average_som == 60.0
        assert result.standard_deviation == 0.0


class TestConvenienceFunction:
    """Test convenience function"""
    
    def test_calculate_probabilistic_som(self):
        """Test convenience function"""
        snapshots = [
            {
                "timestamp": datetime.now().isoformat(),
                "brand_name": "HubSpot",
                "model_name": "chatgpt",
                "weighted_mentions": 6.0,
                "total_prompts": 10,
                "som_percentage": 60.0
            }
            for _ in range(5)
        ]
        
        result = calculate_probabilistic_som("HubSpot", snapshots)
        
        assert "rolling_average_som" in result
        assert "confidence_interval" in result
        assert "stability_score" in result
        assert "competitive_metrics" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])
