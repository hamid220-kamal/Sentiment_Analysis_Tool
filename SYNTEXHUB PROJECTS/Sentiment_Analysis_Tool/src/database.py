from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
from datetime import datetime
from pathlib import Path
from .config import PROJECT_ROOT

# Database configuration
DB_DIR = PROJECT_ROOT / "database"
DB_DIR.mkdir(parents=True, exist_ok=True)
DATABASE_URL = f"sqlite:///{DB_DIR / 'sentiment.db'}"

# Create engine
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()


class Prediction(Base):
    """Single text prediction record"""
    __tablename__ = "predictions"
    
    id = Column(Integer, primary_key=True, index=True)
    text = Column(Text, nullable=False)
    sentiment = Column(String(20), nullable=False)  # positive/negative
    confidence = Column(Float, nullable=False)
    intensity = Column(Integer, default=50)  # 0-100 scale
    keywords_positive = Column(String(500), default="")
    keywords_negative = Column(String(500), default="")
    timestamp = Column(DateTime, default=datetime.utcnow)


class BatchResult(Base):
    """Batch analysis result summary"""
    __tablename__ = "batch_results"
    
    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String(255), nullable=False)
    total_count = Column(Integer, nullable=False)
    positive_count = Column(Integer, nullable=False)
    negative_count = Column(Integer, nullable=False)
    avg_confidence = Column(Float, nullable=False)
    timestamp = Column(DateTime, default=datetime.utcnow)


# Create all tables
def init_db():
    """Initialize database tables"""
    Base.metadata.create_all(bind=engine)


def get_db():
    """Get database session"""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# Initialize on import
init_db()
