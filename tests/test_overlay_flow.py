import sys
import os
import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import datetime

# Add project root to path
sys.path.append(os.getcwd())

from backend.app.models import Base, Organization, Brand, ScanJob, ScanResult, Mention, CitationContent, OverlayAnalysis
from backend.app.services.overlay_engine import OverlayEngine

# Use in-memory DB for testing
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

@pytest.fixture
def db_session():
    Base.metadata.create_all(bind=engine)
    session = TestingSessionLocal()
    yield session
    session.close()
    Base.metadata.drop_all(bind=engine)

def test_overlay_engine_logic(db_session):
    # 1. Seed Data
    org = Organization(name="Test Org")
    db_session.add(org)
    db_session.commit()
    
    scan_job = ScanJob(organization_id=org.id, status="completed")
    db_session.add(scan_job)
    db_session.commit()
    
    scan_result = ScanResult(
        scan_job_id=scan_job.id,
        prompt_id="test_prompt",
        model_name="gpt-4",
        model_provider="openai",
        raw_response="Salesforce is #1. Hubspot is good too."
    )
    db_session.add(scan_result)
    db_session.commit()
    
    # Add Citations Content (Mocked)
    url1 = "https://salesforce.com/pricing"
    content1 = CitationContent(
        url=url1,
        domain="salesforce.com",
        text_content="Salesforce pricing starts at $25/user. Updated 2024. FAQ: How to buy?",
        html_content="<html><body><table>Price</table>FAQ Section</body></html>",
        fetched_at=datetime.datetime.now()
    )
    db_session.add(content1)
    
    # Add Mention linked to this citation
    mention = Mention(
        scan_result_id=scan_result.id,
        extracted_name="Salesforce",
        rank_position=1,
        mention_type="recommended",
        sentiment_score=0.9,
        citation_url=url1
    )
    db_session.add(mention)
    db_session.commit()
    
    # 2. Run Overlay Engine
    overlay_engine = OverlayEngine(db_session)
    results = overlay_engine.run_analysis(scan_result.id)
    
    # 3. Assertions
    assert len(results) >= 4 # IG, SB, IR, SF (Narrative might run too)
    
    # Check Information Gain
    ig_result = next((r for r in results if r["engine"] == "information_gain"), None)
    assert ig_result is not None
    assert ig_result["signals"]["numeric_facts"] > 0 # "$25" -> 25
    assert ig_result["signals"]["temporal_signals"] > 0 # "2024"
    
    # Check Structural Bias
    sb_result = next((r for r in results if r["engine"] == "structural_bias"), None)
    assert sb_result is not None
    assert "table" in sb_result["detected"]
    assert "faq" in sb_result["detected"]
    
    # Check Suggested Fixes
    sf_result = next((r for r in results if r["engine"] == "suggested_fixes"), None)
    assert sf_result is not None
    # With the mocked data having table/faq/numeric, suggestions might be minimal or specific.
    # IR might be HIGH (score > 4 with signals).
    # Let's see what suggestions we expect.
    # IG: numeric > 0, temporal > 0, procedural (HTML has table but not ol? Text has no step/1.)
    # Mock text: "Salesforce pricing starts at $25/user. Updated 2024. FAQ: How to buy?"
    # IG-3 procedural: "Step" or "1." not in text. HTML has table/faq but not <ol>.
    # So IG-3 is False. -> Suggest "Step-by-step guides"
    
    assert "Step-by-step guides (<ol>)" in sf_result["suggested_formats"]
    
    # Check DB persistence
    db_analyses = db_session.query(OverlayAnalysis).filter(OverlayAnalysis.scan_result_id == scan_result.id).all()
    assert len(db_analyses) >= 4
    assert db_analyses[0].classification == "explanatory_not_authoritative"
    
    print("Test Passed: Overlay Engine logic verified.")

if __name__ == "__main__":
    # Manually run the test function if executed as script
    try:
        session = TestingSessionLocal()
        Base.metadata.create_all(bind=engine)
        test_overlay_engine_logic(session)
    except Exception as e:
        print(f"Test Failed: {e}")
        import traceback
        traceback.print_exc()
