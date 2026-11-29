
from flask import Flask, jsonify, request
import mysql.connector
from decimal import Decimal, InvalidOperation

app = Flask(__name__)

# ==================================
# 1. MYSQL DATABASE CONNECTION
# ==================================

def get_connection():
    return mysql.connector.connect(
        host="localhost",
        user="root",
        password="Lakshmi@1",
        database="bank_db"
    )


# ==================================
# 2. HELPER FUNCTIONS
# ==================================

def validate_account_data(data, partial=False):

    if not isinstance(data, dict):
        return "Request body must be a JSON object"

    allowed_fields = [
        "account_holder",
        "account_type",
        "balance",
        "branch"
    ]

    if not data:
        return "Request body cannot be empty"

    if not partial:
        missing = [field for field in allowed_fields if field not in data]
        if missing:
            return "Missing fields: " + ", ".join(missing)

    for field in data:
        if field not in allowed_fields:
            return f"Invalid field: {field}"

    for field in ["account_holder", "account_type", "branch"]:
        if field in data:
            if not isinstance(data[field], str) or not data[field].strip():
                return f"{field} must be a non-empty string"

    if "balance" in data:
        try:
            balance = Decimal(str(data["balance"]))
            if not balance.is_finite() or balance < 0:
                return "Balance must be a valid non-negative number"
            if balance > Decimal("9999999999.99"):
                return "Balance exceeds the allowed limit"
        except (InvalidOperation, ValueError):
            return "Balance must be a valid number"

    return None


# ==================================
# 3. HOME API
# GET /
# ==================================

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "message": "Welcome to Bank Management API",
        "status": "Running"
    }), 200


# ==================================
# 4. GET ALL ACCOUNTS
# GET /accounts
# ==================================

@app.route("/accounts", methods=["GET"])
def get_accounts():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute("SELECT * FROM bank")
        accounts = cursor.fetchall()

        return jsonify(accounts), 200

    finally:
        cursor.close()
        conn.close()


# ==================================
# 5. GET ACCOUNT BY ID
# GET /accounts/1
# ==================================

@app.route("/accounts/<int:account_id>", methods=["GET"])
def get_account(account_id):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM bank WHERE account_id = %s",
            (account_id,)
        )

        account = cursor.fetchone()

        if account:
            return jsonify(account), 200

        return jsonify({
            "message": "Account not found"
        }), 404

    finally:
        cursor.close()
        conn.close()


# ==================================
# 6. CREATE ACCOUNT
# POST /accounts
# ==================================

@app.route("/accounts", methods=["POST"])
def create_account():

    data = request.get_json(silent=True)

    error = validate_account_data(data)

    if error:
        return jsonify({"error": error}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
            INSERT INTO bank
            (account_holder, account_type, balance, branch)
            VALUES (%s, %s, %s, %s)
        """

        values = (
            data["account_holder"].strip(),
            data["account_type"].strip(),
            str(data["balance"]),
            data["branch"].strip()
        )

        cursor.execute(query, values)
        conn.commit()

        return jsonify({
            "message": "Account created successfully",
            "account_id": cursor.lastrowid
        }), 201

    except Exception:
        conn.rollback()
        raise

    finally:
        cursor.close()
        conn.close()


# ==================================
# 7. UPDATE COMPLETE ACCOUNT
# PUT /accounts/1
# ==================================

@app.route("/accounts/<int:account_id>", methods=["PUT"])
def update_account(account_id):

    data = request.get_json(silent=True)

    error = validate_account_data(data)

    if error:
        return jsonify({"error": error}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        query = """
            UPDATE bank
            SET account_holder = %s,
                account_type = %s,
                balance = %s,
                branch = %s
            WHERE account_id = %s
        """

        values = (
            data["account_holder"].strip(),
            data["account_type"].strip(),
            str(data["balance"]),
            data["branch"].strip(),
            account_id
        )

        cursor.execute(query, values)
        conn.commit()

        if cursor.rowcount:
            return jsonify({
                "message": "Account updated successfully"
            }), 200

        return jsonify({
            "message": "Account not found or no changes made"
        }), 404

    finally:
        cursor.close()
        conn.close()


# ==================================
# 8. PARTIAL UPDATE
# PATCH /accounts/1
# ==================================

@app.route("/accounts/<int:account_id>", methods=["PATCH"])
def patch_account(account_id):

    data = request.get_json(silent=True)

    error = validate_account_data(data, partial=True)

    if error:
        return jsonify({"error": error}), 400

    conn = get_connection()
    cursor = conn.cursor()

    try:
        allowed_fields = [
            "account_holder",
            "account_type",
            "balance",
            "branch"
        ]

        fields = []
        values = []

        for field in allowed_fields:
            if field in data:
                fields.append(f"{field} = %s")

                value = data[field]

                if isinstance(value, str):
                    value = value.strip()

                values.append(str(value) if field == "balance" else value)

        values.append(account_id)

        query = f"""
            UPDATE bank
            SET {', '.join(fields)}
            WHERE account_id = %s
        """

        cursor.execute(query, tuple(values))
        conn.commit()

        if cursor.rowcount:
            return jsonify({
                "message": "Account partially updated successfully"
            }), 200

        return jsonify({
            "message": "Account not found or no changes made"
        }), 404

    finally:
        cursor.close()
        conn.close()


# ==================================
# 9. DELETE ACCOUNT
# DELETE /accounts/1
# ==================================

@app.route("/accounts/<int:account_id>", methods=["DELETE"])
def delete_account(account_id):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            "DELETE FROM bank WHERE account_id = %s",
            (account_id,)
        )

        conn.commit()

        if cursor.rowcount:
            return jsonify({
                "message": "Account deleted successfully"
            }), 200

        return jsonify({
            "message": "Account not found"
        }), 404

    finally:
        cursor.close()
        conn.close()


# ==================================
# 10. SEARCH ACCOUNT BY NAME
# GET /accounts/search/Surya
# ==================================

@app.route("/accounts/search/<string:name>", methods=["GET"])
def search_account(name):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM bank WHERE account_holder LIKE %s",
            (f"%{name}%",)
        )

        accounts = cursor.fetchall()

        return jsonify(accounts), 200

    finally:
        cursor.close()
        conn.close()


# ==================================
# 11. SEARCH BY BRANCH
# GET /accounts/branch/Hyderabad
# ==================================

@app.route("/accounts/branch/<string:branch>", methods=["GET"])
def get_accounts_by_branch(branch):

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT * FROM bank WHERE branch = %s",
            (branch,)
        )

        accounts = cursor.fetchall()

        return jsonify(accounts), 200

    finally:
        cursor.close()
        conn.close()


# ==================================
# 12. TOTAL ACCOUNT COUNT
# GET /accounts/count
# ==================================

@app.route("/accounts/count", methods=["GET"])
def account_count():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT COUNT(*) AS total_accounts FROM bank"
        )

        result = cursor.fetchone()

        return jsonify(result), 200

    finally:
        cursor.close()
        conn.close()


# ==================================
# 13. TOTAL BANK BALANCE
# GET /accounts/total-balance
# ==================================

@app.route("/accounts/total-balance", methods=["GET"])
def total_balance():

    conn = get_connection()
    cursor = conn.cursor(dictionary=True)

    try:
        cursor.execute(
            "SELECT COALESCE(SUM(balance), 0) AS total_balance FROM bank"
        )

        result = cursor.fetchone()

        return jsonify(result), 200

    finally:
        cursor.close()
        conn.close()


# ==================================
# 14. RUN FLASK APPLICATION
# ==================================

if __name__ == "__main__":
    app.run(debug=True, port=5000)
