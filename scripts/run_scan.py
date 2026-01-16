"""
Standalone scan runner - runs in a separate process to avoid event loop issues
"""
import asyncio
import sys
import json
import traceback
from pathlib import Path
from datetime import datetime

# Log errors to file
ERROR_LOG = Path(__file__).parent.parent / "scan_error.log"

# Force ProactorEventLoop on Windows BEFORE any async imports
if sys.platform == 'win32':
    asyncio.set_event_loop_policy(asyncio.WindowsProactorEventLoopPolicy())

# Filter warnings
import warnings
warnings.filterwarnings("ignore", category=DeprecationWarning)

# Add project root
project_root = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(project_root))

try:
    print("[SCAN] Initializing...")
    from backend.app.automation.scan_orchestrator import ScanOrchestrator, ScanConfig
    from backend.app.automation.session_manager import SessionManager
    from backend.app.database import SessionLocal
    from backend.app import models
    print("[SCAN] Imports successful")
except Exception as e:
    print(f"\n[CRITICAL ERROR] Failed to import modules:\n{e}")
    import traceback
    traceback.print_exc()
    print("\nPress Enter to close this window...")
    input()
    sys.exit(1)

class PromptDTO:
    def __init__(self, id: str, query_text: str, category: str = None):
        self.id = id
        self.query_text = query_text
        self.category = category

async def run_scan(job_id: str, prompts_json: str, model_names: list):
    """Execute scan with proper event loop"""
    db = SessionLocal()
    
    try:
        # Parse prompts from file (utf-8-sig handles BOM)
        with open(prompts_json, 'r', encoding='utf-8-sig') as f:
            prompts_data = json.load(f)
        prompts = [PromptDTO(p['id'], p['query_text'], p.get('category')) for p in prompts_data]
        
        print(f"[SCAN] Starting job {job_id} with {len(prompts)} prompts")
        print(f"[SCAN] Models to scan: {model_names}")
        
        orchestrator = ScanOrchestrator(db=db)
        await orchestrator.initialize(headless=False)
        
        # Check session status
        from backend.app.automation.session_manager import SESSION_DIR
        print(f"[SCAN] Session directory: {SESSION_DIR}")
        print(f"[SCAN] Session files exist:")
        for model in model_names:
            session_file = SESSION_DIR / f"{model}_session"
            exists = session_file.exists()
            size = session_file.stat().st_size if exists else 0
            print(f"  - {model}: {'OK' if exists else 'MISSING'} ({size} bytes)")
        
        # Verify sessions are loaded
        session_status = await orchestrator.verify_sessions(model_names)
        print(f"[SCAN] Session login status:")
        for model, status in session_status.items():
            print(f"  - {model}: {'LOGGED IN' if status else 'NOT LOGGED IN'}")
        
        config = ScanConfig(
            models=model_names,
            max_prompts=len(prompts),
            retry_count=2
        )
        
        await orchestrator.run_scan(prompts, config, job_id=job_id)
        await orchestrator.close()
        
        print(f"[SCAN] Scan complete, running pipeline processing...")
        
        # --- PIPELINE: PROCESSING & ANALYTICS ---
        from backend.app.services.extraction_engine import ExtractionEngine
        from backend.app.services.som_calculator import SoMCalculator
        from backend.app.services.competitive_reasoning import analyze_competition
        from backend.app.services.attribution.engine import AttributionEngine
        from backend.app.services.attribution.connectors import GA4Connector, CRMConnector
        from datetime import datetime
        
        job = db.query(models.ScanJob).filter(models.ScanJob.id == job_id).first()
        org_id = job.organization_id
        
        my_brand = db.query(models.Brand).filter_by(organization_id=org_id, is_competitor=False).first()
        competitors = db.query(models.Brand).filter_by(organization_id=org_id, is_competitor=True).all()
        competitor_names = [c.name for c in competitors]
        
        # Extraction
        extraction_engine = ExtractionEngine(custom_brands=[my_brand.name] + competitor_names)
        processed_results = []
        
        for result in job.results:
            ext_result = extraction_engine.extract(
                result.raw_response, 
                target_brand=my_brand.name, 
                competitor_brands=competitor_names
            )
            
            # Save Mentions
            for brand_data in ext_result.brands:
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
            
            result_dict = {
                "id": result.id,
                "created_at": result.created_at.isoformat() if result.created_at else datetime.now().isoformat(),
                "share_of_model": 100 if any(b.name.lower() == my_brand.name.lower() and b.is_recommended for b in ext_result.brands) else 0,
                "brands": [{"name": m.name, "rank": m.rank, "strength": m.strength.value, "is_recommended": m.is_recommended, "citations": m.citations, "context": m.context[:100]} for m in ext_result.brands],
                "model": result.model_name
            }
            processed_results.append(result_dict)
        
        # SoM Calculation
        som_calculator = SoMCalculator(my_brand.name, competitor_names)
        som_snapshot_data = som_calculator.calculate(processed_results, scan_id=job_id)
        
        # Competitive Insights
        insights_data = analyze_competition(
            processed_results, 
            {"your_som": som_snapshot_data.your_som, "top_competitor": som_snapshot_data.top_competitor, "top_competitor_som": som_snapshot_data.top_competitor_som},
            my_brand.name,
            competitor_names
        )
        
        # Save Snapshots
        for brand_som in som_snapshot_data.brands:
            b_id = next((b.id for b in [my_brand] + competitors if b.name.lower() == brand_som.name.lower()), None)
            if not b_id: continue
            snapshot_db = models.SoMSnapshot(
                scan_job_id=job_id,
                brand_id=b_id,
                overall_som=brand_som.som_percentage / 100.0,
                model_breakdown=brand_som.model_breakdown
            )
            db.add(snapshot_db)
        
        # Save Insights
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
        
        # Attribution
        attribution_engine = AttributionEngine(GA4Connector(), CRMConnector())
        attribution_results = attribution_engine.analyze_attribution(my_brand.name, processed_results)
        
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
        
        print(f"[SCAN] Job {job_id} completed successfully. SoM: {som_snapshot_data.your_som}%")
        
    except Exception as e:
        error_msg = f"[{datetime.now()}] Job {job_id} failed: {e}\n{traceback.format_exc()}"
        print(f"[SCAN] Job {job_id} failed: {e}")
        traceback.print_exc()
        with open(ERROR_LOG, "a") as f:
            f.write(error_msg + "\n")
        job = db.query(models.ScanJob).filter(models.ScanJob.id == job_id).first()
        if job:
            job.status = "failed"
            db.commit()
        
        print("\n[ERROR] Scan failed. Press Enter to close...")
        input()
        raise
    finally:
        db.close()

if __name__ == "__main__":
    try:
        if len(sys.argv) < 4:
            print("Usage: python run_scan.py <job_id> <prompts_file.json> <model1,model2,...>")
            sys.exit(1)
        
        job_id = sys.argv[1]
        prompts_file = sys.argv[2]
        model_names = sys.argv[3].split(',')
        
        asyncio.run(run_scan(job_id, prompts_file, model_names))
        
    except Exception as e:
        print(f"\n[FATAL ERROR] {e}")
        import traceback
        traceback.print_exc()
        print("\nPress Enter to close window...")
        input()
        sys.exit(1)
