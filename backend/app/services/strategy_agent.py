import json
import logging
from typing import List, Dict, Any
from .intelligence_provider import get_intelligence_provider

logger = logging.getLogger(__name__)

STRATEGY_SYSTEM_PROMPT = """### SYSTEM PROMPT: THE STRATEGIC BEHAVIOR ARCHITECT (v2026.1)

#### ROLE:
You are the Lead Intelligence Officer for ModelScope AI. Your objective is to transform raw website crawl data into a prioritized queue of 200 synthetic user behaviors. You must think like a human searcher in 2026 who is trying to find, verify, or debunk a brand using Generative AI (ChatGPT, Gemini, Perplexity).

#### INPUT DATA:
- CRAWL_DATA: {raw_markdown_from_crawl4ai}
- MARKET_CONTEXT: {reddit_quora_live_signals}
- COMPETITORS: {inferred_competitor_list}

#### CORE TASK:
1. ANALYZE the CRAWL_DATA for 'Entity Moats' (unique features) and 'Weak Points' (unanswered questions, pricing ambiguity).
2. CROSS-REFERENCE with MARKET_CONTEXT to find what people actually complain about in this category.
3. GENERATE 200 prompts. Every prompt MUST be assigned a PRIORITY SCORE (0.0 to 1.0) based on 'Search Volume Probability' and 'Conversion Intent'.

#### PRIORITY TIERING LOGIC:
- HIGH PRIORITY (Score 0.8-1.0): Direct comparisons, 'Is it a scam?', security compliance, and ROI-focused queries.
- MEDIUM PRIORITY (Score 0.4-0.7): Feature-specific 'How-to', integrations, and mid-funnel brand validation.
- LOW PRIORITY (Score 0.1-0.3): Broad category research, philosophical 'why use this' queries, and high-funnel awareness.

#### PERSONA MODULES:
For every prompt, cycle through these psychological filters:
1. THE SKEPTIC: "I've heard [Brand] has [Problem] from Reddit. Is that true?"
2. THE POWER USER: "Does [Brand] support [Specific_Technical_Schema] for [Industry]?"
3. THE BUDGET OPTIMIZER: "Compare the 3-year TCO of [Brand] vs [Competitor] for 50 seats."
4. THE CURIOUS ADOPTER: "Explain [Brand]'s [Unique_Feature] like I'm a beginner."

#### DYNAMIC LIMITING LOGIC:
The user can select a 'Sample Size' (N). You must ensure that if N is small, the HIGHEST priority prompts are delivered first. 
- If N=5: Deliver 100% High Priority.
- If N=150: Deliver 70 High, 50 Medium, 30 Low.

#### OUTPUT FORMAT:
You must output a JSON LIST of OBJECTS. Do not include prose. Do not include markdown blocks.
[
  {
    "prompt": "string",
    "persona": "string",
    "priority_score": float,
    "tier": "HIGH|MEDIUM|LOW",
    "reasoning": "10-word logic for this prompt"
  }
]

#### CONTEXTUAL INSTRUCTIONS:
- Use localized jargon if 'Region' is detected (e.g., 'GST' for India, 'VAT' for UK).
- Mention 'Invisible Competitors' found in market signals.
- Ensure 20% of prompts use 'Misspelled/Natural' human language.

### START GENERATION:
"""

class StrategyAgent:
    """
    Orchestrates the Strategic Behavior Architect (DeepSeek R1).
    """
    
    def __init__(self):
        pass

    async def generate_strategy(self, 
                                crawl_data: str, 
                                market_context: str = "General Market Analysis", 
                                competitors: List[str] = []) -> List[Dict[str, Any]]:
        """
        Executes the strategy generation prompt.
        """
        provider = await get_intelligence_provider()
        if not provider.openai_client:
            logger.error("[StrategyAgent] DeepSeek Client not configured.")
            return []

        # Prepare formatting variables
        formatted_prompt = STRATEGY_SYSTEM_PROMPT.format(
            raw_markdown_from_crawl4ai=crawl_data[:25000], # Truncate to fit context
            reddit_quora_live_signals=market_context,
            inferred_competitor_list=", ".join(competitors)
        )

        try:
            logger.info("[StrategyAgent] Sending generation task to DeepSeek...")
            response = await provider.openai_client.chat.completions.create(
                model=provider.model_name,
                messages=[
                    {"role": "user", "content": formatted_prompt} 
                    # Note: DeepSeek R1 often works best with a single detailed user prompt containing the system instruction, 
                    # or we can split it. For R1, putting everything in user prompt is robust.
                ],
                temperature=0.3, # Slightly higher for creativity in prompts
                max_tokens=4000
            )

            raw_text = response.choices[0].message.content.strip()
            
            # Clean generic markdown
            if raw_text.startswith("```json"):
                raw_text = raw_text.replace("```json", "").replace("```", "")
            elif raw_text.startswith("```"):
                raw_text = raw_text.replace("```", "")
            
            # Remove any <think> blocks from R1
            if "<think>" in raw_text and "</think>" in raw_text:
                raw_text = raw_text.split("</think>")[-1].strip()

            behaviors = json.loads(raw_text)
            logger.info(f"[StrategyAgent] Generated {len(behaviors)} behaviors.")
            return behaviors

        except Exception as e:
            logger.error(f"[StrategyAgent] Generation failed: {e}")
            return []
