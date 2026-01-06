
import sqlite3
import os
from pathlib import Path

for path in Path("d:/seobodyguard").rglob("modelscope.db"):
    print(f"\nChecking: {path}")
    try:
        conn = sqlite3.connect(path)
        cursor = conn.cursor()
        cursor.execute("PRAGMA table_info(scan_jobs)")
        cols = [c[1] for c in cursor.fetchall()]
        print(f"Columns: {cols}")
        if "completed_at" not in cols:
            print("Adding column...")
            cursor.execute("ALTER TABLE scan_jobs ADD COLUMN completed_at DATETIME;")
            conn.commit()
            print("Success.")
        conn.close()
    except Exception as e:
        print(f"Error: {e}")
