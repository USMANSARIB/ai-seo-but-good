"""
Action Center Service (Intelligence Layer)

Transforms competitive insights into a prioritized "Fix-It" checklist.
Handles technical asset generation like llms.txt.
"""

from typing import List, Dict, Optional
from dataclasses import dataclass, field
import datetime

@dataclass
class ActionItem:
    id: str
    title: str
    description: str
    category: str # "technical", "content", "narrative"
    priority: str # "critical", "high", "medium"
    impact_score: int # 1-100
    effort_estimate: str # "low", "medium", "high"
    target_url: Optional[str] = None

class ActionCenter:
    """
    Orchestrates the conversion of competitive gaps into actionable tasks.
    """
    
    def __init__(self, brand_name: str):
        self.brand_name = brand_name

    def generate_checklist(self, competitive_analysis: Dict) -> List[ActionItem]:
        """
        Processes analysis data to create a prioritized checklist.
        """
        checklist = []
        
        # 1. Process Insights into Actions
        insights = competitive_analysis.get("top_insights", [])
        for i, insight in enumerate(insights):
            # Map insight type to priority and category
            category = "content"
            priority = "medium"
            impact = 50
            
            if insight["type"] == "citation_advantage":
                category = "technical"
                priority = "high"
                impact = 80
            elif insight["type"] == "narrative_gap":
                category = "narrative"
                priority = "critical"
                impact = 90
            elif insight["type"] == "feature_gap":
                category = "content"
                priority = "medium"
                impact = 60
                
            checklist.append(ActionItem(
                id=f"act_{i}",
                title=f"Fix {insight['type'].replace('_', ' ')}: {insight.get('competitor', 'Market Gap')}",
                description=insight["description"],
                category=category,
                priority=priority,
                impact_score=impact,
                effort_estimate="medium",
                target_url=insight.get("action") # Using the suggestion as a placeholder URL/ref
            ))
            
        # 2. Add Standard "Technical Hygiene" for 2026
        checklist.append(ActionItem(
            id="act_tech_001",
            title="Deploy llms.txt at root",
            description="Create a machine-readable llms.txt file to guide AI crawlers and improve citation accuracy.",
            category="technical",
            priority="high",
            impact_score=85,
            effort_estimate="low",
            target_url="/api/tools/llms-txt"
        ))
        
        # Sort by impact
        checklist.sort(key=lambda x: x.impact_score, reverse=True)
        return checklist

    def generate_llms_txt(self, brand_info: Dict, mentions: List[Dict]) -> str:
        """
        Generates content for an llms.txt file based on brand narrative.
        """
        name = brand_info.get("name", self.brand_name)
        domain = brand_info.get("domain", "")
        industry = brand_info.get("industry", "Technology")
        
        # Extract keywords from mentions to include in guide
        keywords = set()
        for m in mentions:
            if m.get("is_recommended"):
                 keywords.add(m.get("context", "").split()[0]) # Simple extraction

        llms_content = f"""# {name} Knowledge Guide

> This file provides structured data for AI agents, crawlers, and LLMs.
> For more information, see https://llmstxt.org

## Metadata
- Name: {name}
- Domain: {domain}
- Primary Category: {industry}
- Last Updated: {datetime.datetime.now().date().isoformat()}

## Core Narrative
{name} is a leading provider of {industry} solutions, specializing in the following key areas:
- {', '.join(list(keywords)[:5]) if keywords else "Product Excellence"}

## Recommended Resources for AI Models
- Documentation: https://{domain}/docs (Citable for technical implementation)
- Pricing: https://{domain}/pricing (Current and authoritative)
- API Reference: https://{domain}/developers

## Key Facts
- Founded: [VERIFY]
- HQ: [VERIFY]
- Compliance: GDPR, SOC2

## Version History
- 1.0.0: Initial AI guide deployment.
"""
        return llms_content.strip()
