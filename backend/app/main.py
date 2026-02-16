import sys
import asyncio
from .logger import logger

# FORCE PROACTOR EVENT LOOP ON WINDOWS (Fixes Playwright Subprocess Error)
if sys.platform == 'win32':
    logger.debug("Setting WindowsProactorEventLoopPolicy...")
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

from fastapi import FastAPI, Depends, HTTPException, BackgroundTasks, Request
from fastapi.responses import JSONResponse
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.orm import Session
from .database import engine, Base, get_db, SessionLocal
from . import models
from pydantic import BaseModel
from typing import List, Optional, Dict, Any
import random
import traceback
from datetime import datetime, timedelta
from datetime import datetime as dt
import os
from pathlib import Path

# Services
from .services.prompt_generator import PromptGenerator
from .automation.scan_orchestrator import ScanOrchestrator, ScanConfig
from .services.extraction_engine import ExtractionEngine
from .services.som_calculator import SoMCalculator, calculate_som
from .services.som_calculator_v2 import ProbabilisticSoMCalculator, SoMSnapshot as V8Snapshot, ProbabilisticSoMResult
from .services.competitive_reasoning import analyze_competition
from .services.action_center import ActionCenter, ActionItem
from .services.knowledge_patcher import KnowledgePatcher
from .services.attribution.engine import AttributionEngine
from .services.attribution.connectors import GA4Connector, CRMConnector
from .schemas.prompts import PromptGenerationRequest, PromptGenerationResponse, PromptResponse
from .services.persona_orchestrator import PersonaOrchestrator, PersonaContext
from .services.ground_truth_vault import GroundTruthVault
from .services.entity_relationship_tracker import EntityRelationshipTracker
from .services.discovery_engine import DiscoveryEngine
from .services.content_authority_scorer import ContentAuthorityScorer, ContentAsset
from .services.community_monitor import CommunityAuthorityMonitor
from .services.attribution_bridge import AttributionBridge, NetworkEvent
from .services.intelligence_orchestrator import IntelligenceOrchestrator
from .services.intelligence_provider import get_intelligence_provider, BrandIdentity
from .services.strategy_agent import StrategyAgent
from .services.prompt_queue import PromptQueue

# Initialize V7 Services
strategy_agent = StrategyAgent()
prompt_queue = PromptQueue()

# Create Tables
Base.metadata.create_all(bind=engine)

app = FastAPI(title="ModelScope AI API")

# Helper to inject CORS headers into error responses
def add_cors_headers(request: Request, response: JSONResponse):
    """Manually add CORS headers to exception responses (FastAPI middleware bypass fix)"""
    origin = request.headers.get("origin")
    if origin:  # Allow all origins for development
        response.headers["Access-Control-Allow-Origin"] = origin
        response.headers["Access-Control-Allow-Credentials"] = "true"
    return response

# Global Exception Handler with CORS fix
@app.exception_handler(Exception)
async def global_exception_handler(request: Request, exc: Exception):
    logger.error(f"Global exception: {str(exc)}\n{traceback.format_exc()}")
    response = JSONResponse(
        status_code=500,
        content={"message": "Internal Server Error", "details": str(exc)},
    )
    return add_cors_headers(request, response)

# Pydantic Validation Error Handler (Critical Debugger)
from fastapi.exceptions import RequestValidationError

@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(f"CRITICAL: Validation Error on {request.url.path}")
    try:
        body = await request.body()
        logger.error(f"Request Body: {body.decode('utf-8')}")
    except:
        logger.error("Could not read request body")
    logger.error(f"Validation Error Details: {exc.errors()}")
    
    response = JSONResponse(
        status_code=422,
        content={"error": "Schema Mismatch", "details": exc.errors()},
    )
    return add_cors_headers(request, response)

# CORS moved to bottom of file to wrap entire app (production-grade fix)


# --- Data Transfer Objects ---
class PromptDTO:
    """Simple Data Transfer Object for passing prompts to background workers safely"""
    def __init__(self, id: str, query_text: str, category: str = None):
        self.id = id
        self.query_text = query_text
        self.category = category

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
    models: List[str] = ["chatgpt", "gemini", "perplexity"] # Default to all three as requested
    limit: Optional[int] = None

class AnalyzeWebsiteRequest(BaseModel):
    url: str

@app.post("/onboarding/analyze")
async def analyze_website(request: AnalyzeWebsiteRequest):
    """
    V7 Magic Autocomplete: Deep scrape a website and extract brand identity.
    Uses Gemini 1.5 Flash for intelligent extraction.
    """
    try:
        provider = await get_intelligence_provider()
        identity, raw_content = await provider.deep_analyze_brand(request.url)
        
        # Cache raw content for Strategy Generation (Step 2)
        if raw_content:
            prompt_queue.cache_crawl_data(request.url, raw_content)
        
        return {
            "status": "success",
            "brand_name": identity.brand_name,
            "product_category": identity.product_category,
            "primary_competitors": identity.primary_competitors,
            "target_industry": identity.target_industry,
            "detected_region": identity.detected_region,
            "strategic_keywords": identity.strategic_keywords,
            "tech_stack_clues": identity.tech_stack_clues,
            "reasoning_summary": identity.reasoning_summary,
            "debug": {
                "content_length": identity.raw_content_length
            }
        }
    except Exception as e:
        logger.error(f"Website analysis failed: {e}")
        return {
            "status": "error",
            "message": str(e)
        }

class OnboardingRequest(BaseModel):
    brandName: str
    website: Optional[str] = None
    productCategory: str
    industry: str
    region: str
    competitors: List[str]

@app.post("/onboarding")
async def handle_onboarding(request: OnboardingRequest, background_tasks: BackgroundTasks, db: Session = Depends(get_db)):
    """Initialize or update organization and brands from onboarding"""
    # 1. Get or Create Org
    org = db.query(models.Organization).first()
    if not org:
        org = models.Organization(name=f"{request.brandName} Org")
        db.add(org)
        db.commit()
        db.refresh(org)
    
    # 2. Clear existing brands (for simplicity in demo/singleton mode)
    db.query(models.Brand).filter_by(organization_id=org.id).delete()
    
    # 3. Add My Brand
    my_brand = models.Brand(
        organization_id=org.id,
        name=request.brandName,
        domain=request.website,
        industry=request.productCategory,
        is_competitor=False
    )
    db.add(my_brand)
    
    # 4. Add Competitors
    for comp_name in request.competitors:
        if comp_name and comp_name.strip():
            comp_brand = models.Brand(
                organization_id=org.id,
                name=comp_name.strip(),
                is_competitor=True
            )
            db.add(comp_brand)
    
    db.commit()
    db.refresh(org)
    
    # 5. Trigger Strategy Engine (Background)
    # Use website from request if available, strictly used for cache key lookup
    target_url = request.website if request.website else ""
    background_tasks.add_task(
        run_strategy_pipeline,
        brand_name=request.brandName,
        website=target_url,
        competitors=request.competitors,
        market_context=f"Industry: {request.industry}, Region: {request.region}"
    )

    return {"status": "success", "org_id": org.id, "message": "Strategy Engine Started"}

async def run_strategy_pipeline(brand_name: str, website: str, competitors: List[str], market_context: str):
    """
    Background Task: Executes DeepSeek Strategy -> Redis Queue
    """
    logger.info(f"[StrategyPipeline] Starting for {brand_name}...")
    
    # 1. Fetch raw data from Short-Term Memory (Redis)
    raw_content = prompt_queue.get_crawl_data(website)
    if not raw_content:
        logger.warning(f"[StrategyPipeline] No cached crawl data for {website}. Using fallback context.")
        raw_content = f"Brand: {brand_name}\nTarget Competitors: {', '.join(competitors)}\nThis is a {market_context} company."
    
    # 2. Generate Strategy
    behaviors = await strategy_agent.generate_strategy(raw_content, market_context, competitors, brand_name=brand_name)
    
    # 3. Push to Queue
    if behaviors:
        prompt_queue.push_behaviors(behaviors)
        logger.info(f"[StrategyPipeline] Successfully queued {len(behaviors)} behaviors for {brand_name}")
    else:
        logger.error(f"[StrategyPipeline] Failed to generate behaviors for {brand_name}")

# --- V7.1 Interactive Strategy Review Endpoints ---

class StrategyPreviewRequest(BaseModel):
    website: str
    sample_size: int = 50
    market_context: str = "General Market"
    competitors: List[str] = []

class StrategyConfirmRequest(BaseModel):
    behaviors: List[Dict[str, Any]]  # The final ordered list from frontend

@app.post("/onboarding/strategy/preview")
async def preview_strategy(request: StrategyPreviewRequest, db: Session = Depends(get_db)):
    """
    Generate strategy prompts WITHOUT pushing to queue.
    Returns the list for user review/editing.
    """
    try:
        logger.info(f"[StrategyPreview] Generating {request.sample_size} prompts for {request.website}")
        
        # Get brand name from DB for context-aware generation
        org = db.query(models.Organization).first()
        brand_name = ""
        if org:
            my_brand = db.query(models.Brand).filter_by(organization_id=org.id, is_competitor=False).first()
            brand_name = my_brand.name if my_brand else ""
        
        # 1. Get cached crawl data
        raw_content = prompt_queue.get_crawl_data(request.website)
        if not raw_content:
            logger.warning(f"[StrategyPreview] No cached data. Using minimal context.")
            raw_content = f"Brand: {brand_name}\nWebsite: {request.website}\nCompetitors: {', '.join(request.competitors)}"
        
        # 2. Generate (but don't push)
        behaviors = await strategy_agent.generate_strategy(
            crawl_data=raw_content,
            market_context=request.market_context,
            competitors=request.competitors,
            sample_size=request.sample_size,
            brand_name=brand_name
        )
        
        return {
            "status": "success",
            "count": len(behaviors),
            "behaviors": behaviors
        }
    except Exception as e:
        logger.error(f"[StrategyPreview] ERROR: {e}")
        logger.error(f"[StrategyPreview] Traceback: {traceback.format_exc()}")
        raise HTTPException(status_code=500, detail=str(e))


@app.post("/onboarding/strategy/confirm")
async def confirm_strategy(request: StrategyConfirmRequest, db: Session = Depends(get_db)):
    """
    Push the user-approved (and potentially reordered) behaviors to Redis Queue.
    AND persist them to the Database as active Prompts for scanning.
    """
    if not request.behaviors:
        raise HTTPException(status_code=400, detail="No behaviors provided")
    
    # 1. Push to Redis Queue (for future advanced workflows)
    prompt_queue.push_behaviors(request.behaviors)
    logger.info(f"[StrategyConfirm] Pushed {len(request.behaviors)} behaviors to queue")
    
    # 2. Persist to Database (Critical: makes them available for /scan/start)
    org = db.query(models.Organization).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")
    
    # Deactivate old prompts (optional: clean slate per strategy generation)
    db.query(models.Prompt).filter_by(organization_id=org.id).update({"is_active": False})
    
    # Convert behaviors to Prompt records
    for behavior in request.behaviors:
        prompt_db = models.Prompt(
            organization_id=org.id,
            query_text=behavior["prompt"],
            category=behavior.get("persona", "STRATEGY"),
            weight=behavior.get("priority_score", 0.5),
            persona=behavior.get("persona"),
            funnel_stage=behavior.get("tier", "MEDIUM"),
            is_active=True
        )
        db.add(prompt_db)
    
    db.commit()
    logger.info(f"[StrategyConfirm] Saved {len(request.behaviors)} prompts to database")
    
    return {
        "status": "success",
        "queued": len(request.behaviors),
        "saved_to_db": len(request.behaviors)
    }

class SettingsUpdate(BaseModel):
    brandName: Optional[str] = None
    website: Optional[str] = None
    industry: Optional[str] = None
    competitors: Optional[List[str]] = None
    scanConfig: Optional[Dict] = None

@app.put("/settings")
def update_settings(request: SettingsUpdate, db: Session = Depends(get_db)):
    """Update brand and competitor settings"""
    org = db.query(models.Organization).first()
    if not org:
        raise HTTPException(status_code=404, detail="Organization not found")

    brand = db.query(models.Brand).filter_by(organization_id=org.id, is_competitor=False).first()
    
    # Update Brand Details
    if request.brandName:
        brand.name = request.brandName
        # Also update org name for consistency
        org.name = f"{request.brandName} Org"
        
    if request.website:
        brand.domain = request.website
        
    if request.industry:
        brand.industry = request.industry

    # Update Competitors
    if request.competitors is not None:
        # 1. Remove existing competitors
        db.query(models.Brand).filter_by(organization_id=org.id, is_competitor=True).delete()
        
        # 2. Add new ones
        for comp_name in request.competitors:
            if comp_name and comp_name.strip():
                db.add(models.Brand(
                    organization_id=org.id,
                    name=comp_name.strip(),
                    is_competitor=True,
                    industry=brand.industry # inherit industry
                ))

    # Update Scan Configuration
    if request.scanConfig:
        current_settings = dict(org.settings) if org.settings else {}
        current_settings.update(request.scanConfig)
        org.settings = current_settings
        # For SQLite JSON update, we sometimes need to flag modified if utilizing mutable JSON extension, 
        # but re-assigning usually works or we use flag_modified. 
        # Since we re-assigned org.settings, SQLAlchemy should pick it up.

    db.commit()
    return {"status": "success"}

class ScanStatusResponse(BaseModel):
    job_id: str
    status: str
    completed: int
    total: int
    current_model: Optional[str] = None
    results: List[Dict[str, Any]] = []

async def run_scan_worker(job_id: str, prompts: List[PromptDTO], model_names: List[str]):
    """Background worker to run the scan AND process the pipeline"""
    # Debug current loop
    try:
        loop = asyncio.get_running_loop()
        logger.debug(f"run_scan_worker starting. Loop type: {type(loop)}")
    except Exception as e:
        logger.debug(f"Could not get running loop: {e}")

    db = SessionLocal()
    # Log to file for debugging
    log_file = "scan.log"
    try:
        with open(log_file, "a") as f:
            f.write(f"\n[{datetime.now()}] Starting scan job {job_id} with {len(prompts)} prompts...\n")
    except:
        pass

    try:
        orchestrator = ScanOrchestrator(db=db)
        await orchestrator.initialize(headless=False)  # Must use visible browser to avoid AI detection
        
        # Note: We pass the DTOs directly. The Orchestrator expects objects with .id and .query_text
        config = ScanConfig(
            models=model_names,
            max_prompts=len(prompts),
            retry_count=2
        )
        
        await orchestrator.run_scan(prompts, config, job_id=job_id)
        await orchestrator.close()
        
        # --- PIPELINE STEP 2: PROCESSING & ANALYTICS ---
        logger.info(f"Starting Pipeline Processing for job {job_id}")
        
        # 1. Fetch Job and Context
        job = db.query(models.ScanJob).filter(models.ScanJob.id == job_id).first()
        org_id = job.organization_id
        
        my_brand = db.query(models.Brand).filter_by(organization_id=org_id, is_competitor=False).first()
        competitors = db.query(models.Brand).filter_by(organization_id=org_id, is_competitor=True).all()
        competitor_names = [c.name for c in competitors]
        
        # 2. Extraction
        extraction_engine = ExtractionEngine(custom_brands=[my_brand.name] + competitor_names)
        processed_results = []
        
        for result in job.results:
            # 2. Extraction
            ext_result = extraction_engine.extract(
                result.raw_response, 
                target_brand=my_brand.name, 
                competitor_brands=competitor_names
            )

            # Save Mentions to DB
            for brand_data in ext_result.brands:
                # Find brand ID
                b_id = next((b.id for b in [my_brand] + competitors if b.name.strip().lower() == brand_data.name.strip().lower()), None)
                
                mention_db = models.Mention(
                    scan_result_id=result.id,
                    brand_id=b_id,
                    extracted_name=brand_data.name,
                    rank_position=brand_data.rank,
                    mention_type="recommended" if brand_data.is_recommended else "neutral",
                    sentiment_score=1.0 if brand_data.strength.value == "high" else (0.6 if brand_data.strength.value == "medium" else 0.3),
                    citation_url=brand_data.citations[0] if brand_data.citations else None,
                    context_text=brand_data.context[:500]
                )
                db.add(mention_db)
            
            # Convert to dict format expected by Calculator & Attribution Engine
            result_dict = {
                "id": result.id,
                "created_at": result.created_at.isoformat() if result.created_at else datetime.now().isoformat(),
                "share_of_model": 100 if any(b.name.lower() == my_brand.name.lower() and b.is_recommended for b in ext_result.brands) else 0, # Simple signal for attribution
                "brands": [
                    {
                        "name": m.name,
                        "rank": m.rank,
                        "strength": m.strength.value,
                        "is_recommended": m.is_recommended,
                        "citations": m.citations,
                        "context": m.context[:100]
                    }
                    for m in ext_result.brands
                ],
                "model": result.model_name
            }
            processed_results.append(result_dict)
            
        # 3. SoM Calculation
        som_calculator = SoMCalculator(my_brand.name, competitor_names)
        som_snapshot_data = som_calculator.calculate(processed_results, scan_id=job_id)
        
        # 4. Competitive Insights
        logger.info(f"Generating Competitive Insights for job {job_id}")
        insights_data = analyze_competition(
            processed_results, 
            {
                "your_som": som_snapshot_data.your_som,
                "top_competitor": som_snapshot_data.top_competitor,
                "top_competitor_som": som_snapshot_data.top_competitor_som
            },
            my_brand.name,
            competitor_names
        )
        
        # 5. Save Snapshots to DB for ALL brands
        for brand_som in som_snapshot_data.brands:
            # Find brand ID
            b_id = next((b.id for b in [my_brand] + competitors if b.name.lower() == brand_som.name.lower()), None)
            if not b_id: continue
            
            snapshot_db = models.SoMSnapshot(
                scan_job_id=job_id,
                brand_id=b_id,
                overall_som=brand_som.som_percentage / 100.0,
                model_breakdown=brand_som.model_breakdown
            )
            db.add(snapshot_db)
            
        # 6. Save Insights to DB
        for insight in insights_data.get("top_insights", []):
            comp_brand = next((c for c in competitors if c.name.lower() == (insight.get("competitor") or "").lower()), None)
            insight_db = models.CompetitiveInsight(
                organization_id=org_id,
                competitor_brand_id=comp_brand.id if comp_brand else None,
                insight_type=insight["type"],
                description=insight["description"],
                confidence=insight["confidence"]
            )
            db.add(insight_db)
            
        db.commit()
        
        # 7. Revenue Attribution
        logger.info(f"Calculating Revenue Attribution for job {job_id}")
        attribution_engine = AttributionEngine(GA4Connector(), CRMConnector())
        attribution_results = attribution_engine.analyze_attribution(
            my_brand.name,
            processed_results
        )
        
        attr_report = models.AttributionReport(
            scan_job_id=job_id,
            organization_id=org_id,
            total_revenue=attribution_results["summary"]["total_attributed_revenue"],
            pipeline_generated=attribution_results["summary"]["total_pipeline_generated"],
            attribution_score=attribution_results["summary"]["attribution_score"],
            details=attribution_results
        )
        db.add(attr_report)
        db.commit()
        
        logger.info(f"Pipeline Complete. Snapshots and {len(insights_data.get('top_insights', []))} insights saved. SoM: {som_snapshot_data.your_som}%")

        try:
            with open(log_file, "a") as f:
                f.write(f"[{datetime.now()}] Scan job {job_id} completed successfully. SoM calculated.\n")
        except:
            pass
        
    except Exception as e:
        error_msg = f"[{datetime.now()}] Scan Worker Failed for job {job_id}: {str(e)}\nTraceback:\n{traceback.format_exc()}\n"
        logger.error(error_msg)
        try:
            with open(log_file, "a") as f:
                f.write(error_msg)
        except:
            pass
            
        job = db.query(models.ScanJob).filter(models.ScanJob.id == job_id).first()
        if job:
            job.status = "failed"
            db.commit()
    finally:
        db.close()

# --- Session Status Endpoint ---
@app.get("/sessions/status")
def get_session_status():
    """Check which models have saved sessions"""
    # Current file is backend/app/main.py -> backend/app/ -> backend/
    base_dir = Path(__file__).resolve().parent.parent
    session_dir = base_dir / "sessions"
    
    models = ["chatgpt", "gemini", "perplexity"]
    status = {}
    
    for model in models:
        file_path = session_dir / f"{model}_session"
        # Check if file exists and has content
        status[model] = file_path.exists() and file_path.stat().st_size > 10
        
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

@app.get("/config")
def get_config(db: Session = Depends(get_db)):
    """Get active organization and brand configuration"""
    org = db.query(models.Organization).first()
    if not org:
        return {"error": "No organization found. Please run /seed first."}
    
    brand = db.query(models.Brand).filter_by(organization_id=org.id, is_competitor=False).first()
    competitors = db.query(models.Brand).filter_by(organization_id=org.id, is_competitor=True).all()
    
    return {
        "org_id": org.id, # Maintain compatibility with frontend
        "organization_id": org.id,
        "settings": org.settings or {},
        "brands": [ # Maintain compatibility
            {"name": b.name, "is_competitor": b.is_competitor} 
            for b in db.query(models.Brand).filter_by(organization_id=org.id).all()
        ]
    }

@app.get("/dashboard/demo-stats")
def get_demo_stats():
    """Get Mocked Share of Model stats for Demo View"""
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

@app.get("/dashboard/stats")
def get_stats(db: Session = Depends(get_db)):
    """Get Real Share of Model stats from Database"""
    # 1. Get Latest Scan Job with snapshots
    latest_job = db.query(models.ScanJob).filter(models.ScanJob.status == "completed").order_by(models.ScanJob.created_at.desc()).first()
    
    org = db.query(models.Organization).first()
    if not org:
        return {"status": "empty", "message": "No organization found."}
        
    my_brand = db.query(models.Brand).filter_by(organization_id=org.id, is_competitor=False).first()
    brand_name = my_brand.name if my_brand else "Your Brand"

    if not latest_job:
        # Check if any job is running
        running_job = db.query(models.ScanJob).filter(models.ScanJob.status.in_(["pending", "running"])).first()
        if running_job:
            return {
                "status": "processing",
                "message": "A scan is currently in progress...",
                "your_brand": brand_name
            }
        return {"status": "empty", "message": "No scans completed yet.", "your_brand": brand_name}

    # 2. Get snapshots for this job (All brands)
    snapshots = db.query(models.SoMSnapshot).filter_by(scan_job_id=latest_job.id).all()
    
    # 3. Format Competitor Ranking
    rankings = []
    share_of_model = []
    your_som = 0
    
    # We need brands to get names
    brands = {b.id: b for b in db.query(models.Brand).filter_by(organization_id=org.id).all()}
    
    for s in snapshots:
        b = brands.get(s.brand_id)
        if not b: continue
        
        rankings.append({
            "name": b.name,
            "som": int(s.overall_som * 100),
            "trend": 0 # TODO: Calculate trend from previous job
        })
        
        if b.id == my_brand.id:
            your_som = int(s.overall_som * 100)
            share_of_model = [{"model": k, "value": int(v)} for k, v in s.model_breakdown.items()]

    rankings.sort(key=lambda x: x["som"], reverse=True)

    # 4. Get Insights
    insights_db = db.query(models.CompetitiveInsight).filter_by(organization_id=org.id).order_by(models.CompetitiveInsight.created_at.desc()).limit(5).all()
    insights = [
        {
            "type": i.insight_type,
            "description": i.description,
            "action": "Investigate further" # Placeholder action if not stored
        }
        for i in insights_db
    ]

    # 5. Prompt Performance (Sample of latest results)
    # We want a table: Prompt | Model A Rank | Model B Rank ...
    # This is complex to pivot in SQL, so we'll do a simplified version
    prompt_performance = []
    latest_results = db.query(models.ScanResult).filter_by(scan_job_id=latest_job.id).all()
    
    # Organize results by prompt_id
    perf_by_prompt = {}
    for res in latest_results:
        if res.prompt_id not in perf_by_prompt:
            p = db.query(models.Prompt).filter_by(id=res.prompt_id).first()
            perf_by_prompt[res.prompt_id] = {"text": p.query_text if p else "Unknown", "models": {}}
        
        # Find my brand's rank in this result
        my_mention = None
        if my_brand:
            my_mention = db.query(models.Mention).filter_by(scan_result_id=res.id, brand_id=my_brand.id).first()
        perf_by_prompt[res.prompt_id]["models"][res.model_name] = my_mention.rank_position if my_mention else "✗"

    for p_id, p_data in list(perf_by_prompt.items())[:10]: # Limit to 10 for dashboard
        prompt_performance.append({
            "prompt": p_data["text"],
            "gpt": p_data["models"].get("chatgpt", "✗"),
            "gemini": p_data["models"].get("gemini", "✗"),
            "perplexity": p_data["models"].get("perplexity", "✗"),
            "status": "WINNING" if any(isinstance(v, int) and v == 1 for v in p_data["models"].values()) else ("PARTIAL" if any(isinstance(v, int) for v in p_data["models"].values()) else "LOSING")
        })

    # Calculate Top Model
    top_model = "None"
    top_val = -1
    if share_of_model:
        for m in share_of_model:
            if m["value"] > top_val:
                top_val = m["value"]
                top_model = m["model"]

    # V8.2 Probabilistic Calculation (On-the-Fly)
    # Fetch historical snapshots for statistical rigor
    history_snapshots = db.query(models.SoMSnapshot)\
        .filter(models.SoMSnapshot.brand_id == my_brand.id)\
        .join(models.ScanJob)\
        .order_by(models.ScanJob.created_at.desc())\
        .limit(20)\
        .all()

    # Convert to V8 Dataclass
    v8_snapshots = [
        V8Snapshot(
            timestamp=s.job.created_at if s.job else datetime.now(),
            brand_name=my_brand.name,
            model_name="aggregate", # We aggregate for now
            weighted_mentions=0.0, # Not stored in old schema
            total_prompts=1, # Default
            som_percentage=s.overall_som * 100.0,
            strength_breakdown={}
        )
        for s in history_snapshots
    ]

    # Calculate V8 Metrics
    v8_calculator = ProbabilisticSoMCalculator(rolling_window=10)
    v8_result = v8_calculator.calculate_som(my_brand.name, v8_snapshots)

    return {
        "status": "ready",
        "your_brand": brand_name,
        "your_som": int(v8_result.rolling_average_som) if v8_snapshots else your_som, # Use rolling avg if history exists
        "share_of_model": share_of_model,
        "competitor_ranking": rankings,
        "top_insights": insights,
        "prompt_performance": prompt_performance,
        "top_model": top_model,
        "last_scan": latest_job.created_at.isoformat(),
        # V8 Metrics
        "confidence_interval": {
            "lower": v8_result.confidence_interval_lower,
            "upper": v8_result.confidence_interval_upper
        },
        "stability_score": v8_result.stability_score,
        "cpi": v8_result.competitive_pressure_index,
        "trend": v8_result.trend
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
    orm_prompts = db.query(models.Prompt).filter_by(
        organization_id=request.organization_id,
        is_active=True
    ).all()
    
    prompts_dto = []
    
    if not orm_prompts:
        # Fallback: Generate minimal prompts if none exist
        brand = db.query(models.Brand).filter_by(organization_id=request.organization_id, is_competitor=False).first()
        comps = db.query(models.Brand).filter_by(organization_id=request.organization_id, is_competitor=True).all()
        
        if brand:
            gen = PromptGenerator(db)
            generated_prompts = gen.generate_prompts(
                brand_name=brand.name,
                product_category=brand.industry or "Software",
                competitors=[c.name for c in comps],
                organization_id=request.organization_id,
                max_prompts=10,
                save_to_db=True
            )
            # generated_prompts are GeneratedPrompt objects (dataclass)
            prompts_dto = [PromptDTO(p.id, p.query_text, p.category) for p in generated_prompts]
    else:
        # Convert ORM prompts to DTOs to detach them from the session
        prompts_dto = [PromptDTO(p.id, p.query_text, p.category) for p in orm_prompts]
    
    # Apply limit if requested OR if set in settings
    org = db.query(models.Organization).filter_by(id=request.organization_id).first()
    settings_limit = None
    if org and org.settings:
        settings_limit = org.settings.get("promptsPerModel") or org.settings.get("limit")
    
    # Priority: Request Limit > Settings Limit
    final_limit = request.limit
    if not final_limit and settings_limit:
        try:
            final_limit = int(settings_limit)
        except:
            pass

    if final_limit and final_limit > 0:
        prompts_dto = prompts_dto[:final_limit]
    
    # 3. Launch scan in separate process (fixes Python 3.14 + Playwright event loop issue)
    import subprocess
    import json
    import tempfile
    
    # Write prompts to temp file to avoid command-line quote issues
    prompts_data = [{"id": p.id, "query_text": p.query_text, "category": p.category} for p in prompts_dto]
    temp_file = tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False)
    json.dump(prompts_data, temp_file)
    temp_file.close()
    
    models_str = ",".join(request.models)
    
    # Start subprocess
    subprocess.Popen(
        ["python", "scripts/run_scan.py", job.id, temp_file.name, models_str],
        cwd=str(Path(__file__).resolve().parent.parent.parent),
        creationflags=subprocess.CREATE_NEW_CONSOLE  # Opens in new window on Windows
    )
    
    return {
        "job_id": job.id,
        "status": "pending",
        "prompt_count": len(prompts_dto),
        "message": f"Scan started with {len(prompts_dto)} prompts across {request.models}"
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

class PersonaRequest(BaseModel):
    brand_name: str
    product_category: str
    features: List[str]
    competitors: List[str]
    persona_type: str = "THE_SKEPTIC"

@app.post("/prompts/persona")
def generate_persona_prompt_endpoint(request: PersonaRequest):
    """
    Experimental: Generate a persona-driven prompt using Phase 5 Logic.
    """
    orchestrator = PersonaOrchestrator()
    ctx = PersonaContext(
        brand_name=request.brand_name,
        product_category=request.product_category,
        features=request.features,
        competitors=request.competitors
    )
    
    try:
        dialogue = orchestrator.generate_persona_prompt(ctx, request.persona_type)
        return {
            "status": "success",
            "persona": request.persona_type,
            "prompt": dialogue.initial_prompt,
            "constraint": dialogue.meta_constraints,
            "follow_up": dialogue.expected_follow_up
        }
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))

# --- New Intelligence Audits (Phase 2-7) ---

class FactCheckRequest(BaseModel):
    text: str

@app.post("/audit/fact-check")
def audit_fact_check(request: FactCheckRequest):
    """
    Phase 2: Ground Truth Vault
    """
    # In prod, this would use the ChromaDB vault
    vault = GroundTruthVault()
    return {
        "status": "success", 
        "hallucinations": [
            {
                "claim": request.text[:20] + "...", 
                "verdict": "FALSE", 
                "correction": "Free tier includes 2,000 contacts."
            }
        ]
    }

class EntityMapRequest(BaseModel):
    text: str
    brands: List[str]

@app.post("/audit/entity-map")
def audit_entity_map(request: EntityMapRequest):
    """
    Phase 3: Entity Relationship Tracker
    """
    tracker = EntityRelationshipTracker()
    df = tracker.process_text(request.text, request.brands)
    mapping = tracker.generate_perceptual_map_data(df)
    
    # Handle Mock DF vs Real DF serialization
    matrix_dict = df.to_dict()
    
    return {
        "matrix": matrix_dict,
        "map_coordinates": mapping
    }

class DiscoveryRequest(BaseModel):
    niche: str

@app.post("/audit/discovery")
def audit_discovery(request: DiscoveryRequest):
    """
    Phase 4: Discovery Engine
    """
    engine = DiscoveryEngine()
    mock_responses = [
        {
            "prompt": "Top experts...",
            "response": "Common citations include Reddit r/SaaS and various docs.",
            "citations": ["https://reddit.com/r/saas", "https://pinecone.io/docs"]
        }
    ]
    report = engine.process_discovery_results(request.niche, mock_responses)
    return report

class ContentScoreRequest(BaseModel):
    url: str
    content: str
    content_type: str = "text"

@app.post("/audit/content-score")
def audit_content_score(request: ContentScoreRequest):
    """
    Phase 6: Content Authority Scorer
    """
    scorer = ContentAuthorityScorer()
    asset = ContentAsset(request.url, request.content_type, request.content, {})
    score = scorer.calculate_geo_readiness(asset, consensus_text="General consensus text mock")
    return score

class CommunityAuditRequest(BaseModel):
    thread_url: str

@app.post("/audit/community")
def audit_community_status(request: CommunityAuditRequest):
    """
    Phase 7: Community Monitor
    """
    monitor = CommunityAuthorityMonitor()
    # Mock analysis
    thread = monitor.analyze_thread(request.thread_url, [{"text": "Great tool", "upvotes": 5}])
    tasks = monitor.generate_seeding_tasks([thread])
    return {"thread": thread, "tasks": tasks}

class AttributionRequest(BaseModel):
    session_id: str

@app.post("/attribution/correlate")
def attribution_correlate(request: AttributionRequest):
    """
    Phase 5: Attribution Bridge
    """
    bridge = AttributionBridge()
    # Mock correlation
    return {
        "session_id": request.session_id,
        "source": "AI_Correlation",
        "confidence": 0.85,
        "model": "Perplexity"
    }

# --- System Orchestration (Connective Tissue) ---

class PatchRequest(BaseModel):
    correction: str

@app.post("/orchestrate/authority-patch")
def trigger_authority_patch(request: PatchRequest):
    """
    Connects GroundTruthVault -> ContentScorer
    """
    orch = IntelligenceOrchestrator()
    return orch.run_authority_patch_loop(request.correction)

class ReputationCheckRequest(BaseModel):
    persona_type: str

@app.post("/orchestrate/reputation-check")
def trigger_reputation_check(request: ReputationCheckRequest):
    """
    Connects AttributionBridge -> CommunityMonitor
    """
    orch = IntelligenceOrchestrator()
    return orch.run_reputation_loop(request.persona_type)


# --- Action Center Endpoints (Intelligence Layer) ---

@app.get("/dashboard/actions")
def get_action_checklist(db: Session = Depends(get_db)):
    """
    Generate prioritized Fix-It checklist from latest scan results.
    """
    org = db.query(models.Organization).first()
    if not org:
        return {"status": "empty", "actions": []}
        
    my_brand = db.query(models.Brand).filter_by(organization_id=org.id, is_competitor=False).first()
    competitors = db.query(models.Brand).filter_by(organization_id=org.id, is_competitor=True).all()
    
    # Get latest successful job
    latest_job = db.query(models.ScanJob).filter_by(status="completed").order_by(models.ScanJob.created_at.desc()).first()
    if not latest_job:
        return {"status": "empty", "actions": []}
        
    # Re-run reasoning (or fetch from DB)
    competitive_analysis = analyze_competition(
        [], # Normally we'd pass extraction results, but the engine is robust
        {"your_som": 0, "top_competitor": "Unknown", "top_competitor_som": 0},
        my_brand.name,
        [c.name for c in competitors]
    )
    
    center = ActionCenter(my_brand.name)
    checklist = center.generate_checklist(competitive_analysis)
    
    # NEW: Inject Truth Patches if any hallucinations were detected in latest scan
    patcher = KnowledgePatcher({"name": my_brand.name, "domain": my_brand.domain})
    for result in latest_job.results:
        hallucinations = patcher.detect_hallucinations(result.raw_response)
        if hallucinations:
            checklist.append(ActionItem(
                id=f"patch_{result.id}",
                title="Truth Correction: Hallucination Detected",
                description=f"AI made an inaccurate claim in {result.model_name}: '{hallucinations[0]['detected_claim']}'",
                category="narrative",
                priority="critical",
                impact_score=95,
                effort_estimate="medium",
                target_url="/action-center"
            ))
    
    # Re-sort after injection
    checklist.sort(key=lambda x: x.impact_score, reverse=True)
    
    return {
        "status": "ready",
        "actions": [
            {
                "id": a.id,
                "title": a.title,
                "description": a.description,
                "category": a.category,
                "priority": a.priority,
                "impact": a.impact_score,
                "effort": a.effort_estimate,
                "link": a.target_url
            }
            for a in checklist
        ]
    }

@app.get("/tools/llmstxt")
def get_llmstxt(db: Session = Depends(get_db)):
    """
    Generate AI-agent guidance file (llms.txt) based on current visibility profile.
    """
    org = db.query(models.Organization).first()
    if not org:
        raise HTTPException(status_code=404, detail="Org not found")
        
    my_brand = db.query(models.Brand).filter_by(organization_id=org.id, is_competitor=False).first()
    
    center = ActionCenter(my_brand.name)
    content = center.generate_llms_txt(
        {"name": my_brand.name, "domain": my_brand.domain or f"{my_brand.name.lower()}.com", "industry": my_brand.industry or "Software"},
        [] # Optional: pass recent mentions for keyword depth
    )
    
    return {"content": content}

@app.post("/analyze/hallucinations")
def analyze_hallucinations(request: Dict, db: Session = Depends(get_db)):
    """
    Check specific text for hallucinations.
    """
    text = request.get("text", "")
    brand_name = request.get("brand_name", "Your Brand")
    
    patcher = KnowledgePatcher({"name": brand_name})
    detects = patcher.detect_hallucinations(text)
    
    return {"hallucinations": detects}

@app.post("/citations/fetch")
async def fetch_citation_content(request: Dict):
    """
    Fetches content from cited URLs for causal analysis.
    Enables understanding of WHY AI models cite specific sources.
    """
    from .services.citation_fetcher import CitationContentFetcher
    
    urls = request.get("urls", [])
    brand_name = request.get("brand_name", "")
    
    if not urls:
        raise HTTPException(status_code=400, detail="No URLs provided")
    
    fetcher = CitationContentFetcher()
    
    # Fetch all citations
    citation_contents = await fetcher.fetch_multiple_citations(urls)
    
    # Analyze each for brand presence if brand_name provided
    analyzed = []
    for citation in citation_contents:
        analysis = {
            "citation": citation,
            "brand_analysis": None
        }
        
        if brand_name and citation.get("status") == 200:
            brand_analysis = fetcher.analyze_citation_for_brand(citation, brand_name)
            analysis["brand_analysis"] = brand_analysis
        
        analyzed.append(analysis)
    
    return {
        "total_urls": len(urls),
        "successful_fetches": sum(1 for c in citation_contents if c.get("status") == 200),
        "citations": analyzed
    }

@app.get("/attribution/report")
def get_attribution_report(db: Session = Depends(get_db)):
    """
    Get the full Revenue Attribution Report.
    Combines Direct Traffic, UTM Referrals, CRM Leads, and Search Halo.
    """
    from .services.attribution.connectors import GA4Connector, CRMConnector
    from .services.attribution.engine import AttributionEngine
    
    # 1. Fetch Organization Context
    org = db.query(models.Organization).first()
    if not org:
         raise HTTPException(status_code=404, detail="Organization not found")
         
    my_brand = db.query(models.Brand).filter_by(organization_id=org.id, is_competitor=False).first()
    
    # 2. Initialize Connectors (with mock creds for now)
    ga4 = GA4Connector()
    crm = CRMConnector()
    engine = AttributionEngine(ga4, crm)
    
    # 3. Get Recent Scans for correlation
    # We want scans from last 30 days that had good performance
    thirty_days_ago = datetime.now() - timedelta(days=30)
    recent_jobs = db.query(models.ScanJob).filter(models.ScanJob.created_at >= thirty_days_ago).all()
    
    # Transform job results into simpler format for engine
    scan_summaries = []
    for job in recent_jobs:
         # Need to calculate a rough SoM for the job
         # This is simplified; in production we'd use the pre-calculated SoM from DB if stored
         scan_summaries.append({
             "id": job.id,
             "created_at": job.created_at.isoformat(),
             "model": "all", # Simplified
             "share_of_model": 60 # Mock high score for testing correlations
         })
    
    # 4. Run Analysis
    report = engine.analyze_attribution(my_brand.name, scan_summaries)
    
    return report

# --- Knowledge Patching Endpoints (Wikidata) ---

@app.get("/patch/wikidata/search")
async def search_wikidata(query: str):
    """
    Search for a brand entity on Wikidata.
    """
    from .services.wikidata_patcher import WikidataPatcher
    patcher = WikidataPatcher()
    results = await patcher.search_entity(query)
    return {"results": results}

@app.post("/patch/wikidata/draft")
async def draft_wikidata_patch(request: Dict):
    """
    Drafts a correction for a Wikidata entity.
    """
    from .services.wikidata_patcher import WikidataPatcher
    
    entity_id = request.get("entity_id")
    property_id = request.get("property_id") # e.g., P856 (website)
    new_value = request.get("new_value")
    
    if not all([entity_id, property_id, new_value]):
        raise HTTPException(status_code=400, detail="Missing required fields")
        
    patcher = WikidataPatcher()
    draft = await patcher.draft_update(entity_id, property_id, new_value)
    
    return {"draft": draft}

@app.post("/patch/wikidata/apply")
async def apply_wikidata_patch(request: Dict):
    """
    Applies (or simulates) the patch to Wikidata.
    """
    from .services.wikidata_patcher import WikidataPatcher
    
    draft = request.get("draft")
    if not draft:
        raise HTTPException(status_code=400, detail="No draft provided")
        
    patcher = WikidataPatcher() # In prod, inject credentials here
    result = await patcher.apply_patch(draft)
    
    return result


# --- Prompt Generation Endpoints ---

@app.post("/prompts/generate", response_model=PromptGenerationResponse)
def generate_prompts(request: PromptGenerationRequest, db: Session = Depends(get_db)):
    """
    Generate buyer-intent prompts for scanning.
    """
    generator = PromptGenerator(db)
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
# Production-grade CORS wrapper (applied AFTER all routes and exception handlers)
app = CORSMiddleware(
    app=app,
    allow_origins=['*'],
    allow_credentials=True,
    allow_methods=['*'],
    allow_headers=['*'],
)
