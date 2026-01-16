from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import sys
import os

# Add parent directory to path
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from backend.app.models import ScanJob, ScanResult, Mention, Brand, ScanExecution
from backend.app.database import SQLALCHEMY_DATABASE_URL

engine = create_engine(SQLALCHEMY_DATABASE_URL)
SessionLocal = sessionmaker(bind=engine)
db = SessionLocal()

# Get latest job
latest_job = db.query(ScanJob).order_by(ScanJob.created_at.desc()).first()
print(f"Latest Job ID: {latest_job.id}")
print(f"Status: {latest_job.status}")
print(f"Created At: {latest_job.created_at}")

# Check Executions
executions = db.query(ScanExecution).filter_by(scan_job_id=latest_job.id).all()
print(f"\nTotal Executions Attempted: {len(executions)}")
for ex in executions:
    if ex.model_name != "gemini":
        print(f" - Model: {ex.model_name}, Status: {ex.status}, Error: {ex.error_message}")

print("\n(Note: Gemini executions hidden for brevity unless failed)")
