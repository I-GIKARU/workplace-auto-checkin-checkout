from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
import os
from dotenv import load_dotenv

load_dotenv()

# Use SQLite for development to avoid SSL connection issues
DATABASE_URL = "sqlite:///./awmp.db"

engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False}  # Only needed for SQLite
)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def init_db():
    """Initialize database with default geofence"""
    from models import Base, Geofence
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # Create default geofence if none exists
        if not db.query(Geofence).first():
            default_geofence = Geofence(
                name="Main Office",
                latitude=0.0,  # Replace with actual coordinates
                longitude=0.0,
                radius=100.0
            )
            db.add(default_geofence)
            db.commit()
    finally:
        db.close()
