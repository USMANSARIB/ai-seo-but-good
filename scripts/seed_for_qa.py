import requests

try:
    print("Seeding database...")
    r = requests.post("http://127.0.0.1:8000/seed")
    print(r.json())
    
    # Also need to ensure there is a SCAN. Seed only adds brands.
    # We need to trigger a 'fake' scan or rely on 'scans/recent' being empty initially.
    # The /seed endpoint in main.py only adds Organization and Brands.
    # It does NOT add ScanJobs.
    
    # I'll manually create a scan job via API for testing.
    print("Creating test scan...")
    # Step 1: Create Scan
    r_scan = requests.post("http://127.0.0.1:8000/scan/start", json={
        "organization_id": r.json().get("org_id", "default_id"), # Seed returns org_id if successful
        "models": ["gpt-4"]
    })
    job_data = r_scan.json()
    job_id = job_data.get("job_id")
    print(f"Job created: {job_id}")
    
    # Since worker is background, it might take time.
    # But wait, main.py /scan/start starts a background task run_scan_worker.
    # If backend is running, it should process it.
    
except Exception as e:
    print(f"Error: {e}")
