# database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# PostgreSQL connection URL
# Replace username, password, host, port, and dbname as needed
DATABASE_URL = "postgresql://postgres:Mahavir%4021@localhost:5432/User_service_database"

# Create SQLAlchemy engine
engine = create_engine(DATABASE_URL, echo=True)  # echo=True for SQL logging

# Create a configured "Session" class
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

# Base class for declarative models
Base = declarative_base()

# Dependency to use in FastAPI routes
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
