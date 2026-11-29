
from flask import Flask, jsonify, request
from pymongo import MongoClient
from pymongo.errors import PyMongoError
from bson import ObjectId
from decimal import Decimal, InvalidOperation

app = Flask(__name__)

# =====================================
# 1. MONGODB CONNECTION
# =====================================

client = MongoClient("mongodb://localhost:27017/")

db = client["bank_db"]
bank_collection = db["bank"]


# =====================================
# 2. HELPER FUNCTIONS
# =====================================

def serialize_account(account):
    return {
        "account_id": str(account["_id"]),
        "account_holder": account["account_holder"],
        "account_type": account["account_type"],
        "balance": account["balance"],
        "branch": account["branch"]
    }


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
        missing = [
            field for field in allowed_fields
            if field not in data
        ]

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
        if isinstance(data["balance"], bool):
            return "Balance must be a valid number"

        try:
            balance = Decimal(str(data["balance"]))

            if not balance.is_finite() or balance < 0:
                return "Balance must be non-negative"

            if balance > Decimal("9999999999.99"):
                return "Balance exceeds the allowed limit"

        except (InvalidOperation, ValueError):
            return "Balance must be a valid number"

    return None


def get_account_object_id(account_id):

    if not ObjectId.is_valid(account_id):
        return None

    return ObjectId(account_id)


def prepare_update_data(data):

    result = {}

    for field, value in data.items():
        if isinstance(value, str):
            value = value.strip()

        if field == "balance":
            value = float(Decimal(str(value)))

        result[field] = value

    return result


# =====================================
# 3. HOME API
# GET /
# =====================================

@app.route("/", methods=["GET"])
def home():

    return jsonify({
        "message": "Welcome to Bank Management API",
        "database": "MongoDB",
        "status": "Running"
    }), 200


# =====================================
# 4. GET ALL ACCOUNTS
# GET /accounts
# =====================================

@app.route("/accounts", methods=["GET"])
def get_accounts():

    accounts = bank_collection.find()

    result = [
        serialize_account(account)
        for account in accounts
    ]

    return jsonify(result), 200


# =====================================
# 5. GET ACCOUNT BY ID
# GET /accounts/<account_id>
# =====================================

@app.route("/accounts/<account_id>", methods=["GET"])
def get_account(account_id):

    object_id = get_account_object_id(account_id)

    if object_id is None:
        return jsonify({
            "message": "Invalid account ID"
        }), 400

    account = bank_collection.find_one({
        "_id": object_id
    })

    if account is None:
        return jsonify({
            "message": "Account not found"
        }), 404

    return jsonify(serialize_account(account)), 200


# =====================================
# 6. CREATE ACCOUNT
# POST /accounts
# =====================================

@app.route("/accounts", methods=["POST"])
def create_account():

    data = request.get_json(silent=True)

    error = validate_account_data(data)

    if error:
        return jsonify({"error": error}), 400

    account = {
        "account_holder": data["account_holder"].strip(),
        "account_type": data["account_type"].strip(),
        "balance": float(Decimal(str(data["balance"]))),
        "branch": data["branch"].strip()
    }

    result = bank_collection.insert_one(account)

    return jsonify({
        "message": "Account created successfully",
        "account_id": str(result.inserted_id)
    }), 201


# =====================================
# 7. UPDATE COMPLETE ACCOUNT
# PUT /accounts/<account_id>
# =====================================

@app.route("/accounts/<account_id>", methods=["PUT"])
def update_account(account_id):

    object_id = get_account_object_id(account_id)

    if object_id is None:
        return jsonify({
            "message": "Invalid account ID"
        }), 400

    data = request.get_json(silent=True)

    error = validate_account_data(data)

    if error:
        return jsonify({"error": error}), 400

    update_data = prepare_update_data(data)

    result = bank_collection.update_one(
        {"_id": object_id},
        {"$set": update_data}
    )

    if result.matched_count == 0:
        return jsonify({
            "message": "Account not found"
        }), 404

    return jsonify({
        "message": "Account updated successfully"
    }), 200


# =====================================
# 8. PARTIAL UPDATE
# PATCH /accounts/<account_id>
# =====================================

@app.route("/accounts/<account_id>", methods=["PATCH"])
def patch_account(account_id):

    object_id = get_account_object_id(account_id)

    if object_id is None:
        return jsonify({
            "message": "Invalid account ID"
        }), 400

    data = request.get_json(silent=True)

    error = validate_account_data(data, partial=True)

    if error:
        return jsonify({"error": error}), 400

    update_data = prepare_update_data(data)

    result = bank_collection.update_one(
        {"_id": object_id},
        {"$set": update_data}
    )

    if result.matched_count == 0:
        return jsonify({
            "message": "Account not found"
        }), 404

    return jsonify({
        "message": "Account partially updated successfully"
    }), 200


# =====================================
# 9. DELETE ACCOUNT
# DELETE /accounts/<account_id>
# =====================================

@app.route("/accounts/<account_id>", methods=["DELETE"])
def delete_account(account_id):

    object_id = get_account_object_id(account_id)

    if object_id is None:
        return jsonify({
            "message": "Invalid account ID"
        }), 400

    result = bank_collection.delete_one({
        "_id": object_id
    })

    if result.deleted_count == 0:
        return jsonify({
            "message": "Account not found"
        }), 404

    return jsonify({
        "message": "Account deleted successfully"
    }), 200


# =====================================
# 10. SEARCH BY ACCOUNT HOLDER
# GET /accounts/search/<name>
# =====================================

@app.route("/accounts/search/<string:name>", methods=["GET"])
def search_account(name):

    accounts = bank_collection.find({
        "account_holder": {
            "$regex": name,
            "$options": "i"
        }
    })

    result = [
        serialize_account(account)
        for account in accounts
    ]

    return jsonify(result), 200


# =====================================
# 11. SEARCH BY BRANCH
# GET /accounts/branch/<branch>
# =====================================

@app.route("/accounts/branch/<string:branch>", methods=["GET"])
def get_accounts_by_branch(branch):

    accounts = bank_collection.find({
        "branch": {
            "$regex": f"^{branch}$",
            "$options": "i"
        }
    })

    result = [
        serialize_account(account)
        for account in accounts
    ]

    return jsonify(result), 200


# =====================================
# 12. TOTAL ACCOUNT COUNT
# GET /accounts/count
# =====================================

@app.route("/accounts/count", methods=["GET"])
def account_count():

    count = bank_collection.count_documents({})

    return jsonify({
        "total_accounts": count
    }), 200


# =====================================
# 13. TOTAL BANK BALANCE
# GET /accounts/total-balance
# =====================================

@app.route("/accounts/total-balance", methods=["GET"])
def total_balance():

    result = list(bank_collection.aggregate([
        {
            "$group": {
                "_id": None,
                "total_balance": {
                    "$sum": "$balance"
                }
            }
        }
    ]))

    total = result[0]["total_balance"] if result else 0

    return jsonify({
        "total_balance": total
    }), 200


# =====================================
# 14. ERROR HANDLING
# =====================================

@app.errorhandler(PyMongoError)
def handle_database_error(error):

    app.logger.error("MongoDB error: %s", error)

    return jsonify({
        "error": "Database operation failed"
    }), 503


# =====================================
# 15. RUN APPLICATION
# =====================================

if __name__ == "__main__":

    try:
        client.admin.command("ping")
        print("MongoDB connected successfully!")
        app.run(debug=True, port=5000)

    except PyMongoError as error:
        print("MongoDB connection failed:", error)

    finally:
        client.close()
