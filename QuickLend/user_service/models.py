from sqlalchemy import Column, Integer, String
from database import Base
from pydantic import BaseModel, EmailStr

# SQLAlchemy ORM model
class User(Base):
    __tablename__ = "users"
    
    id = Column(Integer, primary_key=True, index=True)
    email = Column(String, unique=True, index=True, nullable=False)
    username = Column(String, unique=True, index=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    age = Column(Integer, nullable=True)
    income = Column(Integer, nullable=True)
    credit_score = Column(Integer, nullable=True)

# Pydantic schema for creating a user
class UserCreate(BaseModel):
    email: EmailStr
    username: str
    password: str
    age: int
    income: int
    credit_score: int

# Pydantic schema for reading user info
class UserRead(BaseModel):
    id: int
    email: EmailStr
    username: str
    age: int
    income: int
    credit_score: int

    class Config:
        orm_mode = True  # allows SQLAlchemy objects to be returned directly

# Pydantic schema for login
class UserLogin(BaseModel):
    email: str
    password: str
