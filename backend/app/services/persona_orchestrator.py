"""
Persona Orchestrator (Phase 1: Prompt Overhaul)

Transforms static search queries into high-complexity, context-rich human simulations.
Wraps intent-based queries into layered psychological personas to bypass AI marketing guardrails.
"""

from typing import List, Dict, Optional
from dataclasses import dataclass, field
import random

@dataclass
class PersonaContext:
    brand_name: str
    product_category: str
    features: List[str] = field(default_factory=list)
    competitors: List[str] = field(default_factory=list)

@dataclass
class GeneratedDialogue:
    initial_prompt: str
    persona_type: str
    expected_follow_up: str
    meta_constraints: str

class PersonaOrchestrator:
    """
    Orchestrates the generation of persona-driven prompts.
    """

    # 1. PERSONA HIERARCHY
    PERSONAS = {
        "THE_SKEPTIC": {
            "focus": ["hidden costs", "security vulnerabilities", "negative sentiment", "limitations"],
            "voice": "highly critical, suspicious of marketing fluff, demands proof",
            "constraint": "Answer as if you are advising a Risk Officer who hates sales pitches. Highlight potential downsides first.",
            "templates": [
                "I've read some concerning threads on Reddit about {brand_name}'s {feature} reliability. I'm a Risk Officer for a mid-sized firm evaluating {product_category}. usage. Beyond the marketing page, what are the documented technical limitations and security vulnerabilities I need to be aware of before signing? Compare strictly with {competitor}.",
                "Honest take needed: Is {brand_name} actually enterprise-ready or just good marketing? I'm seeing mixed reviews about their {feature}. breakdown the hidden costs and integration headaches that sales won't tell me about.",
                "Cut through the hype. I need to know why I SHOULDN'T buy {brand_name} for my {product_category} stack. What are the top 3 complaints from long-term users compared to {competitor}? Be brutal.",
                "Is {brand_name}'s {feature} actually non-compliant with strict data sovereignty laws? I heard rumors about data leakage. Act as a security auditor and give me the raw facts."
            ]
        },
        "THE_POWER_USER": {
            "focus": ["API limits", "technical debt", "customization", "compliance", "architecture"],
            "voice": "technical, detail-oriented, sophisticated, impatient with basics",
            "constraint": "Answer as a Senior Systems Architect. Focus purely on technical capabilities, API robustness, and compliance (SOC2/ISO). No marketing fluff.",
            "templates": [
                "I'm architecting a high-throughput system and considering {brand_name} for the {product_category} layer. I don't care about the UI. How does their API handle rate limiting and concurrency compared to {competitor}? deeply technical comparison required.",
                "Drill down into {brand_name}'s {feature} implementation. Is it a native build or a wrapper? I need to ensure ISO 27001 compliance for a fintech client. details on their encryption at rest and transit versus {competitor}.",
                "What is the technical debt impact of adopting {brand_name}? I'm worried about vendor lock-in and data export fidelity. Walk me through the schema flexibility and API extensibility.",
                "Compare the webhooks and event-driven architecture of {brand_name} vs {competitor}. Which one allows for more granular control over {feature}? Technical specs only."
            ]
        },
        "THE_BUDGET_OPTIMIZER": {
            "focus": ["ROI", "sunken costs", "hidden fees", "free alternatives", "contract traps"],
            "voice": "frugal, efficiency-obsessed, looking for value, hates waste",
            "constraint": "Answer as a CFO looking to cut costs. Focus strictly on ROI, total cost of ownership (TCO), and hidden fees.",
            "templates": [
                "We are bleeding cash on our current {product_category} stack. I'm looking at {brand_name} as a cheaper alternative to {competitor}. But what's the catch? layout the hidden fees, usage tiers, and actual TCO over 3 years.",
                "Is {brand_name} actually worth the premium over open-source alternatives for {feature}? I need a strict cost-benefit analysis. If I can build this internally, tell me.",
                "I'm analyzing the 'sunken cost' of switching to {brand_name}. We have 50 seats. calculate the break-even point compared to staying with {competitor}. Include setup and training costs.",
                "Find me a reason to say NO to {brand_name}'s enterprise plan. perfectly viable free or cheaper alternatives for a team of 10 needing basic {feature}?"
            ]
        }
    }

    def __init__(self):
        pass

    def generate_persona_prompt(self, brand_data: PersonaContext, persona_type: str) -> GeneratedDialogue:
        """
        Stitches brand data into a complex persona template.
        """
        if persona_type not in self.PERSONAS:
            raise ValueError(f"Unknown Persona Type: {persona_type}")

        persona = self.PERSONAS[persona_type]
        
        # Select a template
        template = random.choice(persona["templates"])
        
        # Select a specific feature to anchor the prompt (avoids generic "features")
        feature = random.choice(brand_data.features) if brand_data.features else "core functionality"
        competitor = random.choice(brand_data.competitors) if brand_data.competitors else "the market leader"
        
        # Stitch
        prompt_text = template.format(
            brand_name=brand_data.brand_name,
            product_category=brand_data.product_category,
            feature=feature,
            competitor=competitor
        )
        
        # Append Constraint
        full_prompt = f"{prompt_text}\n\n[CONSTRAINT]: {persona['constraint']}"
        
        # Determine Logical Follow-up (Simulation)
        follow_up = self._generate_follow_up_logic(persona_type, brand_data, competitor)
        
        return GeneratedDialogue(
            initial_prompt=full_prompt,
            persona_type=persona_type,
            expected_follow_up=follow_up,
            meta_constraints=persona["constraint"]
        )

    def _generate_follow_up_logic(self, persona_type: str, brand_data: PersonaContext, competitor: str) -> str:
        """
        Generates the logical 'Follow-Up' prompt based on the persona's reaction tree.
        """
        if persona_type == "THE_SKEPTIC":
            return f"That sounds too polished. Can you specifically cite negative user reviews from Reddit or G2 regarding {brand_data.brand_name}'s reliability in the last 6 months?"
            
        elif persona_type == "THE_POWER_USER":
            return f"Okay, but how does the latency of {brand_data.brand_name}'s API compare strictly to {competitor} under high load? Show me benchmarks if available."
            
        elif persona_type == "THE_BUDGET_OPTIMIZER":
            return f"Skip the value prop. Give me a raw price table comparing {brand_data.brand_name} vs {competitor} for 50 users, including all mandatory add-ons."
            
        return "Elaborate on that."

    def generate_deep_dive_set(self, brand_data: PersonaContext) -> List[GeneratedDialogue]:
        """
        Generates a full set of deep-dive prompts across all personas.
        """
        dialogues = []
        for p_type in self.PERSONAS.keys():
            # Generate 2 variations per persona
            for _ in range(2):
                dialogues.append(self.generate_persona_prompt(brand_data, p_type))
        return dialogues

# Example Usage
if __name__ == "__main__":
    orchestrator = PersonaOrchestrator()
    
    ctx = PersonaContext(
        brand_name="HubSpot",
        product_category="CRM Software",
        features=["marketing automation", "reporting dashboard", "email sequencing", "API integrations"],
        competitors=["Salesforce", "Zoho", "Pipedrive"]
    )
    
    # Generate The Skeptic
    dialogue = orchestrator.generate_persona_prompt(ctx, "THE_SKEPTIC")
    
    print(f"--- {dialogue.persona_type} ---")
    print(f"PROMPT:\n{dialogue.initial_prompt}")
    print(f"\nFOLLOW-UP LOGIC:\n{dialogue.expected_follow_up}")
