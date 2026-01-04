"""
Prompt Intelligence Engine

Generates buyer-intent prompts for AI model scanning.
Uses templates + permutation logic to create focused, high-intent queries.

Design Principles:
1. Controlled explosion (50-200 prompts, not thousands)
2. Industry-specific relevance
3. Regional variation support
4. Versioning for reproducibility
"""

from typing import List, Dict, Optional
from dataclasses import dataclass
import uuid


@dataclass
class PromptTemplate:
    """A template for generating prompts"""
    category: str
    template: str
    industry: str
    region: str
    weight: float


@dataclass
class GeneratedPrompt:
    """A generated, ready-to-execute prompt"""
    id: str
    query_text: str
    category: str
    industry: str
    region: str
    weight: float
    variables: Dict[str, str]


class PromptGenerator:
    """
    Generates prompts from templates and context.
    
    Example:
        Template: "Best {product_category}"
        Context: {"product_category": "CRM"}
        Output: "Best CRM"
    """
    
    # Default templates (can be overridden from DB)
    DEFAULT_TEMPLATES = [
        PromptTemplate("best_x", "Best {product_category}", "general", "global", 1.0),
        PromptTemplate("best_x", "Best {product_category} for small teams", "general", "global", 1.0),
        PromptTemplate("best_x", "Best {product_category} for startups", "general", "global", 0.9),
        PromptTemplate("alternatives", "{brand_name} alternatives", "general", "global", 1.0),
        PromptTemplate("alternatives", "Alternatives to {brand_name}", "general", "global", 1.0),
        PromptTemplate("alternatives", "Best {brand_name} alternatives for small business", "general", "global", 0.8),
        PromptTemplate("for_teams", "{product_category} for remote teams", "general", "global", 0.7),
        PromptTemplate("comparison", "{brand_name} vs {competitor_name}", "general", "global", 0.9),
    ]
    
    def __init__(self, templates: Optional[List[PromptTemplate]] = None):
        self.templates = templates or self.DEFAULT_TEMPLATES
    
    def generate_prompts(
        self,
        brand_name: str,
        product_category: str,
        competitors: List[str],
        industry: str = "general",
        regions: List[str] = ["global"],
        max_prompts: int = 200
    ) -> List[GeneratedPrompt]:
        """
        Generate prompts for a brand.
        
        Args:
            brand_name: The brand to track (e.g., "HubSpot")
            product_category: What they make (e.g., "CRM")
            competitors: List of competitor names
            industry: Industry filter
            regions: Regions to target
            max_prompts: Maximum prompts to generate
        
        Returns:
            List of generated prompts, prioritized by weight
        """
        generated = []
        
        # Filter templates by industry and region
        relevant_templates = [
            t for t in self.templates
            if (t.industry == industry or t.industry == "general")
            and any(t.region == r or t.region == "global" for r in regions)
        ]
        
        for template in relevant_templates:
            # Expand template with different variable combinations
            prompts = self._expand_template(
                template,
                brand_name,
                product_category,
                competitors,
                regions
            )
            generated.extend(prompts)
        
        # Sort by weight (descending) and limit
        generated.sort(key=lambda p: p.weight, reverse=True)
        return generated[:max_prompts]
    
    def _expand_template(
        self,
        template: PromptTemplate,
        brand_name: str,
        product_category: str,
        competitors: List[str],
        regions: List[str]
    ) -> List[GeneratedPrompt]:
        """Expand a single template into multiple prompts"""
        prompts = []
        
        # Build variable sets based on template requirements
        if "{competitor_name}" in template.template:
            # Generate one prompt per competitor
            variables_list = [{"brand_name": brand_name, "competitor_name": comp} 
                            for comp in competitors[:3]]  # Max 3 competitors
        elif "{brand_name}" in template.template:
            variables_list = [{"brand_name": brand_name}]
        else:
            variables_list = [{}]
        
        for variables in variables_list:
            # Add common variables
            variables["product_category"] = product_category
            
            # Generate prompt text
            query_text = template.template.format(**variables)
            
            prompt = GeneratedPrompt(
                id=str(uuid.uuid4()),
                query_text=query_text,
                category=template.category,
                industry=template.industry,
                region=template.region,
                weight=template.weight,
                variables=variables
            )
            prompts.append(prompt)
        
        return prompts
    
    def generate_minimal_set(
        self,
        brand_name: str,
        product_category: str,
        competitors: List[str]
    ) -> List[GeneratedPrompt]:
        """
        Generate a minimal set (~20 prompts) for quick testing.
        Useful for MVP demos.
        """
        essential_templates = [
            t for t in self.templates
            if t.weight >= 0.9  # Only high-priority templates
        ]
        
        temp_gen = PromptGenerator(essential_templates)
        return temp_gen.generate_prompts(
            brand_name=brand_name,
            product_category=product_category,
            competitors=competitors,
            max_prompts=20
        )


# Usage Example
if __name__ == "__main__":
    generator = PromptGenerator()
    
    prompts = generator.generate_prompts(
        brand_name="HubSpot",
        product_category="CRM",
        competitors=["Salesforce", "Zoho", "Pipedrive"],
        industry="general",
        regions=["global", "india"],
        max_prompts=50
    )
    
    print(f"Generated {len(prompts)} prompts:")
    for i, p in enumerate(prompts[:10], 1):
        print(f"{i}. [{p.category}] {p.query_text} (weight: {p.weight})")
