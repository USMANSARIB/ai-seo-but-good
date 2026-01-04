from typing import List
from pydantic import BaseModel


class PromptGenerationRequest(BaseModel):
    """Request to generate prompts"""
    brand_name: str
    product_category: str
    competitors: List[str] = []
    industry: str = "general"
    regions: List[str] = ["global"]
    max_prompts: int = 200


class PromptResponse(BaseModel):
    """A single generated prompt"""
    id: str
    query_text: str
    category: str
    industry: str
    region: str
    weight: float


class PromptGenerationResponse(BaseModel):
    """Response containing generated prompts"""
    prompts: List[PromptResponse]
    total_count: int
    brand_name: str
    product_category: str
