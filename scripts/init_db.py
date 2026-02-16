import sys
import os

# Add the parent directory to sys.path to allow importing from backend
# This assumes the script is run from the project root or scripts directory
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from backend.app.database import engine, Base
from backend.app import models  # Import models so they are registered with Base

def init_db():
    print(f"Initializing database using engine: {engine}")
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully!")

if __name__ == "__main__":
    init_db()
