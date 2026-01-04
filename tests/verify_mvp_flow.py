import sys
import os
import pytest
from unittest.mock import MagicMock, patch
from fastapi.testclient import TestClient

# Add project root to sys.path
sys.path.append(os.getcwd())
sys.path.append(os.path.join(os.getcwd(), "backend"))

from backend.app.main import app
from backend.app.database import SessionLocal
from backend.app import models

client = TestClient(app)

def test_mvp_flow():
    print("\n--- Starting MVP Flow Verification ---")
    
    # 1. Seed Data
    print("1. Seeding Data...")
    response = client.post("/seed")
    assert response.status_code == 200
    data = response.json()
    org_id = data.get("org_id") or client.get("/config").json()["org_id"]
    print(f"   Org ID: {org_id}")
    
    # 2. Generate Prompts (Ensure we have some)
    print("2. Generating Prompts...")
    prompt_req = {
        "brand_name": "HubSpot",
        "product_category": "CRM",
        "competitors": ["Salesforce"],
        "max_prompts": 5
    }
    # Note: The API endpoint logic currently queries the DB for org_id, 
    # and /seed ensures one exists.
    response = client.post("/prompts/generate", json=prompt_req)
    assert response.status_code == 200
    print(f"   Generated {response.json()['total_count']} prompts")

    # 3. Mock the Worker to avoid real Playwright
    # We patch 'backend.app.main.run_scan_worker' to simulate execution
    with patch("backend.app.main.run_scan_worker") as mock_worker:
        
        # 4. Start Scan
        print("3. Starting Scan...")
        scan_req = {
            "organization_id": org_id,
            "models": ["chatgpt"]
        }
        response = client.post("/scan/start", json=scan_req)
        assert response.status_code == 200
        scan_data = response.json()
        job_id = scan_data["job_id"]
        print(f"   Job Started: {job_id}")
        
        # Verify Background Task was called
        # Note: TestClient triggers background tasks. 
        # Since we mocked it, we check if mock was called.
        # Wait, TestClient runs tasks. The mock should be called.
        
        # 5. Check Initial Status
        print("4. Checking Status (Pending)...")
        response = client.get(f"/scan/{job_id}/status")
        assert response.status_code == 200
        status_data = response.json()
        print(f"   Status: {status_data['status']}")
        assert status_data['status'] == "pending"

        # 6. Simulate Worker Execution (Manually update DB)
        print("5. Simulating Worker Execution...")
        db = SessionLocal()
        job = db.query(models.ScanJob).filter(models.ScanJob.id == job_id).first()
        job.status = "completed"
        # Add a fake result
        result = models.ScanResult(
            scan_job_id=job.id,
            model_name="chatgpt",
            model_provider="openai",
            raw_response="HubSpot is the best CRM..."
        )
        db.add(result)
        db.commit()
        db.close()
        
        # 7. Check Final Status
        print("6. Checking Status (Completed)...")
        response = client.get(f"/scan/{job_id}/status")
        assert response.status_code == 200
        final_data = response.json()
        print(f"   Status: {final_data['status']}")
        print(f"   Results: {len(final_data['results'])}")
        assert final_data['status'] == "completed"
        assert len(final_data['results']) > 0

    print("\n--- Verification Successful ---")

if __name__ == "__main__":
    test_mvp_flow()
