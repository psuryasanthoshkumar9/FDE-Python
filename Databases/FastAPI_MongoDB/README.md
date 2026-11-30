# 🏦 Bank Management API – FastAPI & MongoDB

## 1. Project Overview

The **Bank Management API** is a RESTful web application developed using Python, FastAPI, and MongoDB. It provides complete CRUD (Create, Read, Update, Delete) operations to manage bank account records.

The application allows users to create bank accounts, retrieve account information, update account details, delete accounts, search accounts by holder name or branch, count total accounts, and calculate the total bank balance.

This project demonstrates how to develop and test REST APIs using FastAPI and integrate them with MongoDB.

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | REST API framework |
| MongoDB | NoSQL database |
| PyMongo | MongoDB database connectivity |
| Pydantic | Data validation |
| Uvicorn | ASGI server |
| Postman | API testing |
| MongoDB Compass | Database visualization |
| Swagger UI | API documentation and testing |

## 3. Project Structure

```text
FastAPI-MongoDB-Bank-Management/
│
├── app.py
├── requirements.txt
├── README.md
└── __pycache__/
```

### File Description

- `app.py` – Contains FastAPI application, MongoDB connection, models, helper functions, and API endpoints.
- `requirements.txt` – Contains the required Python dependencies.
- `README.md` – Project documentation.

## 4. Prerequisites

Install the following software before running the project:

1. Python 3.10 or above.
2. MongoDB Community Server.
3. MongoDB Compass (optional, for visual database management).
4. Visual Studio Code or PyCharm.
5. Postman.
6. Git (optional).

## 5. Install Required Dependencies

Open the terminal inside your project directory.

Create a virtual environment:

```bash
python -m venv venv
```

Activate the virtual environment on Windows:

```bash
venv\Scripts\activate
```

Install the required packages:

```bash
pip install fastapi uvicorn pymongo pydantic
```

Alternatively, create a `requirements.txt` file:

```text
fastapi
uvicorn
pymongo
pydantic
```

Install dependencies using:

```bash
pip install -r requirements.txt
```

## 6. MongoDB Configuration

### Step 1: Start MongoDB Server

Make sure MongoDB Community Server is installed and running.

The application uses the following MongoDB connection:

```python
client = MongoClient("mongodb://localhost:27017/")
```

### Step 2: Database Configuration

The application automatically accesses the following database:

```python
db = client["bank_db"]
```

Database name:

```text
bank_db
```

### Step 3: Collection Configuration

```python
bank_collection = db["bank"]
```

Collection name:

```text
bank
```

MongoDB creates the database and collection automatically when the first document is inserted.

### Step 4: Verify Using MongoDB Compass

1. Open MongoDB Compass.
2. Enter the connection string:

```text
mongodb://localhost:27017/
```

3. Click Connect.
4. Execute the application.
5. Create a bank account using Postman.
6. Refresh MongoDB Compass.
7. Verify the `bank_db` database and `bank` collection.

## 7. Database Document Structure

Each bank account is stored as a MongoDB document.

Example:

```json
{
    "_id": "MongoDB ObjectId",
    "account_holder": "Rahul",
    "account_type": "Savings",
    "balance": 50000,
    "branch": "Hyderabad"
}
```

Note: MongoDB automatically generates the `_id` field when a document is inserted.

The API converts `_id` into a string named `account_id` in its responses.

## 8. Pydantic Models

### BankAccount Model

Used for creating and completely replacing bank account records.

```python
class BankAccount(BaseModel):
    account_holder: str = Field(min_length=1)
    account_type: str
    balance: float = Field(ge=0)
    branch: str
```

Validations:

- `account_holder` must not be empty.
- `account_type` must be a string.
- `balance` must be greater than or equal to zero.
- `branch` must be a string.
- All four fields are mandatory.

### BankAccountUpdate Model

Used for partially updating account details.

```python
class BankAccountUpdate(BaseModel):
    account_holder: Optional[str] = None
    account_type: Optional[str] = None
    balance: Optional[float] = Field(default=None, ge=0)
    branch: Optional[str] = None
```

All fields are optional.

Only the fields supplied in the PATCH request are updated.

## 9. Helper Functions

### serialize_account()

Converts MongoDB documents into API-friendly JSON responses.

Main responsibilities:

- Converts MongoDB `_id` into a string.
- Renames `_id` to `account_id`.
- Converts BSON Decimal128 balances into Python float values when necessary.

### get_object_id()

Validates the account ID supplied in API requests.

Responsibilities:

- Checks whether the account ID is a valid MongoDB ObjectId.
- Converts valid string IDs into ObjectId.
- Returns HTTP 400 if the ID format is invalid.

## 10. API Endpoints

Base URL:

```text
http://127.0.0.1:8000
```

| No. | Method | Endpoint | Description |
|---|---|---|---|
| 1 | GET | `/` | Welcome message |
| 2 | GET | `/accounts` | Get all accounts |
| 3 | GET | `/accounts/{account_id}` | Get account by ID |
| 4 | POST | `/accounts` | Create account |
| 5 | PUT | `/accounts/{account_id}` | Replace entire account |
| 6 | PATCH | `/accounts/{account_id}` | Partially update account |
| 7 | DELETE | `/accounts/{account_id}` | Delete account |
| 8 | GET | `/accounts/search/{name}` | Search by account holder |
| 9 | GET | `/accounts/branch/{branch}` | Search by branch |
| 10 | GET | `/accounts/count` | Count total accounts |
| 11 | GET | `/accounts/total-balance` | Calculate total bank balance |
| 12 | GET | `/health` | Check application and database health |

**Total API endpoints: 12**

## 11. Complete Postman Testing

Start the application before testing the APIs.

### Step 1: Run the Application

```bash
uvicorn app:app --reload
```

Expected output:

```text
Uvicorn running on http://127.0.0.1:8000
```

### Step 2: Open Swagger Documentation

Open the following URL:

```text
http://127.0.0.1:8000/docs
```

Swagger UI provides an interactive interface to execute and test all API endpoints.

### Step 3: Configure Postman

1. Open Postman.
2. Click New HTTP Request.
3. Select the required HTTP method.
4. Enter the endpoint URL.
5. For POST, PUT, and PATCH, select Body.
6. Select raw.
7. Choose JSON.
8. Enter the request body.
9. Click Send.
10. Verify the response.

No authentication is implemented in the current application.

---

## 12. Detailed Postman API Testing

### API 1: Home – Welcome Message

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/
```

Expected Response:

```json
{
    "message": "Welcome to FastAPI MongoDB Bank Management API"
}
```

### API 2: Create Bank Account

**Method:** POST

**URL:**

```text
http://127.0.0.1:8000/accounts
```

**Headers:**

```text
Content-Type: application/json
```

**Body → raw → JSON:**

```json
{
    "account_holder": "Rahul",
    "account_type": "Savings",
    "balance": 50000,
    "branch": "Hyderabad"
}
```

Expected Response – HTTP 201:

```json
{
    "account_holder": "Rahul",
    "account_type": "Savings",
    "balance": 50000.0,
    "branch": "Hyderabad",
    "account_id": "GENERATED_MONGODB_OBJECT_ID"
}
```

MongoDB automatically generates the account ID.

Create additional records:

**Record 2:**

```json
{
    "account_holder": "Priya",
    "account_type": "Current",
    "balance": 75000,
    "branch": "Chennai"
}
```

**Record 3:**

```json
{
    "account_holder": "Arun",
    "account_type": "Savings",
    "balance": 25000,
    "branch": "Bangalore"
}
```

**Record 4:**

```json
{
    "account_holder": "Sneha",
    "account_type": "Salary",
    "balance": 90000,
    "branch": "Hyderabad"
}
```

**Record 5:**

```json
{
    "account_holder": "Kiran",
    "account_type": "Savings",
    "balance": 45000,
    "branch": "Mumbai"
}
```

Note: Save the generated account IDs for GET, PUT, PATCH, and DELETE testing.

### API 3: Get All Bank Accounts

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/accounts
```

Expected Response:

```json
[
    {
        "account_holder": "Rahul",
        "account_type": "Savings",
        "balance": 50000.0,
        "branch": "Hyderabad",
        "account_id": "GENERATED_ID"
    }
]
```

Returns all available bank account records.

### API 4: Get Account By ID

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/accounts/YOUR_ACCOUNT_ID
```

Replace `YOUR_ACCOUNT_ID` with the actual account ID returned by POST.

Expected Response:

```json
{
    "account_holder": "Rahul",
    "account_type": "Savings",
    "balance": 50000.0,
    "branch": "Hyderabad",
    "account_id": "YOUR_ACCOUNT_ID"
}
```

### API 5: Replace Entire Account – PUT

**Method:** PUT

**URL:**

```text
http://127.0.0.1:8000/accounts/YOUR_ACCOUNT_ID
```

**Body → raw → JSON:**

```json
{
    "account_holder": "Rahul Kumar",
    "account_type": "Current",
    "balance": 80000,
    "branch": "Bangalore"
}
```

Expected Response:

```json
{
    "account_holder": "Rahul Kumar",
    "account_type": "Current",
    "balance": 80000.0,
    "branch": "Bangalore",
    "account_id": "YOUR_ACCOUNT_ID"
}
```

**Important:** PUT replaces all four account fields. All fields are mandatory.

### API 6: Partial Account Update – PATCH

**Method:** PATCH

**URL:**

```text
http://127.0.0.1:8000/accounts/YOUR_ACCOUNT_ID
```

**Body → raw → JSON:**

```json
{
    "balance": 100000
}
```

Expected Response:

```json
{
    "account_holder": "Rahul Kumar",
    "account_type": "Current",
    "balance": 100000.0,
    "branch": "Bangalore",
    "account_id": "YOUR_ACCOUNT_ID"
}
```

Only the balance is updated. Other fields remain unchanged.

Additional PATCH examples:

Update account holder:

```json
{
    "account_holder": "Rahul Sharma"
}
```

Update branch:

```json
{
    "branch": "Chennai"
}
```

Update multiple fields:

```json
{
    "account_type": "Savings",
    "balance": 150000,
    "branch": "Hyderabad"
}
```

### API 7: Delete Bank Account

**Method:** DELETE

**URL:**

```text
http://127.0.0.1:8000/accounts/YOUR_ACCOUNT_ID
```

Expected Response:

```json
{
    "message": "Account deleted successfully"
}
```

The account is permanently deleted from the MongoDB collection.

### API 8: Search Account By Holder Name

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/accounts/search/rahul
```

Expected Response:

```json
[
    {
        "account_holder": "Rahul",
        "account_type": "Savings",
        "balance": 50000.0,
        "branch": "Hyderabad",
        "account_id": "GENERATED_ID"
    }
]
```

Features:

- Searches by account holder name.
- Case-insensitive search.
- Supports partial name matching using MongoDB regex.

For example:

```text
/accounts/search/rah
```

Can match Rahul.

### API 9: Search Accounts By Branch

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/accounts/branch/Hyderabad
```

Expected Response:

```json
[
    {
        "account_holder": "Rahul",
        "account_type": "Savings",
        "balance": 50000.0,
        "branch": "Hyderabad",
        "account_id": "GENERATED_ID"
    }
]
```

Features:

- Searches accounts by branch.
- Case-insensitive matching.
- Matches the complete branch name.

### API 10: Count Total Bank Accounts

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/accounts/count
```

Expected Response:

```json
{
    "total_accounts": 5
}
```

Returns the total number of documents available in the bank collection.

The actual count depends on your database records.

### API 11: Calculate Total Bank Balance

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/accounts/total-balance
```

Expected Response:

```json
{
    "total_balance": 285000.0
}
```

Example calculation:

```text
50000 + 75000 + 25000 + 90000 + 45000

Total Balance = 285000
```

This endpoint uses MongoDB aggregation with the `$group` and `$sum` operators.

The actual result depends on your stored records.

### API 12: Database Health Check

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/health
```

Expected Response:

```json
{
    "status": "healthy",
    "database": "connected"
}
```

If MongoDB is unavailable:

HTTP Status: 503

```json
{
    "detail": "MongoDB connection failed"
}
```

This endpoint checks the MongoDB connection using the ping command.

---

## 13. HTTP Status Codes

| Status Code | Meaning | Scenario |
|---|---|---|
| 200 | OK | Successful GET, PUT, PATCH, DELETE |
| 201 | Created | Account created successfully |
| 400 | Bad Request | Invalid account ID or no fields provided |
| 404 | Not Found | Account does not exist |
| 422 | Unprocessable Entity | Invalid request body or validation failure |
| 503 | Service Unavailable | MongoDB connection failed |

## 14. Error Handling and Validation Testing

### Test 1: Invalid Account ID

**Method:** GET

```text
http://127.0.0.1:8000/accounts/invalid123
```

Expected HTTP 400:

```json
{
    "detail": "Invalid account ID"
}
```

### Test 2: Account Not Found

**Method:** GET

```text
http://127.0.0.1:8000/accounts/000000000000000000000001
```

Expected HTTP 404:

```json
{
    "detail": "Account not found"
}
```

### Test 3: Negative Balance

**Method:** POST

```json
{
    "account_holder": "Ravi",
    "account_type": "Savings",
    "balance": -5000,
    "branch": "Hyderabad"
}
```

Expected HTTP 422 because the balance cannot be negative.

### Test 4: Empty Account Holder

**Method:** POST

```json
{
    "account_holder": "",
    "account_type": "Savings",
    "balance": 5000,
    "branch": "Hyderabad"
}
```

Expected HTTP 422 because the account holder must contain at least one character.

### Test 5: PATCH With Empty Body

**Method:** PATCH

**URL:**

```text
http://127.0.0.1:8000/accounts/YOUR_ACCOUNT_ID
```

**Body:**

```json
{}
```

Expected HTTP 400:

```json
{
    "detail": "No fields provided"
}
```

### Test 6: PATCH With Empty Account Holder

**Method:** PATCH

```json
{
    "account_holder": ""
}
```

Expected HTTP 422:

```json
{
    "detail": "Account holder cannot be empty"
}
```

### Test 7: Missing Required Fields

**Method:** POST

```json
{
    "account_holder": "Ravi",
    "balance": 5000
}
```

Expected HTTP 422 because `account_type` and `branch` are missing.

## 15. MongoDB Compass Verification

After performing CRUD operations in Postman, verify the database using MongoDB Compass.

Database:

```text
bank_db
```

Collection:

```text
bank
```

Useful MongoDB shell commands:

Show all databases:

```javascript
show dbs
```

Switch to bank database:

```javascript
use bank_db
```

Show collections:

```javascript
show collections
```

Display all bank records:

```javascript
db.bank.find()
```

Display records in formatted JSON:

```javascript
db.bank.find().pretty()
```

Count all records:

```javascript
db.bank.countDocuments()
```

Find accounts from Hyderabad:

```javascript
db.bank.find({ branch: "Hyderabad" })
```

Find Savings accounts:

```javascript
db.bank.find({ account_type: "Savings" })
```

Find accounts with balance greater than 50000:

```javascript
db.bank.find({ balance: { $gt: 50000 } })
```

Update an account:

```javascript
db.bank.updateOne(
    { account_holder: "Rahul" },
    { $set: { balance: 100000 } }
)
```

Delete an account:

```javascript
db.bank.deleteOne({ account_holder: "Rahul" })
```

## 16. Understanding CRUD Operations

CRUD stands for Create, Read, Update, and Delete.

| CRUD Operation | HTTP Method | MongoDB Method |
|---|---|---|
| Create | POST | insert_one() |
| Read | GET | find(), find_one() |
| Update | PUT | replace_one() |
| Partial Update | PATCH | update_one() |
| Delete | DELETE | delete_one() |

### Create

Creates a new bank account and inserts it into MongoDB.

### Read

Retrieves all accounts or a specific account using its ID.

### Update

PUT replaces the entire account document, while PATCH updates only the supplied fields.

### Delete

Removes an existing account document from MongoDB.

## 17. MongoDB Operations Used

| MongoDB Operation | Purpose |
|---|---|
| find() | Retrieve multiple documents |
| find_one() | Retrieve a single document |
| insert_one() | Insert one document |
| replace_one() | Replace an existing document |
| update_one() | Update selected fields |
| delete_one() | Delete one document |
| count_documents() | Count documents |
| aggregate() | Perform aggregation |
| `$group` | Group documents |
| `$sum` | Calculate total balance |
| `$regex` | Search using patterns |
| `$options: "i"` | Case-insensitive matching |

## 18. Complete Execution Workflow

Follow these steps to execute the application:

1. Install Python.
2. Install MongoDB Community Server.
3. Start MongoDB Server.
4. Open the project in VS Code.
5. Create a Python virtual environment.
6. Activate the virtual environment.
7. Install dependencies using `requirements.txt`.
8. Verify the MongoDB connection.
9. Execute `uvicorn app:app --reload`.
10. Open Swagger UI.
11. Test the APIs using Postman.
12. Verify inserted records in MongoDB Compass.
13. Perform GET, POST, PUT, PATCH, and DELETE operations.
14. Test search, count, total balance, and health-check endpoints.

## 19. Common Troubleshooting

### Problem 1: MongoDB Connection Failed

Possible reason: MongoDB Server is not running.

Solution:

- Start MongoDB Server.
- Verify port `27017`.
- Check the MongoDB connection string.

```text
mongodb://localhost:27017/
```

### Problem 2: Module Not Found

Example:

```text
ModuleNotFoundError: No module named 'fastapi'
```

Solution:

```bash
pip install -r requirements.txt
```

### Problem 3: Address Already in Use

Possible reason: Port 8000 is already being used.

Solution:

```bash
uvicorn app:app --reload --port 8001
```

Open:

```text
http://127.0.0.1:8001/docs
```

### Problem 4: Invalid Account ID

Ensure that the account ID is copied correctly from the POST response or MongoDB document.

### Problem 5: Postman 422 Error

Check:

- Body is selected as raw.
- JSON is selected.
- Required fields are present.
- Field names are correct.
- Balance is a valid non-negative number.

## 20. Important Notes and Limitations

- MongoDB runs locally using the default port `27017`.
- The database and collection are created automatically when required.
- Account IDs are generated by MongoDB.
- PUT requires all account fields.
- PATCH supports partial updates.
- Account balances are represented as floating-point values in the current Pydantic models.
- Decimal128 conversion is included in the serialization and aggregation helpers, but new account balances are currently inserted as Python floats.
- The application does not currently implement authentication or authorization.
- The current application does not implement pagination.
- This is a learning project and should not be used as a production banking system without additional security, financial precision, transaction, and audit controls.

## 21. Future Enhancements

- JWT authentication and authorization.
- Role-based access control.
- Account transaction management.
- Deposit and withdrawal operations.
- Transfer money between accounts.
- Pagination and sorting.
- Advanced filtering.
- Logging and monitoring.
- Environment-based configuration.
- Docker deployment.
- Cloud MongoDB Atlas integration.
- Automated unit and integration testing.

## 22. Learning Outcomes

After completing this project, you will understand:

1. How to create REST APIs using FastAPI.
2. How to connect Python applications with MongoDB.
3. How to perform CRUD operations.
4. How to use Pydantic models for validation.
5. How to work with MongoDB ObjectId.
6. How to implement GET, POST, PUT, PATCH, and DELETE methods.
7. How to use MongoDB aggregation pipelines.
8. How to search documents using regex.
9. How to handle HTTP exceptions.
10. How to test APIs using Postman.
11. How to visualize database records using MongoDB Compass.
12. How to generate interactive API documentation using Swagger UI.

## 23. Conclusion

The Bank Management API demonstrates the integration of FastAPI with MongoDB to build a RESTful backend application.

It covers essential backend development concepts, including API creation, database connectivity, data validation, CRUD operations, searching, aggregation, exception handling, and API testing.

This project provides a practical foundation for developing scalable Python backend applications using FastAPI and MongoDB.

---

**Project:** Bank Management API

**Backend:** Python + FastAPI

**Database:** MongoDB

**Testing:** Postman + Swagger UI

**Database Visualization:** MongoDB Compass

**Version:** 1.0.0

**Happy Coding! 🚀**