from fastapi import FastAPI, HTTPException, Depends
from pydantic import BaseModel
from sqlalchemy.orm import Session
import numpy as np
import joblib

from database import get_user_db, get_loan_db
from models import User, Loan

# Load trained model
model = joblib.load("credit_scoring_model.pkl")

app = FastAPI(title="Credit Scoring ML Service")

# ------------------ Output schema ------------------
class CreditScoringOutput(BaseModel):
    repayment: int  # 0 = likely repay, 1 = likely default

# ------------------ Predict endpoint ------------------
@app.get("/predict/{loan_id}", response_model=CreditScoringOutput)
def predict_credit(
    loan_id: int,
    user_db: Session = Depends(get_user_db),
    loan_db: Session = Depends(get_loan_db)
):
    # Fetch loan
    loan = loan_db.query(Loan).filter(Loan.id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")

    # Fetch user
    user = user_db.query(User).filter(User.id == loan.user_id).first()
    if not user:
        raise HTTPException(status_code=404, detail="User not found")

    # Compute DTI ratio
    dti = loan.debt / user.income if user.income > 0 else 0

    # Prepare features
    features = np.array([[ 
        user.age,
        user.income,
        user.credit_score,
        loan.loan_amount,
        loan.months_employed,
        loan.loan_term,
        dti
    ]])

    # Model prediction
    prob = model.predict_proba(features)[0][1]
    repayment = 0 if prob > 0.5 else 1  # 0 = likely repay, 1 = likely default

    return {"repayment": repayment}
