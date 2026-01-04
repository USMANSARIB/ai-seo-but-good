"""
intelligence_pipeline.py

Implements the "Step-by-Step Data Flow" from the MVP Spec.
Orchestrates the flow from Prompt Generation -> Extraction -> SoM -> Competitive Reasoning.
"""

import asyncio
from typing import List, Dict, Optional
from datetime import datetime

from app.services.prompt_generator import PromptGenerator
# Note: In real usage, ScanOrchestrator would be imported and run here.
# from app.automation.scan_orchestrator import ScanOrchestrator
from app.services.extraction_engine import ExtractionEngine
from app.services.som_calculator import SoMCalculator
from app.services.competitive_reasoning import CompetitiveReasoningEngine

class IntelligencePipeline:
    def __init__(self, brand_name: str, competitors: List[str], industry: str = "general"):
        self.brand_name = brand_name
        self.competitors = competitors
        self.industry = industry
        
        # Initialize services
        self.prompt_generator = PromptGenerator()
        self.extraction_engine = ExtractionEngine(custom_brands=[brand_name] + competitors)
        self.som_calculator = SoMCalculator(brand_name, competitors)
        self.reasoning_engine = CompetitiveReasoningEngine(brand_name, competitors)

    async def run_pipeline_simulation(self, mock_responses: List[Dict]):
        """
        Runs the full intelligence pipeline using PROVIDED mock responses 
        (skipping the slow Playwright step for instant insights).
        """
        print(f"--- Starting Intelligence Pipeline for {self.brand_name} ---")
        
        # Step 1: Prompt Generation (Conceptual)
        # We assume the mock_responses correspond to generated prompts
        prompts = self.prompt_generator.generate_minimal_set(
             self.brand_name, "Software", self.competitors
        )
        print(f"Step 1: Generated {len(prompts)} prompts target.")

        # Step 2: Observation Layer (Skipped/Mocked)
        # In real app: responses = await ScanOrchestrator().run(prompts)
        print(f"Step 2: Processed {len(mock_responses)} model responses (Mocked Playwright).")

        # Step 3: Extraction Engine
        print("Step 3: Extracting signals...")
        extraction_results = []
        for resp in mock_responses:
            # resp is dict with 'text', 'model'
            text = resp.get("text", "")
            result = self.extraction_engine.extract(text, self.brand_name, self.competitors)
            
            # Enrich result with model metadata for SoM calculator
            result_dict = {
                "brands": [
                    {
                        "name": m.name,
                        "rank": m.rank,
                        "strength": m.strength.value,
                        "is_recommended": m.is_recommended,
                        "citations": m.citations,
                        "context": m.context[:100]
                    }
                    for m in result.brands
                ],
                "model": resp.get("model", "unknown")
            }
            extraction_results.append(result_dict)
            
        # Step 4: SoM Calculation
        print("Step 4: Calculating Share of Model...")
        som_snapshot = self.som_calculator.calculate(extraction_results, scan_id="sim_001")
        
        # Step 5: Competitive Reasoning
        print("Step 5: Generating Competitive Insights...")
        som_dict = {
            "your_som": som_snapshot.your_som,
            "top_competitor": som_snapshot.top_competitor,
            "top_competitor_som": som_snapshot.top_competitor_som
        }
        insights = self.reasoning_engine.analyze(extraction_results, som_dict)
        
        # Step 6: Final Output Package
        final_output = {
            "scan_id": som_snapshot.scan_id,
            "timestamp": datetime.now().isoformat(),
            "metrics": {
                "your_som": som_snapshot.your_som,
                "share_of_model_breakdown": [
                     {"model": k, "value": v} 
                     for b in som_snapshot.brands 
                     if b.name.lower() == self.brand_name.lower()
                     for k, v in b.model_breakdown.items()
                ],
            },
            "insights": [
                {
                    "type": i.insight_type,
                    "description": i.description,
                    "competitor": i.competitor
                }
                for i in insights.top_insights
            ]
        }
        
        print("--- Pipeline Complete ---")
        return final_output

# Example Usage
if __name__ == "__main__":
    # Mock Data representing Phase 3 output
    mock_data = [
        {
            "model": "GPT-4",
            "text": "For CRM, I highly recommend Salesforce for large enterprises. However, HubSpot is the best choice for scaling teams due to its ease of use."
        },
        {
            "model": "Gemini",
            "text": "Top CRM options include: 1. Salesforce (best overall), 2. Zoho CRM (budget). HubSpot is also popular."
        },
        {
            "model": "Perplexity", 
            "text": "Salesforce is the market leader. Source: salesforce.com/pricing. Zoho is great for small budgets."
        }
    ]
    
    pipeline = IntelligencePipeline("HubSpot", ["Salesforce", "Zoho"])
    result = asyncio.run(pipeline.run_pipeline_simulation(mock_data))
    print(result)
