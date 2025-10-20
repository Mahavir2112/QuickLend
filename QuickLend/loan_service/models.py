from sqlalchemy import Column, Integer, String, Float, Boolean
from pydantic import BaseModel
from database import Base

# ---------- SQLAlchemy Model ----------
class Loan(Base):
    __tablename__ = "loans"
    id = Column(Integer, primary_key=True, index=True)
    user_id = Column(Integer, index=True)
    loan_amount = Column(Float, nullable=False)
    months_employed = Column(Integer, nullable=False)
    loan_term = Column(Integer, nullable=False)
    debt = Column(Float, nullable=False)
    status = Column(String, default="pending")
    approved = Column(Boolean, default=False)
    emi = Column(Float, nullable=True)  # monthly EMI
    repayments_remaining = Column(Integer, nullable=True)
    loan_repaid = Column(String, default="no")  # "yes" or "no"

# ---------- Pydantic Schemas ----------
class LoanCreate(BaseModel):
    user_id: int
    loan_amount: float
    months_employed: int
    loan_term: int
    debt: float

class LoanResponse(BaseModel):
    id: int
    user_id: int
    loan_amount: float
    months_employed: int
    loan_term: int
    debt: float
    status: str
    approved: bool
    emi: float | None
    repayments_remaining: int | None
    loan_repaid: str

    class Config:
        orm_mode = True
