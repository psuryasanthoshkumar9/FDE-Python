
from fastapi import FastAPI, HTTPException, Query
from pydantic import BaseModel, Field, ConfigDict
from typing import Optional
from decimal import Decimal
from contextlib import contextmanager
import mysql.connector
from mysql.connector import Error


# ==================================================
# FASTAPI APPLICATION
# ==================================================

app = FastAPI(
    title="Bank Management API",
    description="Complete FastAPI CRUD Operations Using MySQL",
    version="3.0.0"
)


# ==================================================
# MYSQL DATABASE CONFIGURATION
# ==================================================

DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "YOUR_MYSQL_PASSWORD",
    "database": "bank_db"
}


# ==================================================
# DATABASE CONNECTION AND TRANSACTION HANDLING
# ==================================================

@contextmanager
def get_db_connection():

    try:
        conn = mysql.connector.connect(**DB_CONFIG)

    except Error:
        raise HTTPException(
            status_code=503,
            detail="Unable to connect to MySQL database"
        )

    try:
        yield conn

    except Exception:
        if conn.is_connected():
            conn.rollback()
        raise

    finally:
        if conn.is_connected():
            conn.close()


# ==================================================
# PYDANTIC MODELS
# ==================================================

class BankAccount(BaseModel):

    account_holder: str = Field(
        min_length=1,
        max_length=100
    )

    account_type: str = Field(
        min_length=1,
        max_length=50
    )

    balance: Decimal = Field(
        ge=0,
        max_digits=12,
        decimal_places=2
    )

    branch: str = Field(
        min_length=1,
        max_length=100
    )

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )


class BankAccountUpdate(BaseModel):

    account_holder: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    account_type: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=50
    )

    balance: Optional[Decimal] = Field(
        default=None,
        ge=0,
        max_digits=12,
        decimal_places=2
    )

    branch: Optional[str] = Field(
        default=None,
        min_length=1,
        max_length=100
    )

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid"
    )


# ==================================================
# HELPER FUNCTIONS
# ==================================================

def serialize_account(account):

    if account is None:
        return None

    if isinstance(account.get("balance"), Decimal):
        account["balance"] = float(account["balance"])

    return account


def get_account_by_id(cursor, account_id):

    cursor.execute(
        "SELECT * FROM bank WHERE account_id = %s",
        (account_id,)
    )

    return cursor.fetchone()


# ==================================================
# 1. HOME API
# ==================================================

@app.get("/")
def home():

    return {
        "message": "Welcome to FastAPI MySQL Bank Management API",
        "version": "3.0.0",
        "database": "MySQL"
    }


# ==================================================
# 2. HEALTH CHECK API
# ==================================================

@app.get("/health")
def health_check():

    with get_db_connection() as conn:

        cursor = conn.cursor()

        try:
            cursor.execute("SELECT 1")
            cursor.fetchone()

            return {
                "status": "healthy",
                "database": "connected"
            }

        except Error:
            raise HTTPException(
                status_code=503,
                detail="MySQL health check failed"
            )

        finally:
            cursor.close()


# ==================================================
# 3. GET ALL ACCOUNTS WITH PAGINATION
# ==================================================

@app.get("/accounts")
def get_accounts(
    limit: int = Query(default=50, ge=1, le=100),
    offset: int = Query(default=0, ge=0)
):

    with get_db_connection() as conn:

        cursor = conn.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT * FROM bank
                ORDER BY account_id
                LIMIT %s OFFSET %s
                """,
                (limit, offset)
            )

            accounts = cursor.fetchall()

            return {
                "total_returned": len(accounts),
                "limit": limit,
                "offset": offset,
                "accounts": [
                    serialize_account(account)
                    for account in accounts
                ]
            }

        except Error:
            raise HTTPException(
                status_code=500,
                detail="Failed to retrieve accounts"
            )

        finally:
            cursor.close()


# ==================================================
# 4. GET ACCOUNT BY ID
# ==================================================

@app.get("/accounts/{account_id}")
def get_account(account_id: int):

    if account_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Account ID must be greater than zero"
        )

    with get_db_connection() as conn:

        cursor = conn.cursor(dictionary=True)

        try:
            account = get_account_by_id(
                cursor,
                account_id
            )

            if not account:
                raise HTTPException(
                    status_code=404,
                    detail="Account not found"
                )

            return serialize_account(account)

        except Error:
            raise HTTPException(
                status_code=500,
                detail="Failed to retrieve account"
            )

        finally:
            cursor.close()


# ==================================================
# 5. CREATE ACCOUNT
# ==================================================

@app.post("/accounts", status_code=201)
def create_account(account: BankAccount):

    with get_db_connection() as conn:

        cursor = conn.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                INSERT INTO bank
                (
                    account_holder,
                    account_type,
                    balance,
                    branch
                )
                VALUES (%s, %s, %s, %s)
                """,
                (
                    account.account_holder,
                    account.account_type,
                    account.balance,
                    account.branch
                )
            )

            account_id = cursor.lastrowid

            conn.commit()

            created_account = get_account_by_id(
                cursor,
                account_id
            )

            return {
                "message": "Account created successfully",
                "account": serialize_account(created_account)
            }

        except Error:
            conn.rollback()

            raise HTTPException(
                status_code=500,
                detail="Failed to create account"
            )

        finally:
            cursor.close()


# ==================================================
# 6. REPLACE ACCOUNT - PUT
# ==================================================

@app.put("/accounts/{account_id}")
def replace_account(
    account_id: int,
    account: BankAccount
):

    if account_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid account ID"
        )

    with get_db_connection() as conn:

        cursor = conn.cursor(dictionary=True)

        try:
            existing_account = get_account_by_id(
                cursor,
                account_id
            )

            if not existing_account:
                raise HTTPException(
                    status_code=404,
                    detail="Account not found"
                )

            cursor.execute(
                """
                UPDATE bank
                SET
                    account_holder = %s,
                    account_type = %s,
                    balance = %s,
                    branch = %s
                WHERE account_id = %s
                """,
                (
                    account.account_holder,
                    account.account_type,
                    account.balance,
                    account.branch,
                    account_id
                )
            )

            conn.commit()

            updated_account = get_account_by_id(
                cursor,
                account_id
            )

            return {
                "message": "Account replaced successfully",
                "account": serialize_account(updated_account)
            }

        except Error:
            conn.rollback()

            raise HTTPException(
                status_code=500,
                detail="Failed to replace account"
            )

        finally:
            cursor.close()


# ==================================================
# 7. PARTIAL UPDATE - PATCH
# ==================================================

@app.patch("/accounts/{account_id}")
def update_account(
    account_id: int,
    account: BankAccountUpdate
):

    if account_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid account ID"
        )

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

    allowed_fields = {
        "account_holder",
        "account_type",
        "balance",
        "branch"
    }

    if not set(update_data).issubset(allowed_fields):
        raise HTTPException(
            status_code=400,
            detail="Invalid update fields"
        )

    with get_db_connection() as conn:

        cursor = conn.cursor(dictionary=True)

        try:
            existing_account = get_account_by_id(
                cursor,
                account_id
            )

            if not existing_account:
                raise HTTPException(
                    status_code=404,
                    detail="Account not found"
                )

            set_clause = ", ".join(
                f"{field} = %s"
                for field in update_data
            )

            values = list(update_data.values())
            values.append(account_id)

            cursor.execute(
                f"""
                UPDATE bank
                SET {set_clause}
                WHERE account_id = %s
                """,
                tuple(values)
            )

            conn.commit()

            updated_account = get_account_by_id(
                cursor,
                account_id
            )

            return {
                "message": "Account updated successfully",
                "account": serialize_account(updated_account)
            }

        except Error:
            conn.rollback()

            raise HTTPException(
                status_code=500,
                detail="Failed to update account"
            )

        finally:
            cursor.close()


# ==================================================
# 8. DELETE ACCOUNT
# ==================================================

@app.delete("/accounts/{account_id}")
def delete_account(account_id: int):

    if account_id <= 0:
        raise HTTPException(
            status_code=400,
            detail="Invalid account ID"
        )

    with get_db_connection() as conn:

        cursor = conn.cursor()

        try:
            cursor.execute(
                "DELETE FROM bank WHERE account_id = %s",
                (account_id,)
            )

            if cursor.rowcount == 0:
                raise HTTPException(
                    status_code=404,
                    detail="Account not found"
                )

            conn.commit()

            return {
                "message": "Account deleted successfully",
                "account_id": account_id
            }

        except Error:
            conn.rollback()

            raise HTTPException(
                status_code=500,
                detail="Failed to delete account"
            )

        finally:
            cursor.close()


# ==================================================
# 9. SEARCH ACCOUNTS BY NAME
# ==================================================

@app.get("/accounts/search/{name}")
def search_account(name: str):

    with get_db_connection() as conn:

        cursor = conn.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT * FROM bank
                WHERE account_holder LIKE %s
                ORDER BY account_id
                """,
                (f"%{name}%",)
            )

            accounts = cursor.fetchall()

            return [
                serialize_account(account)
                for account in accounts
            ]

        except Error:
            raise HTTPException(
                status_code=500,
                detail="Account search failed"
            )

        finally:
            cursor.close()


# ==================================================
# 10. SEARCH ACCOUNTS BY BRANCH
# ==================================================

@app.get("/accounts/branch/{branch}")
def search_branch(branch: str):

    with get_db_connection() as conn:

        cursor = conn.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT * FROM bank
                WHERE LOWER(branch) = LOWER(%s)
                ORDER BY account_id
                """,
                (branch,)
            )

            accounts = cursor.fetchall()

            return [
                serialize_account(account)
                for account in accounts
            ]

        except Error:
            raise HTTPException(
                status_code=500,
                detail="Branch search failed"
            )

        finally:
            cursor.close()


# ==================================================
# 11. COUNT TOTAL ACCOUNTS
# ==================================================

@app.get("/accounts/count")
def count_accounts():

    with get_db_connection() as conn:

        cursor = conn.cursor()

        try:
            cursor.execute(
                "SELECT COUNT(*) FROM bank"
            )

            count = cursor.fetchone()[0]

            return {
                "total_accounts": count
            }

        except Error:
            raise HTTPException(
                status_code=500,
                detail="Failed to count accounts"
            )

        finally:
            cursor.close()


# ==================================================
# 12. CALCULATE TOTAL BALANCE
# ==================================================

@app.get("/accounts/total-balance")
def total_balance():

    with get_db_connection() as conn:

        cursor = conn.cursor()

        try:
            cursor.execute(
                """
                SELECT COALESCE(SUM(balance), 0)
                FROM bank
                """
            )

            total = cursor.fetchone()[0]

            return {
                "total_balance": float(total)
            }

        except Error:
            raise HTTPException(
                status_code=500,
                detail="Failed to calculate total balance"
            )

        finally:
            cursor.close()


# ==================================================
# 13. SEARCH ACCOUNTS BY ACCOUNT TYPE
# ==================================================

@app.get("/accounts/type/{account_type}")
def search_account_type(account_type: str):

    with get_db_connection() as conn:

        cursor = conn.cursor(dictionary=True)

        try:
            cursor.execute(
                """
                SELECT * FROM bank
                WHERE LOWER(account_type) = LOWER(%s)
                ORDER BY account_id
                """,
                (account_type,)
            )

            accounts = cursor.fetchall()

            return [
                serialize_account(account)
                for account in accounts
            ]

        except Error:
            raise HTTPException(
                status_code=500,
                detail="Account type search failed"
            )

        finally:
            cursor.close()


# ==================================================
# RUN APPLICATION
# ==================================================

# Run using:
# uvicorn app:app --reload
