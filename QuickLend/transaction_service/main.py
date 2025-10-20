from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy.orm import Session
from database import get_db, Base, engine
from models import Transaction, TransactionCreate, TransactionResponse
import requests

app = FastAPI(title="Transaction Service")

# Create tables
Base.metadata.create_all(bind=engine)

LOAN_SERVICE_URL = "http://127.0.0.1:8002"  # Loan Service

# ---------- Create a transaction ----------
@app.post("/transactions/", response_model=TransactionResponse)
@app.post("/transactions/", response_model=TransactionResponse)
def create_transaction(txn: TransactionCreate, db: Session = Depends(get_db)):
    # Create transaction first
    new_txn = Transaction(**txn.dict())
    db.add(new_txn)
    db.commit()
    db.refresh(new_txn)

    # Update loan
    loan_resp = None
    if txn.type == "repayment":
        try:
            loan_resp = requests.post(f"{LOAN_SERVICE_URL}/loans/repayment_update/{txn.loan_id}").json()
            if loan_resp.get("message") == "Loan is already fully repaid":
                new_txn.status = "failed" 
                db.commit()
                db.refresh(new_txn)
        except Exception as e:
            print(f"Error updating loan: {e}")

    return new_txn



# ---------- Get all transactions ----------
@app.get("/transactions/", response_model=list[TransactionResponse])
def get_transactions(db: Session = Depends(get_db)):
    return db.query(Transaction).all()

# ---------- Get transactions by loan ----------
@app.get("/transactions/loan/{loan_id}", response_model=list[TransactionResponse])
def get_loan_transactions(loan_id: int, db: Session = Depends(get_db)):
    txns = db.query(Transaction).filter(Transaction.loan_id == loan_id).all()
    if not txns:
        raise HTTPException(status_code=404, detail="No transactions found for this loan")
    return txns
