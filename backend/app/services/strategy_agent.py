import json
import re
import logging
import asyncio
from typing import List, Dict, Any
from .intelligence_provider import get_intelligence_provider

logger = logging.getLogger(__name__)

# Simplified prompt template with properly escaped braces
STRATEGY_TEMPLATE = """### SYSTEM PROMPT: THE STRATEGIC BEHAVIOR ARCHITECT (v2026.2)

#### ROLE:
You are the Lead Intelligence Officer for ModelScope AI. Generate prioritized search behaviors for GEO testing.

#### TARGET BRAND: {brand_name}

#### INPUT DATA:
- CRAWL_DATA: {raw_markdown}
- MARKET_CONTEXT: {market_context}
- COMPETITORS: {competitor_list}

#### CRITICAL CONSTRAINT:
Every prompt MUST be a realistic search query that a real user would type into ChatGPT, Gemini, or Perplexity.
Every prompt MUST reference "{brand_name}" by name OR be a category query where {brand_name} could appear in results.
Do NOT generate generic prompts like "Is this brand trustworthy?" — always use the actual brand name.

#### CORE TASK:
GENERATE exactly {sample_size} prompts. Each prompt must have:
- A realistic user search query mentioning {brand_name} or its market category
- Persona type (Skeptic, Power User, Budget Optimizer, Curious Adopter)
- Priority score (0.0-1.0)
- Tier (HIGH/MEDIUM/LOW)

#### PRIORITY LOGIC:
- HIGH (0.8-1.0): Direct comparisons ("{brand_name} vs X"), trust queries ("Is {brand_name} legit?"), ROI-focused
- MEDIUM (0.4-0.7): Feature questions ("{brand_name} integrations"), pricing, mid-funnel
- LOW (0.1-0.3): Broad research ("Best {market_context} tools"), awareness queries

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
                                sample_size: int = 20,
                                brand_name: str = "") -> List[Dict[str, Any]]:
        """
        Executes the strategy generation with parallel batching.
        sample_size: Number of prompts to generate (5-200).
        brand_name: The user's brand for context-aware prompt generation.
        """
        # Extract brand name from crawl_data if not provided
        if not brand_name and crawl_data:
            for line in crawl_data.split('\n'):
                if line.strip().startswith('Brand:'):
                    brand_name = line.split(':', 1)[1].strip()
                    break
        
        provider = await get_intelligence_provider()
        if not provider.openai_client:
            logger.error("[StrategyAgent] DeepSeek Client not configured.")
            return self._get_mock_behaviors(sample_size, competitors, brand_name, market_context)

        # 1. Split into batches of 50 to avoid token limits
        batch_size = 50
        num_batches = (sample_size + batch_size - 1) // batch_size
        
        logger.info(f"[StrategyAgent] Generating {sample_size} prompts for '{brand_name}' in {num_batches} parallel batches")
        
        tasks = []
        for i in range(num_batches):
            current_batch_size = min(batch_size, sample_size - (i * batch_size))
            tasks.append(self._run_single_batch(
                provider,
                crawl_data,
                market_context,
                competitors,
                current_batch_size,
                brand_name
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
                return self._get_mock_behaviors(sample_size, competitors, brand_name, market_context)
            
            return all_behaviors[:sample_size]
            
        except Exception as e:
            logger.error(f"[StrategyAgent] Parallel execution failed: {e}")
            return self._get_mock_behaviors(sample_size, competitors, brand_name, market_context)

    async def _run_single_batch(self, provider, crawl_data: str, market_context: str, 
                                competitors: List[str], size: int,
                                brand_name: str = "") -> List[Dict[str, Any]]:
        """
        Generate a single batch of prompts (up to 50).
        Uses aggressive JSON extraction with regex.
        """
        # Prepare formatting variables (SAFE - all braces escaped)
        try:
            prompt = STRATEGY_TEMPLATE.format(
                brand_name=brand_name or "Unknown Brand",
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

    def _get_mock_behaviors(self, sample_size: int, competitors: List[str], 
                            brand_name: str = "", market_context: str = "") -> List[Dict[str, Any]]:
        """Generate brand-specific fallback behaviors when DeepSeek fails"""
        logger.warning(f"[StrategyAgent] Using MOCK behaviors for '{brand_name}' due to API failure")
        competitor = competitors[0] if competitors else "Competitor"
        comp2 = competitors[1] if len(competitors) > 1 else competitor
        brand = brand_name or "Your Brand"
        
        # Brand-specific, buyer-intent prompts across funnel stages
        mock_prompts = [
            # HIGH INTENT — Direct comparison & purchase
            {"prompt": f"Best {market_context or 'software'} tools in 2026", "persona": "Curious Adopter", "tier": "HIGH", "score": 0.95, "reasoning": f"Top-funnel discovery for {brand}"},
            {"prompt": f"{brand} vs {competitor} comparison", "persona": "Skeptic", "tier": "HIGH", "score": 0.92, "reasoning": f"Direct head-to-head with top competitor"},
            {"prompt": f"Is {brand} worth the price?", "persona": "Budget Optimizer", "tier": "HIGH", "score": 0.90, "reasoning": "Price sensitivity — ROI validation"},
            {"prompt": f"{brand} reviews and ratings 2026", "persona": "Skeptic", "tier": "HIGH", "score": 0.88, "reasoning": "Social proof / trust validation"},
            {"prompt": f"{brand} vs {comp2} which is better", "persona": "Power User", "tier": "HIGH", "score": 0.85, "reasoning": f"Secondary competitor comparison"},
            # MEDIUM INTENT — Feature & use-case exploration
            {"prompt": f"{brand} pricing plans and features", "persona": "Budget Optimizer", "tier": "MEDIUM", "score": 0.70, "reasoning": "Mid-funnel pricing research"},
            {"prompt": f"What are the pros and cons of {brand}?", "persona": "Skeptic", "tier": "MEDIUM", "score": 0.65, "reasoning": "Balanced evaluation query"},
            {"prompt": f"{brand} for small business", "persona": "Curious Adopter", "tier": "MEDIUM", "score": 0.60, "reasoning": "Segment-specific fit check"},
            {"prompt": f"{brand} integrations and API", "persona": "Power User", "tier": "MEDIUM", "score": 0.55, "reasoning": "Technical due diligence"},
            {"prompt": f"How to migrate from {competitor} to {brand}", "persona": "Power User", "tier": "MEDIUM", "score": 0.50, "reasoning": "Switching intent signal"},
            # LOW INTENT — Awareness & research
            {"prompt": f"What is {brand} used for?", "persona": "Curious Adopter", "tier": "LOW", "score": 0.35, "reasoning": "Top-of-funnel awareness"},
            {"prompt": f"{brand} alternatives", "persona": "Budget Optimizer", "tier": "LOW", "score": 0.30, "reasoning": "Alternative seeking — defensive"},
            {"prompt": f"Best free {market_context or 'software'} tools", "persona": "Budget Optimizer", "tier": "LOW", "score": 0.25, "reasoning": "Free-tier exploration"},
            {"prompt": f"{brand} enterprise security features", "persona": "Power User", "tier": "LOW", "score": 0.20, "reasoning": "Enterprise due diligence"},
            {"prompt": f"{brand} customer support quality", "persona": "Skeptic", "tier": "LOW", "score": 0.15, "reasoning": "Post-purchase risk assessment"},
        ]
        
        behaviors = []
        for entry in mock_prompts[:sample_size]:
            behaviors.append({
                "prompt": entry["prompt"],
                "persona": entry["persona"],
                "priority_score": entry["score"],
                "tier": entry["tier"],
                "reasoning": entry["reasoning"]
            })
        
        return behaviors
