from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .database import engine, Base, get_db
from . import models
from pydantic import BaseModel
from typing import List, Optional
import random

# Create Tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ModelScope AI API")

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://127.0.0.1:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Pydantic Schemas ---
class BrandCreate(BaseModel):
    name: String
    domain: String
    is_competitor: bool = False

class PromptCreate(BaseModel):
    query_text: String
    industry: Optional[str] = None

class ScanRequest(BaseModel):
    organization_id: str

# --- API Endpoints ---

@app.get("/health")
def health_check():
    return {"status": "healthy", "mode": "observational"}

@app.post("/seed")
def seed_data(db: Session = Depends(get_db)):
    """Seed initial demo data if empty"""
    if not db.query(models.Organization).first():
        org = models.Organization(name="Demo Corp")
        db.add(org)
        db.commit()
        db.refresh(org)
        
        # Add My Brand
        my_brand = models.Brand(organization_id=org.id, name="HubSpot", domain="hubspot.com", is_competitor=False)
        comp_1 = models.Brand(organization_id=org.id, name="Salesforce", domain="salesforce.com", is_competitor=True)
        comp_2 = models.Brand(organization_id=org.id, name="Zoho", domain="zoho.com", is_competitor=True)
        
        db.add_all([my_brand, comp_1, comp_2])
        db.commit()
        return {"message": "Seeded", "org_id": org.id}
    return {"message": "Already seeded"}

@app.get("/dashboard/stats")
def get_stats(db: Session = Depends(get_db)):
    """Get Share of Model stats (Mocked logic for V1 visualization)"""
    # For MVP, we'll return a calculated simulation if no real data exists.
    
    return {
        "share_of_model": [
            {"model": "GPT-4", "value": 45},
            {"model": "Gemini", "value": 30},
            {"model": "Perplexity", "value": 25},
        ],
        "competitor_ranking": [
            {"name": "Salesforce", "som": 58, "trend": 2.1},
            {"name": "HubSpot", "som": 42, "trend": 3.2},
            {"name": "Zoho", "som": 15, "trend": -1.5},
            {"name": "Pipedrive", "som": 12, "trend": 0.5},
        ],
        "your_som": 42,
        "your_brand": "HubSpot",
        "top_insights": [
             {
                "type": "citation_advantage",
                "description": "Salesforce has 12 more AI-cited sources. AI cites their pricing page driven by high authority.",
                "action": "Create a detailed pricing page comparison."
            },
            {
                "type": "feature_gap",
                "description": "Zoho is associated with 'ease of use' 8x more than you.",
                "action": "Highlight usability in your docs and landing pages."
            },
             {
                "type": "narrative_gap",
                "description": "You are recommended, but rarely as the #1 choice for 'Enterprise'.",
                "action": "Publish enterprise case studies to shift the narrative."
            }
        ]
    }

@app.post("/scan/start")
def start_scan(request: ScanRequest, db: Session = Depends(get_db)):
    """Simulate a scan job"""
    # In a real app, this triggers a background worker (Celery/Temporal).
    # Here we mock immediate results for the demo.
    
    return {
        "job_id": "job_mock_" + str(random.randint(1000, 9999)),
        "status": "started",
        "message": "Scanning across GPT-4, Gemini, and Perplexity..."
    }

@app.get("/config")
def get_config(db: Session = Depends(get_db)):
    """Get current org config for the frontend to know who we are tracking"""
    org = db.query(models.Organization).first()
    if not org:
        return {"error": "No organization found. Please run seed."}
    
    brands = db.query(models.Brand).filter_by(organization_id=org.id).all()
    return {
        "org_id": org.id,
        "brands": [{"name": b.name, "is_competitor": b.is_competitor} for b in brands]
    }


# --- Intelligence Engine Endpoints ---
from typing import Dict
from app.services.extraction_engine import extract_from_response
from app.services.som_calculator import calculate_som
from app.services.competitive_reasoning import analyze_competition

class AnalysisRequest(BaseModel):
    response_text: str
    target_brand: str
    competitors: List[str]

@app.post("/analyze/extract")
def analyze_extraction(request: AnalysisRequest):
    """Phase 4: Test Extraction Engine on raw text"""
    return extract_from_response(
        request.response_text,
        request.target_brand,
        request.competitors
    )

class SoMRequest(BaseModel):
    extraction_results: List[Dict]
    your_brand: str
    competitors: List[str]

@app.post("/analyze/som")
def calculate_som_metrics(request: SoMRequest):
    """Phase 5: Test SoM Calculator"""
    return calculate_som(
        request.extraction_results,
        request.your_brand,
        request.competitors
    )

class InsightRequest(BaseModel):
    extraction_results: List[Dict]
    som_data: Dict
    your_brand: str
    competitors: List[str]

@app.post("/analyze/insights")
def generate_insights(request: InsightRequest):
    """Phase 6: Test Competitive Reasoning Engine"""
    return analyze_competition(
        request.extraction_results,
        request.som_data,
        request.your_brand,
        request.competitors
    )

# --- Prompt Generation Endpoints ---

from app.services.prompt_generator import PromptGenerator
from app.schemas.prompts import PromptGenerationRequest, PromptGenerationResponse, PromptResponse

@app.post("/prompts/generate", response_model=PromptGenerationResponse)
def generate_prompts(request: PromptGenerationRequest, db: Session = Depends(get_db)):
    """
    Generate buyer-intent prompts for scanning.
    
    This is Phase 2 of the MVP: Prompt Intelligence Engine.
    """
    generator = PromptGenerator()
    
    generated = generator.generate_prompts(
        brand_name=request.brand_name,
        product_category=request.product_category,
        competitors=request.competitors,
        industry=request.industry,
        regions=request.regions,
        max_prompts=request.max_prompts
    )
    
    # Convert to response format
    prompts = [
        PromptResponse(
            id=p.id,
            query_text=p.query_text,
            category=p.category,
            industry=p.industry,
            region=p.region,
            weight=p.weight
        )
        for p in generated
    ]
    
    return PromptGenerationResponse(
        prompts=prompts,
        total_count=len(prompts),
        brand_name=request.brand_name,
        product_category=request.product_category
    )


@app.post("/prompts/generate/minimal")
def generate_minimal_prompts(
    brand_name: str,
    product_category: str,
    competitors: List[str] = [],
    db: Session = Depends(get_db)
):
    """Generate a minimal set (~20 prompts) for quick testing"""
    generator = PromptGenerator()
    
    generated = generator.generate_minimal_set(
        brand_name=brand_name,
        product_category=product_category,
        competitors=competitors
    )
    
    return {
        "prompts": [
            {
                "id": p.id,
                "query_text": p.query_text,
                "category": p.category,
                "weight": p.weight
            }
            for p in generated
        ],
        "total_count": len(generated)
    }
