import asyncio
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os

# Add path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.models import ScanJob, ScanResult
from backend.app.database import SQLALCHEMY_DATABASE_URL

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

# Get latest job
latest_job = db.query(ScanJob).order_by(ScanJob.created_at.desc()).first()
print(f"Latest Job ID: {latest_job.id}")
print(f"Status: {latest_job.status}")
print(f"Created At: {latest_job.created_at}")

# Get ALL results (not just executions) to see raw responses
results = db.query(ScanResult).filter_by(scan_job_id=latest_job.id).all()
print(f"\nTotal Results Stored: {len(results)}")

for r in results:
    preview = r.raw_response[:100] if r.raw_response else "[EMPTY]"
    length = len(r.raw_response) if r.raw_response else 0
    print(f"\n--- {r.model_name} ---")
    print(f"Length: {length} chars")
    print(f"Preview: {preview}...")
    
db.close()
