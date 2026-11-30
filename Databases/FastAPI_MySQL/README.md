# 🏦 Bank Management API – FastAPI & MySQL

## 1. Project Overview

The **Bank Management API** is a RESTful backend application developed using Python, FastAPI, and MySQL.

This project demonstrates how to build a complete CRUD-based REST API with relational database integration.

The application provides functionalities to create bank accounts, retrieve account details, replace existing records, partially update account information, delete accounts, search accounts by holder name, branch, and account type, count total accounts, and calculate the total bank balance.

It also includes database health checks, input validation, exception handling, and API documentation using Swagger UI.

## 2. Technologies Used

| Technology | Purpose |
|---|---|
| Python | Backend programming language |
| FastAPI | REST API framework |
| MySQL | Relational database |
| MySQL Connector/Python | MySQL connectivity |
| Pydantic | Request data validation |
| Uvicorn | ASGI server |
| Postman | API testing |
| MySQL Workbench | Database management |
| Swagger UI | Interactive API documentation |
| Git & GitHub | Version control |

## 3. Project Structure

```text
FastAPI-MySQL-Bank-Management/
│
├── app.py
├── requirements.txt
├── .gitignore
└── README.md
```

### File Description

- `app.py` – Contains the FastAPI application, database configuration, Pydantic models, helper functions, and API endpoints.
- `requirements.txt` – Contains the Python dependencies required to execute the application.
- `.gitignore` – Prevents unnecessary files and sensitive configuration files from being committed.
- `README.md` – Complete project documentation.

## 4. Prerequisites

Install the following software:

1. Python 3.10 or above.
2. MySQL Community Server.
3. MySQL Workbench.
4. Visual Studio Code or PyCharm.
5. Postman.
6. Git (optional).

## 5. Create Python Virtual Environment

Open the terminal inside the project directory.

### Step 1: Create Virtual Environment

```bash
python -m venv .venv
```

### Step 2: Activate Virtual Environment

Windows CMD:

```bash
.venv\Scripts\activate
```

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Git Bash:

```bash
source .venv/Scripts/activate
```

### Step 3: Install Dependencies

Create a `requirements.txt` file:

```text
fastapi
uvicorn
mysql-connector-python
pydantic
```

Install all dependencies:

```bash
pip install -r requirements.txt
```

Verify installed packages:

```bash
pip list
```

## 6. MySQL Database Configuration

### Step 1: Open MySQL Workbench

1. Open MySQL Workbench.
2. Connect to your local MySQL Server.
3. Open a new SQL query tab.

### Step 2: Create Database

Execute:

```sql
CREATE DATABASE bank_db;
```

### Step 3: Select Database

```sql
USE bank_db;
```

### Step 4: Create Bank Table

Execute the following SQL query:

```sql
CREATE TABLE bank (
    account_id INT AUTO_INCREMENT PRIMARY KEY,
    account_holder VARCHAR(100) NOT NULL,
    account_type VARCHAR(50) NOT NULL,
    balance DECIMAL(15,2) NOT NULL,
    branch VARCHAR(100) NOT NULL
);
```

### Step 5: Insert Sample Records

```sql
INSERT INTO bank
(account_holder, account_type, balance, branch)
VALUES
('Rahul', 'Savings', 50000.00, 'Hyderabad'),
('Priya', 'Current', 75000.00, 'Chennai'),
('Arun', 'Savings', 25000.00, 'Bangalore'),
('Sneha', 'Salary', 90000.00, 'Hyderabad'),
('Kiran', 'Savings', 45000.00, 'Mumbai'),
('Vijay', 'Current', 120000.00, 'Delhi'),
('Anjali', 'Savings', 65000.00, 'Pune'),
('Ramesh', 'Salary', 85000.00, 'Hyderabad'),
('Divya', 'Current', 110000.00, 'Chennai'),
('Suresh', 'Savings', 35000.00, 'Bangalore');
```

### Step 6: Verify Inserted Records

```sql
SELECT * FROM bank;
```

### Step 7: Count Total Records

```sql
SELECT COUNT(*) FROM bank;
```

Expected result:

```text
10
```

## 7. MySQL Database Configuration in Python

The application connects to MySQL using the following configuration:

```python
DB_CONFIG = {
    "host": "localhost",
    "user": "root",
    "password": "YOUR_MYSQL_PASSWORD",
    "database": "bank_db"
}
```

### Configuration Explanation

| Parameter | Description |
|---|---|
| host | MySQL server hostname |
| user | MySQL username |
| password | MySQL user password |
| database | Database name |

**Important:** Replace `YOUR_MYSQL_PASSWORD` with your actual MySQL password.

For production applications, use environment variables instead of hardcoding database credentials.

## 8. Database Connection Function

```python
def get_connection():
    try:
        return mysql.connector.connect(**DB_CONFIG)
    except Error as e:
        raise HTTPException(
            status_code=503,
            detail=f"Database connection failed: {str(e)}"
        )
```

### Explanation

- Establishes a connection between FastAPI and MySQL.
- Uses the `mysql.connector.connect()` method.
- Passes database configuration using `**DB_CONFIG`.
- Handles database connection errors.
- Returns HTTP 503 if the database connection fails.

Each API endpoint obtains its own database connection and closes it in a `finally` block.

## 9. Pydantic Models

Pydantic models validate incoming API request data.

### 9.1 BankAccount Model

Used for creating and completely replacing bank account records.

```python
class BankAccount(BaseModel):
    account_holder: str = Field(min_length=1, max_length=100)
    account_type: str = Field(min_length=1, max_length=50)
    balance: float = Field(ge=0)
    branch: str = Field(min_length=1, max_length=100)
```

Validation rules:

| Field | Validation |
|---|---|
| account_holder | Minimum 1 and maximum 100 characters |
| account_type | Minimum 1 and maximum 50 characters |
| balance | Must be greater than or equal to zero |
| branch | Minimum 1 and maximum 100 characters |

All fields are mandatory.

### 9.2 BankAccountUpdate Model

Used for PATCH operations.

```python
class BankAccountUpdate(BaseModel):
    account_holder: Optional[str] = Field(default=None, min_length=1, max_length=100)
    account_type: Optional[str] = Field(default=None, min_length=1, max_length=50)
    balance: Optional[float] = Field(default=None, ge=0)
    branch: Optional[str] = Field(default=None, min_length=1, max_length=100)
```

All fields are optional.

Only the fields supplied in the request are updated.

Additional validation prevents explicitly supplied null values from being saved.

## 10. Helper Function – serialize_account()

```python
def serialize_account(account):
    if account and isinstance(account.get("balance"), Decimal):
        account["balance"] = float(account["balance"])
    return account
```

### Purpose

MySQL DECIMAL values are returned as Python Decimal objects.

JSON responses need JSON-compatible values.

This function converts Decimal balance values into float values before returning account details.

## 11. API Endpoints Overview

Base URL:

```text
http://127.0.0.1:8000
```

The application contains 13 API endpoints.

| No. | HTTP Method | Endpoint | Description |
|---|---|---|---|
| 1 | GET | `/` | Welcome message |
| 2 | GET | `/health` | Database health check |
| 3 | GET | `/accounts` | Get all accounts |
| 4 | GET | `/accounts/{account_id}` | Get account by ID |
| 5 | POST | `/accounts` | Create bank account |
| 6 | PUT | `/accounts/{account_id}` | Replace entire account |
| 7 | PATCH | `/accounts/{account_id}` | Partially update account |
| 8 | DELETE | `/accounts/{account_id}` | Delete account |
| 9 | GET | `/accounts/search/{name}` | Search by account holder |
| 10 | GET | `/accounts/branch/{branch}` | Search by branch |
| 11 | GET | `/accounts/count` | Count total accounts |
| 12 | GET | `/accounts/total-balance` | Calculate total balance |
| 13 | GET | `/accounts/type/{account_type}` | Search by account type |

## 12. Run the FastAPI Application

Execute the following command:

```bash
uvicorn app:app --reload
```

Expected output:

```text
Uvicorn running on http://127.0.0.1:8000
```

Open Swagger documentation:

```text
http://127.0.0.1:8000/docs
```

Alternative ReDoc documentation:

```text
http://127.0.0.1:8000/redoc
```

## 13. Complete Postman API Testing

Base URL:

```text
http://127.0.0.1:8000
```

For POST, PUT, and PATCH requests:

1. Open Postman.
2. Select the HTTP method.
3. Enter the API URL.
4. Select Body.
5. Select raw.
6. Choose JSON.
7. Enter the JSON request body.
8. Click Send.
9. Verify the response.

### API 1: Home API

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/
```

Expected Response:

```json
{
    "message": "Welcome to FastAPI MySQL Bank Management API"
}
```

### API 2: Health Check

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

This endpoint executes:

```sql
SELECT 1;
```

It verifies whether the MySQL database connection is working.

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
        "account_id": 1,
        "account_holder": "Rahul",
        "account_type": "Savings",
        "balance": 50000.0,
        "branch": "Hyderabad"
    },
    {
        "account_id": 2,
        "account_holder": "Priya",
        "account_type": "Current",
        "balance": 75000.0,
        "branch": "Chennai"
    }
]
```

Returns all bank account records ordered by account ID.

### API 4: Get Account By ID

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/accounts/1
```

Expected Response:

```json
{
    "account_id": 1,
    "account_holder": "Rahul",
    "account_type": "Savings",
    "balance": 50000.0,
    "branch": "Hyderabad"
}
```

If the account does not exist:

HTTP 404:

```json
{
    "detail": "Account not found"
}
```

### API 5: Create Bank Account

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
    "account_holder": "Mahesh",
    "account_type": "Savings",
    "balance": 60000,
    "branch": "Hyderabad"
}
```

Expected Response – HTTP 201:

```json
{
    "message": "Account created successfully",
    "account_id": 11
}
```

MySQL automatically generates the account ID using AUTO_INCREMENT.

Additional sample records:

**Record 2:**

```json
{
    "account_holder": "Kavya",
    "account_type": "Current",
    "balance": 85000,
    "branch": "Chennai"
}
```

**Record 3:**

```json
{
    "account_holder": "Manoj",
    "account_type": "Salary",
    "balance": 45000,
    "branch": "Bangalore"
}
```

### API 6: Replace Account – PUT

**Method:** PUT

**URL:**

```text
http://127.0.0.1:8000/accounts/1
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
    "message": "Account replaced successfully"
}
```

**Important:** PUT updates all four account fields. All fields are mandatory.

If account ID 1 does not exist, the API returns HTTP 404.

### API 7: Partial Update – PATCH

**Method:** PATCH

**URL:**

```text
http://127.0.0.1:8000/accounts/1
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
    "message": "Account updated successfully"
}
```

Only the balance field is updated.

Other fields remain unchanged.

Additional PATCH examples:

Update account holder:

```json
{
    "account_holder": "Rahul Sharma"
}
```

Update account type:

```json
{
    "account_type": "Savings"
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
    "account_holder": "Rahul Kumar",
    "account_type": "Salary",
    "balance": 150000,
    "branch": "Hyderabad"
}
```

### API 8: Delete Bank Account

**Method:** DELETE

**URL:**

```text
http://127.0.0.1:8000/accounts/1
```

Expected Response:

```json
{
    "message": "Account deleted successfully"
}
```

If the account does not exist:

HTTP 404:

```json
{
    "detail": "Account not found"
}
```

### API 9: Search By Account Holder Name

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/accounts/search/Rahul
```

Expected Response:

```json
[
    {
        "account_id": 1,
        "account_holder": "Rahul",
        "account_type": "Savings",
        "balance": 50000.0,
        "branch": "Hyderabad"
    }
]
```

Uses the MySQL LIKE operator.

The search supports partial matching.

Example:

```text
/accounts/search/Rah
```

Can return Rahul.

### API 10: Search By Branch

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/accounts/branch/Hyderabad
```

Expected Response:

```json
[
    {
        "account_id": 1,
        "account_holder": "Rahul",
        "account_type": "Savings",
        "balance": 50000.0,
        "branch": "Hyderabad"
    }
]
```

Uses the SQL LIKE operator.

Note: The current implementation passes the complete branch name without wildcard characters, so it performs a full-value match. Case sensitivity depends on the MySQL column collation.

### API 11: Count Total Accounts

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/accounts/count
```

Expected Response:

```json
{
    "total_accounts": 10
}
```

Uses:

```sql
SELECT COUNT(*) FROM bank;
```

Returns the total number of records in the bank table.

### API 12: Calculate Total Bank Balance

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/accounts/total-balance
```

Expected Response:

```json
{
    "total_balance": 700000.0
}
```

Uses:

```sql
SELECT COALESCE(SUM(balance), 0) FROM bank;
```

`SUM()` calculates the total balance.

`COALESCE()` returns zero when the table contains no records.

The actual response depends on the data in your database.

### API 13: Search By Account Type

**Method:** GET

**URL:**

```text
http://127.0.0.1:8000/accounts/type/Savings
```

Expected Response:

```json
[
    {
        "account_id": 1,
        "account_holder": "Rahul",
        "account_type": "Savings",
        "balance": 50000.0,
        "branch": "Hyderabad"
    }
]
```

Retrieves all accounts belonging to the specified account type.

Supported examples:

```text
/accounts/type/Savings
/accounts/type/Current
/accounts/type/Salary
```

## 14. Complete API Testing Checklist

| No. | Test Scenario | Expected Result |
|---|---|---|
| 1 | Home API | HTTP 200 |
| 2 | Health Check | HTTP 200 |
| 3 | Get All Accounts | HTTP 200 |
| 4 | Get Account By ID | HTTP 200 |
| 5 | Create Account | HTTP 201 |
| 6 | Replace Account | HTTP 200 |
| 7 | Partial Update | HTTP 200 |
| 8 | Delete Account | HTTP 200 |
| 9 | Search By Name | HTTP 200 |
| 10 | Search By Branch | HTTP 200 |
| 11 | Count Accounts | HTTP 200 |
| 12 | Total Balance | HTTP 200 |
| 13 | Search By Account Type | HTTP 200 |

## 15. Error Handling and Validation Testing

### Test 1: Account Not Found

**Method:** GET

```text
http://127.0.0.1:8000/accounts/99999
```

Expected HTTP 404:

```json
{
    "detail": "Account not found"
}
```

### Test 2: Negative Balance

**Method:** POST

```json
{
    "account_holder": "Ravi",
    "account_type": "Savings",
    "balance": -5000,
    "branch": "Hyderabad"
}
```

Expected HTTP 422.

Reason: Balance must be greater than or equal to zero.

### Test 3: Empty Account Holder

**Method:** POST

```json
{
    "account_holder": "",
    "account_type": "Savings",
    "balance": 5000,
    "branch": "Hyderabad"
}
```

Expected HTTP 422.

Reason: Account holder must contain at least one character.

### Test 4: Missing Required Fields

**Method:** POST

```json
{
    "account_holder": "Ravi",
    "balance": 5000
}
```

Expected HTTP 422.

Reason: `account_type` and `branch` are mandatory.

### Test 5: PATCH With Empty Body

**Method:** PATCH

```json
{}
```

Expected HTTP 400:

```json
{
    "detail": "Please provide at least one field to update"
}
```

### Test 6: PATCH With Null Values

**Method:** PATCH

```json
{
    "account_holder": null
}
```

Expected HTTP 422:

```json
{
    "detail": "Update values cannot be null"
}
```

### Test 7: PATCH With Negative Balance

**Method:** PATCH

```json
{
    "balance": -1000
}
```

Expected HTTP 422 because the balance cannot be negative.

### Test 8: Database Connection Failure

Stop the MySQL Server and execute an API that needs the database.

Expected HTTP 503:

```json
{
    "detail": "Database connection failed: ..."
}
```

The actual error message depends on the MySQL connector.

## 16. MySQL SQL Queries for Practice

Select the database:

```sql
USE bank_db;
```

Get all records:

```sql
SELECT * FROM bank;
```

Get account by ID:

```sql
SELECT * FROM bank WHERE account_id = 1;
```

Search account holder:

```sql
SELECT * FROM bank
WHERE account_holder LIKE '%Rahul%';
```

Search by branch:

```sql
SELECT * FROM bank
WHERE branch = 'Hyderabad';
```

Search by account type:

```sql
SELECT * FROM bank
WHERE account_type = 'Savings';
```

Find accounts with balance greater than 50000:

```sql
SELECT * FROM bank
WHERE balance > 50000;
```

Count total accounts:

```sql
SELECT COUNT(*) FROM bank;
```

Calculate total balance:

```sql
SELECT COALESCE(SUM(balance), 0)
FROM bank;
```

Find maximum balance:

```sql
SELECT MAX(balance) FROM bank;
```

Find minimum balance:

```sql
SELECT MIN(balance) FROM bank;
```

Find average balance:

```sql
SELECT AVG(balance) FROM bank;
```

Update account:

```sql
UPDATE bank
SET balance = 100000
WHERE account_id = 1;
```

Delete account:

```sql
DELETE FROM bank
WHERE account_id = 1;
```

Display accounts in descending balance order:

```sql
SELECT * FROM bank
ORDER BY balance DESC;
```

## 17. MySQL Operations Used in Python

| Python / SQL Operation | Purpose |
|---|---|
| `mysql.connector.connect()` | Establish MySQL connection |
| `cursor()` | Create database cursor |
| `cursor(dictionary=True)` | Return records as dictionaries |
| `execute()` | Execute SQL statements |
| `fetchone()` | Retrieve one record |
| `fetchall()` | Retrieve multiple records |
| `lastrowid` | Retrieve newly generated ID |
| `rowcount` | Get affected row count |
| `commit()` | Save database changes |
| `close()` | Close database connection |
| `INSERT INTO` | Insert records |
| `SELECT` | Retrieve records |
| `UPDATE` | Modify records |
| `DELETE` | Remove records |
| `LIKE` | Search matching text |
| `COUNT()` | Count records |
| `SUM()` | Calculate total |
| `COALESCE()` | Handle NULL results |

## 18. CRUD Operations Explanation

CRUD represents four fundamental database operations.

| Operation | HTTP Method | SQL Statement | Purpose |
|---|---|---|---|
| Create | POST | INSERT | Add new account |
| Read | GET | SELECT | Retrieve account details |
| Update | PUT | UPDATE | Replace all account fields |
| Partial Update | PATCH | UPDATE | Modify selected fields |
| Delete | DELETE | DELETE | Remove account |

### Create – POST

Inserts a new bank account into the MySQL database.

### Read – GET

Retrieves all accounts or a specific account using its ID.

### Update – PUT

Replaces all account fields with the supplied values.

### Partial Update – PATCH

Updates only the fields supplied in the request.

### Delete – DELETE

Permanently deletes the specified account from the database.

## 19. HTTP Status Codes

| Status Code | Meaning | Scenario |
|---|---|---|
| 200 | OK | Successful GET, PUT, PATCH, DELETE |
| 201 | Created | Account created successfully |
| 400 | Bad Request | Empty PATCH request |
| 404 | Not Found | Account does not exist |
| 422 | Unprocessable Entity | Request validation failure |
| 503 | Service Unavailable | Database connection failure |

## 20. Common Troubleshooting

### Problem 1: MySQL Connection Failed

Possible reasons:

- MySQL Server is not running.
- Incorrect username or password.
- Wrong database name.
- MySQL Server is using a different port.

Solution:

1. Start MySQL Server.
2. Verify the MySQL username.
3. Verify the password.
4. Confirm that `bank_db` exists.
5. Check the MySQL server port.

### Problem 2: Module Not Found

Example:

```text
ModuleNotFoundError: No module named 'mysql'
```

Solution:

```bash
pip install mysql-connector-python
```

Install all packages:

```bash
pip install -r requirements.txt
```

### Problem 3: Port 8000 Already in Use

Execute:

```bash
uvicorn app:app --reload --port 8001
```

Open:

```text
http://127.0.0.1:8001/docs
```

### Problem 4: HTTP 422 Error

Check:

- JSON format.
- Required fields.
- Correct field names.
- Balance should not be negative.
- Field length restrictions.

### Problem 5: Table Does Not Exist

Execute:

```sql
USE bank_db;

SHOW TABLES;
```

If the bank table does not exist, execute the CREATE TABLE statement provided in this README.

## 21. .gitignore Configuration

Create a `.gitignore` file:

```gitignore
# Virtual Environment
.venv/
venv/

# Python Cache
__pycache__/
*.pyc

# Environment Variables
.env

# IDE Settings
.vscode/
.idea/

# Operating System
.DS_Store
Thumbs.db
```

**Important:** Never commit database passwords, API keys, or other credentials to GitHub.

## 22. Future Enhancements

The following features can be added in future versions:

- JWT authentication.
- Role-based authorization.
- Deposit and withdrawal APIs.
- Fund transfer between accounts.
- Transaction history.
- Pagination and sorting.
- Advanced search and filtering.
- Environment variable configuration.
- Database connection pooling.
- Logging and monitoring.
- Automated unit testing.
- Docker containerization.
- Cloud deployment.

## 23. Learning Outcomes

After completing this project, you will understand:

1. How to build REST APIs using FastAPI.
2. How to integrate Python with MySQL.
3. How to create relational databases and tables.
4. How to perform CRUD operations.
5. How to use Pydantic models.
6. How to validate API request data.
7. How to use MySQL Connector/Python.
8. How to execute parameterized SQL queries.
9. How to retrieve records using SELECT.
10. How to insert records using INSERT.
11. How to update records using UPDATE.
12. How to delete records using DELETE.
13. How to use SQL aggregate functions.
14. How to implement dynamic PATCH updates.
15. How to handle database exceptions.
16. How to test APIs using Postman.
17. How to use Swagger UI.
18. How to manage MySQL databases using Workbench.

## 24. Project Execution Summary

Follow this execution order:

1. Install Python.
2. Install MySQL Community Server.
3. Install MySQL Workbench.
4. Start MySQL Server.
5. Create `bank_db`.
6. Create the `bank` table.
7. Insert sample records.
8. Open the project in VS Code.
9. Create a virtual environment.
10. Activate the virtual environment.
11. Install dependencies.
12. Configure MySQL username and password in `app.py`.
13. Run the FastAPI application.
14. Open Swagger UI.
15. Test all 13 APIs using Postman.
16. Verify database records using MySQL Workbench.

## 25. Conclusion

The Bank Management API demonstrates how to build a complete RESTful backend application using Python, FastAPI, and MySQL.

It covers essential backend development concepts, including database connectivity, CRUD operations, SQL queries, data validation, partial updates, searching, aggregation, exception handling, and API testing.

This project provides a strong practical foundation for developing Python backend applications using relational databases.

---

## Project Information

| Property | Details |
|---|---|
| Project Name | Bank Management API |
| Programming Language | Python |
| Backend Framework | FastAPI |
| Database | MySQL |
| Database Connector | MySQL Connector/Python |
| API Testing | Postman |
| API Documentation | Swagger UI |
| Database Management | MySQL Workbench |
| Version | 1.0.0 |

**Happy Coding! 🚀**

*Learn • Build • Test • Deploy*