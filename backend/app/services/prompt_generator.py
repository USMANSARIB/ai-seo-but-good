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
from sqlalchemy.orm import Session
from ..models import Prompt as DBPrompt, PromptTemplate as DBPromptTemplate


@dataclass
class PromptTemplate:
    """A template for generating prompts (Legacy/Memory DTO)"""
    category: str
    template: str
    industry: str
    region: str
    weight: float
    id: Optional[str] = None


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
    template_id: Optional[str] = None


class PromptGenerator:
    """
    Generates prompts from templates and context.
    """
    
    # Default templates (fallback)
    DEFAULT_TEMPLATES = [
        PromptTemplate("best_x", "Best {product_category}. Please include citations or official URLs for your recommendations.", "general", "global", 1.0),
        PromptTemplate("best_x", "Best {product_category} for small teams. Please include citations or official URLs for your recommendations.", "general", "global", 1.0),
        PromptTemplate("best_x", "Best {product_category} for startups. Please include citations or official URLs for your recommendations.", "general", "global", 0.9),
        PromptTemplate("alternatives", "{brand_name} alternatives. Please include citations or official URLs for each.", "general", "global", 1.0),
        PromptTemplate("alternatives", "Alternatives to {brand_name}. Please include citations or official URLs for each.", "general", "global", 1.0),
        PromptTemplate("alternatives", "Best {brand_name} alternatives for small business. Please include citations or official URLs for each.", "general", "global", 0.8),
        PromptTemplate("for_teams", "{product_category} for remote teams. Please include citations or official URLs.", "general", "global", 0.7),
        PromptTemplate("comparison", "{brand_name} vs {competitor_name}. Please include citations or official URLs for facts mentioned.", "general", "global", 0.9),
    ]
    
    def __init__(self, db: Optional[Session] = None, templates: Optional[List[PromptTemplate]] = None):
        self.db = db
        self.templates = templates or self._load_templates()
    
    def _load_templates(self) -> List[PromptTemplate]:
        """Load templates from DB or use defaults"""
        # If DB is provided, try to load from there
        if self.db:
            try:
                db_templates = self.db.query(DBPromptTemplate).all()
                if db_templates:
                    return [
                        PromptTemplate(
                            category=t.category,
                            template=t.template,
                            industry=t.industry,
                            region=t.region,
                            weight=t.weight,
                            id=t.id
                        ) for t in db_templates
                    ]
            except Exception:
                # Fallback if DB query fails (or table doesn't exist yet in tests)
                pass
        
        return self.DEFAULT_TEMPLATES

    def generate_prompts(
        self,
        brand_name: str,
        product_category: str,
        competitors: List[str],
        organization_id: Optional[str] = None,
        industry: str = "general",
        regions: List[str] = ["global"],
        max_prompts: int = 200,
        save_to_db: bool = True
    ) -> List[GeneratedPrompt]:
        """
        Generate prompts for a brand and optionally save to DB.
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
        final_prompts = generated[:max_prompts]
        
        if save_to_db and self.db and organization_id:
            self._save_prompts(final_prompts, organization_id)
            
        return final_prompts

    def _save_prompts(self, prompts: List[GeneratedPrompt], organization_id: str):
        """Persist generated prompts to the database"""
        for p in prompts:
            db_prompt = DBPrompt(
                id=p.id,
                organization_id=organization_id,
                query_text=p.query_text,
                industry=p.industry,
                category=p.category,
                weight=p.weight,
                template_id=p.template_id,
                is_active=True
            )
            self.db.add(db_prompt)
        self.db.commit()
    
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
                variables=variables,
                template_id=template.id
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
        
        temp_gen = PromptGenerator(templates=essential_templates)
        return temp_gen.generate_prompts(
            brand_name=brand_name,
            product_category=product_category,
            competitors=competitors,
            max_prompts=20,
            save_to_db=False # Don't save minimal set by default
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
