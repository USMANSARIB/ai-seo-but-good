import sys
import os

# Add the current directory to sys.path so we can import app modules
sys.path.append(os.getcwd())

from backend.app.database import engine, Base
from backend.app.models import *  # Import all models to register them with Base

def init_db():
    print("Creating database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database initialized successfully!")
    
    # Optional: Verify tables
    from sqlalchemy import inspect
    inspector = inspect(engine)
    tables = inspector.get_table_names()
    print(f"Tables created: {tables}")

if __name__ == "__main__":
    init_db()
