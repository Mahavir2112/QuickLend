from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# User DB
USER_DATABASE_URL = "postgresql://postgres:Mahavir%4021@localhost:5432/User_service_database"
user_engine = create_engine(USER_DATABASE_URL, echo=True)
UserSessionLocal = sessionmaker(autoflush=True, bind=user_engine)
UserBase = declarative_base()

def get_user_db():
    db = UserSessionLocal()
    try:
        yield db
    finally:
        db.close()

# Loan DB (points to Loan Service database)
LOAN_DATABASE_URL = "postgresql://postgres:Mahavir%4021@localhost:5432/Loan_service_database"
loan_engine = create_engine(LOAN_DATABASE_URL, echo=True)
LoanSessionLocal = sessionmaker(autoflush=True, bind=loan_engine)
LoanBase = declarative_base()

def get_loan_db():
    db = LoanSessionLocal()
    try:
        yield db
    finally:
        db.close()
