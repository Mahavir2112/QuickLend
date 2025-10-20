from fastapi import FastAPI, Depends, HTTPException, Body
from pydantic import BaseModel
from sqlalchemy.orm import Session
import requests
from database import get_db, Base, engine
from models import Loan, LoanCreate, LoanResponse

app = FastAPI(title="Loan Service")
Base.metadata.create_all(bind=engine)

TRANSACTION_SERVICE_URL = "http://127.0.0.1:8003/transactions/"  # Transaction Service URL
ML_SERVICE_URL = "http://127.0.0.1:8001/predict/"  # ML Service URL

ANNUAL_INTEREST_RATE = 10  # 10% interest

# -------------------- Helper: create transaction --------------------
def create_transaction(loan_id: int, amount: float, txn_type: str):
    payload = {
        "loan_id": loan_id,
        "amount": amount,
        "type": txn_type  # "disbursement" or "repayment"
    }
    try:
        response = requests.post(TRANSACTION_SERVICE_URL, json=payload)
        response.raise_for_status()
        return response.json()
    except Exception as e:
        print(f"Transaction Service Error: {e}")
        return None

# -------------------- Create Loan --------------------
@app.post("/loans/apply", response_model=LoanResponse)
def apply_loan(loan: LoanCreate, db: Session = Depends(get_db)):
    new_loan = Loan(**loan.dict())
    db.add(new_loan)
    db.commit()
    db.refresh(new_loan)
    return new_loan

# -------------------- Get All Loans --------------------
@app.get("/loans", response_model=list[LoanResponse])
def get_loans(db: Session = Depends(get_db)):
    return db.query(Loan).all()

# -------------------- Evaluate Loan (ML Service) --------------------
@app.post("/loans/{loan_id}/evaluate")
def evaluate_loan(loan_id: int, db: Session = Depends(get_db)):
    loan = db.query(Loan).filter(Loan.id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")

    # Call ML Service
    try:
        response = requests.get(f"{ML_SERVICE_URL}{loan_id}")
        response.raise_for_status()
        prediction = response.json()["repayment"]
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"ML service error: {str(e)}")

    # Update loan based on ML response
    loan.approved = True if prediction == 1 else False
    loan.status = "approved" if loan.approved else "rejected"

    if loan.approved:
        # EMI calculation (10% annual interest)
        P = loan.loan_amount
        n = loan.loan_term
        r = ANNUAL_INTEREST_RATE / 12 / 100
        emi = P * r * (1 + r)**n / ((1 + r)**n - 1)

        loan.emi = round(emi, 2)
        loan.repayments_remaining = loan.loan_term
        loan.loan_repaid = "no"

        # Create disbursement transaction
        txn = create_transaction(loan.id, loan.loan_amount, "disbursement")
        if not txn:
            print(f"Failed to create disbursement for loan {loan.id}")

    db.commit()
    db.refresh(loan)
    return {"loan_id": loan.id, "status": loan.status, "approved": loan.approved}

@app.get("/loans/{loan_id}", response_model=LoanResponse)
def get_loan_status(loan_id: int, db: Session = Depends(get_db)):
    loan = db.query(Loan).filter(Loan.id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")
    return loan

@app.post("/loans/repayment_update/{loan_id}")
def update_repayment(
    loan_id: int,
    amount: float = Body(None),  # now optional
    db: Session = Depends(get_db)
):
    loan = db.query(Loan).filter(Loan.id == loan_id).first()
    if not loan:
        raise HTTPException(status_code=404, detail="Loan not found")

    if loan.repayments_remaining is None or loan.repayments_remaining <= 0:
        return {
            "loan_id": loan.id,
            "message": "Loan is already fully repaid",
            "repayments_remaining": 0,
            "loan_repaid": "yes"
        }
    else:
        loan.repayments_remaining -= 1
        if loan.repayments_remaining == 0:
            loan.loan_repaid = "yes"

    db.commit()
    db.refresh(loan)
    return {"loan_id": loan.id, "repayments_remaining": loan.repayments_remaining, "loan_repaid": loan.loan_repaid}
