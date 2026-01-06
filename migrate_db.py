
import sqlite3
import os

db_path = "backend/modelscope.db"
# If it's not in backend/, try root
if not os.path.exists(db_path):
    db_path = "modelscope.db"

print(f"Targeting DB: {db_path}")

try:
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()
    # Check if column exists
    cursor.execute("PRAGMA table_info(scan_jobs)")
    cols = [c[1] for c in cursor.fetchall()]
    if "completed_at" not in cols:
        print("Adding column completed_at to scan_jobs...")
        cursor.execute("ALTER TABLE scan_jobs ADD COLUMN completed_at DATETIME;")
        conn.commit()
        print("Column added successfully.")
    else:
        print("Column already exists.")
    conn.close()
except Exception as e:
    print(f"Error: {e}")
