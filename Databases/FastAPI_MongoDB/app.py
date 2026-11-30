
from fastapi import FastAPI, HTTPException
from pymongo import MongoClient
from bson import ObjectId
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from decimal import Decimal
from bson.decimal128 import Decimal128

app = FastAPI(
    title="Bank Management API",
    description="FastAPI CRUD operations using MongoDB",
    version="1.0.0"
)

# MongoDB Connection
client = MongoClient("mongodb://localhost:27017/")
db = client["bank_db"]
bank_collection = db["bank"]


# Pydantic Model
class BankAccount(BaseModel):
    account_holder: str = Field(min_length=1)
    account_type: str
    balance: float = Field(ge=0)
    branch: str


class BankAccountUpdate(BaseModel):
    account_holder: Optional[str] = None
    account_type: Optional[str] = None
    balance: Optional[float] = Field(default=None, ge=0)
    branch: Optional[str] = None


# Helper function
def serialize_account(account):
    account["account_id"] = str(account.pop("_id"))
    if isinstance(account.get("balance"), Decimal128):
        account["balance"] = float(account["balance"].to_decimal())
    return account


def get_object_id(account_id: str):
    if not ObjectId.is_valid(account_id):
        raise HTTPException(status_code=400, detail="Invalid account ID")
    return ObjectId(account_id)


# Home
@app.get("/")
def home():
    return {"message": "Welcome to FastAPI MongoDB Bank Management API"}


# Get all accounts
@app.get("/accounts")
def get_accounts():
    accounts = bank_collection.find()
    return [serialize_account(account) for account in accounts]


# Get account by ID
@app.get("/accounts/{account_id}")
def get_account(account_id: str):
    account = bank_collection.find_one({"_id": get_object_id(account_id)})

    if not account:
        raise HTTPException(status_code=404, detail="Account not found")

    return serialize_account(account)


# Create account
@app.post("/accounts", status_code=201)
def create_account(account: BankAccount):
    result = bank_collection.insert_one(account.model_dump())
    created_account = bank_collection.find_one({"_id": result.inserted_id})

    return serialize_account(created_account)


# Replace account
@app.put("/accounts/{account_id}")
def replace_account(account_id: str, account: BankAccount):
    result = bank_collection.replace_one(
        {"_id": get_object_id(account_id)},
        account.model_dump()
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Account not found")

    updated_account = bank_collection.find_one(
        {"_id": get_object_id(account_id)}
    )
    return serialize_account(updated_account)


# Partial update
@app.patch("/accounts/{account_id}")
def update_account(account_id: str, account: BankAccountUpdate):
    update_data = account.model_dump(exclude_unset=True)

    if not update_data:
        raise HTTPException(status_code=400, detail="No fields provided")

    if update_data.get("account_holder") == "":
        raise HTTPException(status_code=422, detail="Account holder cannot be empty")

    result = bank_collection.update_one(
        {"_id": get_object_id(account_id)},
        {"$set": update_data}
    )

    if result.matched_count == 0:
        raise HTTPException(status_code=404, detail="Account not found")

    updated_account = bank_collection.find_one(
        {"_id": get_object_id(account_id)}
    )
    return serialize_account(updated_account)


# Delete account
@app.delete("/accounts/{account_id}")
def delete_account(account_id: str):
    result = bank_collection.delete_one(
        {"_id": get_object_id(account_id)}
    )

    if result.deleted_count == 0:
        raise HTTPException(status_code=404, detail="Account not found")

    return {"message": "Account deleted successfully"}


# Search by account holder
@app.get("/accounts/search/{name}")
def search_account(name: str):
    accounts = bank_collection.find({
        "account_holder": {
            "$regex": name,
            "$options": "i"
        }
    })

    return [serialize_account(account) for account in accounts]


# Search by branch
@app.get("/accounts/branch/{branch}")
def search_branch(branch: str):
    accounts = bank_collection.find({
        "branch": {
            "$regex": f"^{branch}$",
            "$options": "i"
        }
    })

    return [serialize_account(account) for account in accounts]


# Count accounts
@app.get("/accounts/count")
def count_accounts():
    count = bank_collection.count_documents({})
    return {"total_accounts": count}


# Total bank balance
@app.get("/accounts/total-balance")
def total_balance():
    pipeline = [
        {
            "$group": {
                "_id": None,
                "total_balance": {"$sum": "$balance"}
            }
        }
    ]

    result = list(bank_collection.aggregate(pipeline))

    total = result[0]["total_balance"] if result else 0

    if isinstance(total, Decimal128):
        total = float(total.to_decimal())

    return {"total_balance": total}


# Health check
@app.get("/health")
def health_check():
    try:
        client.admin.command("ping")
        return {"status": "healthy", "database": "connected"}
    except Exception:
        raise HTTPException(
            status_code=503,
            detail="MongoDB connection failed"
        )
