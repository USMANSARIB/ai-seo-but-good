import sqlite3

db_path = "modelscope.db" # The main level db
conn = sqlite3.connect(db_path)
conn.row_factory = sqlite3.Row
cursor = conn.cursor()

print("--- Organizations ---")
cursor.execute("SELECT * FROM organizations")
for row in cursor.fetchall():
    print(dict(row))

print("\n--- Brands ---")
cursor.execute("SELECT * FROM brands")
for row in cursor.fetchall():
    print(dict(row))

conn.close()
