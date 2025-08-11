from sqlalchemy import create_engine
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker
import os

# SQLite database configuration
SQLALCHEMY_DATABASE_URL = "sqlite:///./contactcenter.db"

engine = create_engine(
    SQLALCHEMY_DATABASE_URL, 
    connect_args={"check_same_thread": False}
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

Base = declarative_base()

# Dependency to get database session
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

# Initialize database tables
def create_tables():
    """Create all database tables"""
    from orm_models import CustomerORM, InteractionORM, AgentORM, TranscriptSegmentORM, AIAssistanceLogORM, CustomerContextORM
    Base.metadata.create_all(bind=engine)