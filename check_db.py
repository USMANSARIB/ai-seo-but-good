
import sqlite3
import os

db_path = "backend/modelscope.db"
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("--- Latest Scan Jobs ---")
cursor.execute("SELECT * FROM scan_jobs ORDER BY created_at DESC LIMIT 5")
jobs = cursor.fetchall()
for job in jobs:
    print(f"ID: {job['id']}, Status: {job['status']}, Created: {job['created_at']}")

print("\n--- Latest Scan Executions ---")
cursor.execute("SELECT * FROM scan_executions ORDER BY started_at DESC LIMIT 10")
execs = cursor.fetchall()
for e in execs:
    print(f"Job ID: {e['scan_job_id']}, Model: {e['model_name']}, Status: {e['status']}, Error: {e['error_message']}")

conn.close()
