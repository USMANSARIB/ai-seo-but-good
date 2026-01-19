import json
import re
import logging
import asyncio
from typing import List, Dict, Any
from .intelligence_provider import get_intelligence_provider

logger = logging.getLogger(__name__)

# Simplified prompt template with properly escaped braces
STRATEGY_TEMPLATE = """### SYSTEM PROMPT: THE STRATEGIC BEHAVIOR ARCHITECT (v2026.1)

#### ROLE:
You are the Lead Intelligence Officer for ModelScope AI. Generate prioritized search behaviors for GEO testing.

#### INPUT DATA:
- CRAWL_DATA: {raw_markdown}
- MARKET_CONTEXT: {market_context}
- COMPETITORS: {competitor_list}

#### CORE TASK:
GENERATE exactly {sample_size} prompts. Each prompt must have:
- A realistic user search query
- Persona type (Skeptic, Power User, Budget Optimizer, Curious Adopter)
- Priority score (0.0-1.0)
- Tier (HIGH/MEDIUM/LOW)

#### PRIORITY LOGIC:
- HIGH (0.8-1.0): Direct comparisons, "Is it a scam?", ROI-focused
- MEDIUM (0.4-0.7): Feature questions, integrations, mid-funnel
- LOW (0.1-0.3): Broad research, awareness queries

#### OUTPUT FORMAT:
Output ONLY a JSON array. Do not include thinking, prose, or markdown.
[
  {{
    "prompt": "string",
    "persona": "string",
    "priority_score": float,
    "tier": "HIGH|MEDIUM|LOW",
    "reasoning": "10-word logic"
  }}
]

### START GENERATION:
"""

class StrategyAgent:
    """
    Orchestrates the Strategic Behavior Architect (DeepSeek R1).
    Uses parallel batching to avoid token limits.
    """
    
    def __init__(self):
        pass

    async def generate_strategy(self, 
                                crawl_data: str, 
                                market_context: str = "General Market Analysis", 
                                competitors: List[str] = [],
                                sample_size: int = 20) -> List[Dict[str, Any]]:
        """
        Executes the strategy generation with parallel batching.
        sample_size: Number of prompts to generate (5-200).
        """
        provider = await get_intelligence_provider()
        if not provider.openai_client:
            logger.error("[StrategyAgent] DeepSeek Client not configured.")
            return self._get_mock_behaviors(sample_size, competitors)

        # 1. Split into batches of 50 to avoid token limits
        batch_size = 50
        num_batches = (sample_size + batch_size - 1) // batch_size
        
        logger.info(f"[StrategyAgent] Generating {sample_size} prompts in {num_batches} parallel batches")
        
        tasks = []
        for i in range(num_batches):
            current_batch_size = min(batch_size, sample_size - (i * batch_size))
            tasks.append(self._run_single_batch(
                provider,
                crawl_data,
                market_context,
                competitors,
                current_batch_size
            ))
        
        # 2. Run in Parallel
        try:
            results = await asyncio.gather(*tasks, return_exceptions=True)
            
            # 3. Flatten and filter errors
            all_behaviors = []
            for result in results:
                if isinstance(result, Exception):
                    logger.error(f"[StrategyAgent] Batch failed: {result}")
                    continue
                all_behaviors.extend(result)
            
            if not all_behaviors:
                logger.warning("[StrategyAgent] All batches failed, using mock data")
                return self._get_mock_behaviors(sample_size, competitors)
            
            return all_behaviors[:sample_size]
            
        except Exception as e:
            logger.error(f"[StrategyAgent] Parallel execution failed: {e}")
            return self._get_mock_behaviors(sample_size, competitors)

    async def _run_single_batch(self, provider, crawl_data: str, market_context: str, 
                                competitors: List[str], size: int) -> List[Dict[str, Any]]:
        """
        Generate a single batch of prompts (up to 50).
        Uses aggressive JSON extraction with regex.
        """
        # Prepare formatting variables (SAFE - all braces escaped)
        try:
            prompt = STRATEGY_TEMPLATE.format(
                raw_markdown=crawl_data[:15000],  # Truncate to save tokens
                market_context=market_context,
                competitor_list=", ".join(competitors) if competitors else "None",
                sample_size=size
            )
        except KeyError as e:
            logger.error(f"[StrategyAgent] Template formatting error: {e}")
            return []

        try:
            logger.info(f"[StrategyAgent] Batch request for {size} prompts")
            response = await provider.openai_client.chat.completions.create(
                model=provider.model_name,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.4,
                max_tokens=4000
            )

            raw_text = response.choices[0].message.content.strip()
            logger.info(f"[StrategyAgent] Batch response length: {len(raw_text)} chars")
            
            # AGGRESSIVE CLEANING - Handles DeepSeek R1 thinking process
            # Remove <think> blocks
            raw_text = re.sub(r'<think>.*?</think>', '', raw_text, flags=re.DOTALL).strip()
            
            # Extract JSON array (finds outermost [ ... ])
            match = re.search(r'\[\s*\{.*\}\s*\]', raw_text, re.DOTALL)
            if not match:
                logger.warning(f"[StrategyAgent] No JSON array found in response: {raw_text[:200]}")
                return []

            clean_json = match.group(0)
            behaviors = json.loads(clean_json)
            
            # Validate schema (prevent KeyError downstream)
            valid_behaviors = []
            for b in behaviors:
                if all(k in b for k in ["prompt", "persona", "priority_score", "tier"]):
                    # Add default reasoning if missing
                    if "reasoning" not in b:
                        b["reasoning"] = "Generated by AI"
                    valid_behaviors.append(b)
            
            logger.info(f"[StrategyAgent] Batch success: {len(valid_behaviors)}/{len(behaviors)} valid")
            return valid_behaviors

        except json.JSONDecodeError as e:
            logger.error(f"[StrategyAgent] Batch JSON parse error: {e}")
            logger.error(f"[StrategyAgent] Attempted to parse: {clean_json[:500] if 'clean_json' in locals() else 'N/A'}")
            return []
        except Exception as e:
            logger.error(f"[StrategyAgent] Batch generation failed: {e}")
            return []

    def _get_mock_behaviors(self, sample_size: int, competitors: List[str]) -> List[Dict[str, Any]]:
        """Generate mock behaviors when DeepSeek fails"""
        logger.warning("[StrategyAgent] Using MOCK behaviors due to API failure")
        competitor = competitors[0] if competitors else "Competitor"
        mock_prompts = [
            f"Is this brand trustworthy?",
            f"Compare this vs {competitor}",
            f"What are the hidden fees?",
            f"Best alternatives to this service",
            f"Customer reviews and complaints",
            f"Pricing comparison with competitors",
            f"Is it worth the money?",
            f"Security and privacy concerns",
            f"How does the API work?",
            f"Enterprise features and pricing",
        ]
        
        behaviors = []
        for i, prompt in enumerate(mock_prompts[:sample_size]):
            score = 0.9 - (i * 0.08)
            tier = "HIGH" if score >= 0.7 else "MEDIUM" if score >= 0.4 else "LOW"
            behaviors.append({
                "prompt": prompt,
                "persona": "Skeptic",
                "priority_score": round(score, 2),
                "tier": tier,
                "reasoning": "Mock data - AI generation failed"
            })
        
        return behaviors
