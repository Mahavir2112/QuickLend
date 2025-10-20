from sqlalchemy import Column, Integer, Float, String, ForeignKey, DateTime
from database import Base
from datetime import datetime
from pydantic import BaseModel
from datetime import datetime


class Transaction(Base):
    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    loan_id = Column(Integer, index=True)  # link to Loan Service
    amount = Column(Float, nullable=False)
    type = Column(String, nullable=False)  # "disbursement" or "repayment"
    date = Column(DateTime, default=datetime.utcnow)
    status = Column(String, default="success")  # "success" or "failed"


class TransactionCreate(BaseModel):
    loan_id: int
    amount: float
    type: str  # "disbursement" or "repayment"


class TransactionResponse(BaseModel):
    id: int
    loan_id: int
    amount: float
    type: str
    date: datetime
    status: str

    class Config:
        orm_mode = True

