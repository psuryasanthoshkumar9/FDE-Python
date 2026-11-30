
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field, ConfigDict
from pymongo import MongoClient, errors
from bson import ObjectId
from typing import Optional
from decimal import Decimal
from bson.decimal128 import Decimal128
import re

# --------------------------------------------------
# FASTAPI APPLICATION
# --------------------------------------------------

app = FastAPI(
    title="Bank Management API",
    description="Complete FastAPI CRUD operations using MongoDB",
    version="2.0.0"
)

# --------------------------------------------------
# MONGODB CONNECTION
# --------------------------------------------------

MONGO_URL = "mongodb://localhost:27017/"

client = MongoClient(
    MONGO_URL,
    serverSelectionTimeoutMS=3000
)

db = client["bank_db"]
bank_collection = db["bank"]


# --------------------------------------------------
# PYDANTIC MODELS
# --------------------------------------------------

class BankAccount(BaseModel):
    account_holder: str = Field(min_length=1, max_length=100)
    account_type: str = Field(min_length=1, max_length=50)
    balance: float = Field(ge=0)
    branch: str = Field(min_length=1, max_length=100)

    model_config = ConfigDict(str_strip_whitespace=True)


class BankAccountUpdate(BaseModel):
    account_holder: Optional[str] = Field(
        default=None, min_length=1, max_length=100
    )
    account_type: Optional[str] = Field(
        default=None, min_length=1, max_length=50
    )
    balance: Optional[float] = Field(default=None, ge=0)
    branch: Optional[str] = Field(
        default=None, min_length=1, max_length=100
    )

    model_config = ConfigDict(str_strip_whitespace=True)


# --------------------------------------------------
# HELPER FUNCTIONS
# --------------------------------------------------

def serialize_account(account):
    if account is None:
        return None

    account["account_id"] = str(account.pop("_id"))

    if isinstance(account.get("balance"), Decimal128):
        account["balance"] = float(
            account["balance"].to_decimal()
        )
    elif isinstance(account.get("balance"), Decimal):
        account["balance"] = float(account["balance"])

    return account


def get_object_id(account_id: str):
    if not ObjectId.is_valid(account_id):
        raise HTTPException(
            status_code=400,
            detail="Invalid MongoDB account ID"
        )

    return ObjectId(account_id)


def check_database():
    try:
        client.admin.command("ping")
    except errors.PyMongoError:
        raise HTTPException(
            status_code=503,
            detail="MongoDB connection failed"
        )


# --------------------------------------------------
# 1. HOME API
# --------------------------------------------------

@app.get("/")
def home():
    return {
        "message": "Welcome to FastAPI MongoDB Bank Management API",
        "version": "2.0.0"
    }


# --------------------------------------------------
# 2. HEALTH CHECK
# --------------------------------------------------

@app.get("/health")
def health_check():
    check_database()

    return {
        "status": "healthy",
        "database": "connected"
    }


# --------------------------------------------------
# 3. GET ALL ACCOUNTS
# --------------------------------------------------

@app.get("/accounts")
def get_accounts():
    check_database()

    accounts = bank_collection.find().sort("_id", 1)

    return [
        serialize_account(account)
        for account in accounts
    ]


# --------------------------------------------------
# 4. GET ACCOUNT BY ID
# --------------------------------------------------

@app.get("/accounts/{account_id}")
def get_account(account_id: str):
    check_database()

    account = bank_collection.find_one({
        "_id": get_object_id(account_id)
    })

    if not account:
        raise HTTPException(
            status_code=404,
            detail="Account not found"
        )

    return serialize_account(account)


# --------------------------------------------------
# 5. CREATE ACCOUNT
# --------------------------------------------------

@app.post("/accounts", status_code=201)
def create_account(account: BankAccount):
    check_database()

    try:
        account_data = account.model_dump()

        result = bank_collection.insert_one(account_data)

        created_account = bank_collection.find_one({
            "_id": result.inserted_id
        })

        return {
            "message": "Account created successfully",
            "account": serialize_account(created_account)
        }

    except errors.PyMongoError:
        raise HTTPException(
            status_code=500,
            detail="Failed to create account"
        )


# --------------------------------------------------
# 6. REPLACE ACCOUNT - PUT
# --------------------------------------------------

@app.put("/accounts/{account_id}")
def replace_account(
    account_id: str,
    account: BankAccount
):
    check_database()

    object_id = get_object_id(account_id)

    try:
        result = bank_collection.replace_one(
            {"_id": object_id},
            account.model_dump()
        )

        if result.matched_count == 0:
            raise HTTPException(
                status_code=404,
                detail="Account not found"
            )

        updated_account = bank_collection.find_one({
            "_id": object_id
        })

        return {
            "message": "Account replaced successfully",
            "account": serialize_account(updated_account)
        }

    except errors.PyMongoError:
        raise HTTPException(
            status_code=500,
            detail="Failed to replace account"
        )


# --------------------------------------------------
# 7. PARTIAL UPDATE - PATCH
# --------------------------------------------------

@app.patch("/accounts/{account_id}")
def update_account(
    account_id: str,
    account: BankAccountUpdate
):
    check_database()

    object_id = get_object_id(account_id)

    update_data = account.model_dump(
        exclude_unset=True
    )

    if not update_data:
        raise HTTPException(
            status_code=400,
            detail="Please provide at least one field to update"
        )

    if any(value is None for value in update_data.values()):
        raise HTTPException(
            status_code=422,
            detail="Update values cannot be null"
        )

    try:
        result = bank_collection.update_one(
            {"_id": object_id},
            {"$set": update_data}
        )

        if result.matched_count == 0:
            raise HTTPException(
                status_code=404,
                detail="Account not found"
            )

        updated_account = bank_collection.find_one({
            "_id": object_id
        })

        return {
            "message": "Account updated successfully",
            "account": serialize_account(updated_account)
        }

    except errors.PyMongoError:
        raise HTTPException(
            status_code=500,
            detail="Failed to update account"
        )


# --------------------------------------------------
# 8. DELETE ACCOUNT
# --------------------------------------------------

@app.delete("/accounts/{account_id}")
def delete_account(account_id: str):
    check_database()

    object_id = get_object_id(account_id)

    try:
        result = bank_collection.delete_one({
            "_id": object_id
        })

        if result.deleted_count == 0:
            raise HTTPException(
                status_code=404,
                detail="Account not found"
            )

        return {
            "message": "Account deleted successfully",
            "account_id": account_id
        }

    except errors.PyMongoError:
        raise HTTPException(
            status_code=500,
            detail="Failed to delete account"
        )


# --------------------------------------------------
# 9. SEARCH BY ACCOUNT HOLDER NAME
# --------------------------------------------------

@app.get("/accounts/search/{name}")
def search_account(name: str):
    check_database()

    accounts = bank_collection.find({
        "account_holder": {
            "$regex": re.escape(name),
            "$options": "i"
        }
    })

    return [
        serialize_account(account)
        for account in accounts
    ]


# --------------------------------------------------
# 10. SEARCH BY BRANCH
# --------------------------------------------------

@app.get("/accounts/branch/{branch}")
def search_branch(branch: str):
    check_database()

    accounts = bank_collection.find({
        "branch": {
            "$regex": f"^{re.escape(branch)}$",
            "$options": "i"
        }
    })

    return [
        serialize_account(account)
        for account in accounts
    ]


# --------------------------------------------------
# 11. COUNT TOTAL ACCOUNTS
# --------------------------------------------------

@app.get("/accounts/count")
def count_accounts():
    check_database()

    count = bank_collection.count_documents({})

    return {
        "total_accounts": count
    }


# --------------------------------------------------
# 12. CALCULATE TOTAL BALANCE
# --------------------------------------------------

@app.get("/accounts/total-balance")
def total_balance():
    check_database()

    pipeline = [
        {
            "$group": {
                "_id": None,
                "total_balance": {
                    "$sum": "$balance"
                }
            }
        }
    ]

    result = list(
        bank_collection.aggregate(pipeline)
    )

    total = result[0]["total_balance"] if result else 0

    if isinstance(total, Decimal128):
        total = float(total.to_decimal())
    elif isinstance(total, Decimal):
        total = float(total)

    return {
        "total_balance": total
    }


# --------------------------------------------------
# 13. SEARCH BY ACCOUNT TYPE
# --------------------------------------------------

@app.get("/accounts/type/{account_type}")
def search_account_type(account_type: str):
    check_database()

    accounts = bank_collection.find({
        "account_type": {
            "$regex": f"^{re.escape(account_type)}$",
            "$options": "i"
        }
    })

    return [
        serialize_account(account)
        for account in accounts
    ]


# --------------------------------------------------
# RUN APPLICATION
# --------------------------------------------------

# Start using:
# uvicorn app:app --reload
