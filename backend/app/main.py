from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .database import engine, Base, get_db, SessionLocal
from . import models
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import random
import asyncio

# Services
from .services.prompt_generator import PromptGenerator
from .automation.scan_orchestrator import ScanOrchestrator, ScanConfig
from .services.extraction_engine import extract_from_response
from .services.som_calculator import calculate_som
from .services.competitive_reasoning import analyze_competition
from .schemas.prompts import PromptGenerationRequest, PromptGenerationResponse, PromptResponse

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
    name: str
    domain: str
    is_competitor: bool = False

class PromptCreate(BaseModel):
    query_text: str
    industry: Optional[str] = None

class ScanRequest(BaseModel):
    organization_id: str
    models: List[str] = ["chatgpt"] # Default to just one for safety

class ScanStatusResponse(BaseModel):
    job_id: str
    status: str
    completed: int
    total: int
    current_model: Optional[str] = None
    results: List[Dict[str, Any]] = []

# --- Background Tasks ---

async def run_scan_worker(job_id: str, prompts: List[Any], model_names: List[str]):
    """Background worker to run the scan"""
    db = SessionLocal()
    try:
        orchestrator = ScanOrchestrator(db=db)
        # Initialize browser (headless=True for server)
        await orchestrator.initialize(headless=True)
        
        # Verify/Login to models (Mock login check for now if cookies not set)
        # In real usage, you'd need the browser context with cookies.
        
        config = ScanConfig(
            models=model_names,
            max_prompts=len(prompts),
            retry_count=2
        )
        
        await orchestrator.run_scan(prompts, config, job_id=job_id)
        await orchestrator.close()
        
    except Exception as e:
        print(f"Scan Worker Failed: {e}")
        # Update job status to failed
        job = db.query(models.ScanJob).filter(models.ScanJob.id == job_id).first()
        if job:
            job.status = "failed"
            db.commit()
    finally:
        db.close()

import os
from pathlib import Path

# ... (existing imports)

# --- Session Status Endpoint ---
@app.get("/sessions/status")
def get_session_status():
    """Check which models have saved sessions"""
    # Assuming sessions are stored in "sessions/" relative to project root or backend
    # Based on SessionManager, it's in project_root/sessions
    
    # We need to find the project root. 
    # Current file is backend/app/main.py
    # SessionManager says: Path(__file__).parent.parent.parent / "sessions"
    # So: backend/app/ -> backend/ -> root/ -> sessions/
    
    base_dir = Path(__file__).resolve().parent.parent.parent
    session_dir = base_dir / "sessions"
    
    models = ["chatgpt", "gemini", "perplexity"]
    status = {}
    
    for model in models:
        # Check if file exists and is not empty
        file_path = session_dir / f"{model}_session"
        status[model] = file_path.exists() and file_path.stat().st_size > 0
        
    return {"sessions": status}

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
def start_scan(request: ScanRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Start a real scan job in the background"""
    
    # 1. Create Job Entry
    job = models.ScanJob(
        organization_id=request.organization_id,
        status="pending"
    )
    db.add(job)
    db.commit()
    db.refresh(job)
    
    # 2. Get Prompts (Active ones)
    prompts = db.query(models.Prompt).filter_by(
        organization_id=request.organization_id,
        is_active=True
    ).all()
    
    if not prompts:
        # Fallback: Generate minimal prompts if none exist
        # This prevents the "scan does nothing" error for new users
        # Fetch brand info
        brand = db.query(models.Brand).filter_by(organization_id=request.organization_id, is_competitor=False).first()
        comps = db.query(models.Brand).filter_by(organization_id=request.organization_id, is_competitor=True).all()
        
        if brand:
            gen = PromptGenerator(db)
            prompts = gen.generate_prompts(
                brand_name=brand.name,
                product_category=brand.industry or "Software",
                competitors=[c.name for c in comps],
                organization_id=request.organization_id,
                max_prompts=10,
                save_to_db=True
            )
    
    # 3. Queue Background Task
    # We pass the prompt objects (or their data) to the worker
    background_tasks.add_task(run_scan_worker, job.id, prompts, request.models)
    
    return {
        "job_id": job.id,
        "status": "pending",
        "prompt_count": len(prompts),
        "message": f"Scan started with {len(prompts)} prompts across {request.models}"
    }

@app.get("/scan/{job_id}/status")
def get_scan_status(job_id: str, db: Session = Depends(get_db)):
    """Poll scan status"""
    job = db.query(models.ScanJob).filter(models.ScanJob.id == job_id).first()
    if not job:
        raise HTTPException(status_code=404, detail="Job not found")
    
    # Calculate progress
    total = len(job.executions) if job.executions else 0
    completed = len([e for e in job.executions if e.status in ['completed', 'failed']]) if job.executions else 0
    
    # Get latest results
    results = [
        {
            "model": r.model_name,
            "response_preview": r.raw_response[:100] + "..." if r.raw_response else ""
        }
        for r in job.results[-5:] # Last 5
    ]
    
    return {
        "job_id": job.id,
        "status": job.status,
        "completed": completed,
        "total": total,
        "results": results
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

@app.post("/prompts/generate", response_model=PromptGenerationResponse)
def generate_prompts(request: PromptGenerationRequest, db: Session = Depends(get_db)):
    """
    Generate buyer-intent prompts for scanning.
    
    This is Phase 2 of the MVP: Prompt Intelligence Engine.
    """
    generator = PromptGenerator(db)
    
    # Get Organization ID (For MVP assuming single org or from headers, but let's just query first)
    # Ideally request should have org_id, but prompt schema might not have it.
    # We'll fetch the first org.
    org = db.query(models.Organization).first()
    org_id = org.id if org else None
    
    generated = generator.generate_prompts(
        brand_name=request.brand_name,
        product_category=request.product_category,
        competitors=request.competitors,
        industry=request.industry,
        regions=request.regions,
        max_prompts=request.max_prompts,
        organization_id=org_id,
        save_to_db=True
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
    generator = PromptGenerator(db)
    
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

@app.get("/scans/recent")
def get_recent_scans(db: Session = Depends(get_db)):
    """List recent scan jobs for selection in UI"""
    jobs = db.query(models.ScanJob).order_by(models.ScanJob.created_at.desc()).limit(10).all()
    
    return {
        "scans": [
            {
                "id": j.id,
                "status": j.status,
                "created_at": j.created_at,
                "prompt_count": len(j.executions) if j.executions else 0,
                "results": [
                    {
                        "id": r.id,
                        "model": r.model_name
                    }
                    for r in j.results
                ]
            }
            for j in jobs
        ]
    }

# --- Overlay & Causal Analysis Endpoints (Phase 2) ---
from .services.overlay_engine import OverlayEngine

@app.post("/analysis/trigger/{scan_result_id}")
def trigger_overlay_analysis(scan_result_id: str, db: Session = Depends(get_db)):
    """
    Trigger the Causal Overlay analysis for a specific scan result.
    Run strictly as an additive, post-scan process.
    """
    engine = OverlayEngine(db)
    results = engine.run_analysis(scan_result_id)
    return {"message": "Analysis completed", "results_count": len(results), "results": results}

@app.get("/analysis/results/{scan_result_id}")
def get_overlay_results(scan_result_id: str, db: Session = Depends(get_db)):
    """
    Retrieve stored overlay analysis results for a scan result.
    """
    results = db.query(models.OverlayAnalysis).filter(
        models.OverlayAnalysis.scan_result_id == scan_result_id
    ).all()
    
    return {
        "scan_result_id": scan_result_id,
        "count": len(results),
        "analyses": [
            {
                "engine": r.engine_name,
                "target": r.target_brand_name,
                "classification": r.classification,
                "data": r.output_payload,
                "created_at": r.created_at
            }
            for r in results
        ]
    }