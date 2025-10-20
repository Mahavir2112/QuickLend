from sqlalchemy import Column, Integer, Float, String, Boolean
from database import UserBase, LoanBase

# ------------------ User ------------------
class User(UserBase):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    age = Column(Integer, nullable=True)
    income = Column(Integer, nullable=True)
    credit_score = Column(Integer, nullable=True)

# ------------------ Loan ------------------
class Loan(LoanBase):
    __tablename__ = "loans"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    loan_amount = Column(Float, nullable=False)
    months_employed = Column(Integer, nullable=False)
    loan_term = Column(Integer, nullable=False)
    debt = Column(Float, nullable=False)
    status = Column(String, default="pending")
    approved = Column(Boolean, default=False)
    emi = Column(Float, nullable=True)
    repayments_remaining = Column(Integer, nullable=True)
    loan_repaid = Column(String, default="no")
