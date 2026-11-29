




Bank Management REST API
A Flask-based REST API for managing bank accounts using Python, MySQL, and JSON. The application supports account creation, retrieval, full and partial updates, deletion, searching, and account summary operations.

1. Project Overview
This project exposes HTTP endpoints that perform CRUD (Create, Read, Update, Delete) operations on a MySQL bank table.

Features
Welcome/status endpoint
Retrieve all bank accounts
Retrieve one account using its ID
Create a bank account
Replace all account details using PUT
Update selected account fields using PATCH
Delete an account
Search accounts by account-holder name
Filter accounts by branch
Get the total number of accounts
Get the combined balance of all accounts
Validate request fields and balance values
Return JSON responses with HTTP status codes
2. Technologies Used
Technology	Purpose
Python	Application programming language
Flask	REST API framework
MySQL	Relational database
mysql-connector-python	Python-to-MySQL connection
Postman	API testing
JSON	API request and response format
3. Project Structure
Bank-Management-API/
│
├── app.py
├── requirements.txt
└── README.md
app.py — Flask application, database connection, validation, and API routes.
requirements.txt — Python package dependencies.
README.md — Project documentation and API/Postman testing guide.
4. Prerequisites
Install the following before running the project:

Python 3.9 or later
MySQL Server
MySQL Workbench (optional, for running SQL commands)
Postman
Git (optional)
Check Python and pip:

python --version
pip --version
5. Create the MySQL Database and Table
Open MySQL Workbench or the MySQL command-line client and execute:

CREATE DATABASE bank_db;

USE bank_db;

CREATE TABLE bank (
    account_id INT AUTO_INCREMENT PRIMARY KEY,
    account_holder VARCHAR(100) NOT NULL,
    account_type VARCHAR(50) NOT NULL,
    balance DECIMAL(12, 2) NOT NULL,
    branch VARCHAR(100) NOT NULL
);
The table contains these columns:

Column	Data type	Description
account_id	INT	Auto-increment primary key
account_holder	VARCHAR(100)	Account holder's name
account_type	VARCHAR(50)	Type of bank account
balance	DECIMAL(12,2)	Account balance
branch	VARCHAR(100)	Branch name
The application code expects a database named bank_db and a table named bank with these columns.

Optional: Insert sample records
Run this after creating the table:

INSERT INTO bank (account_holder, account_type, balance, branch)
VALUES
('Surya', 'Savings', 25000.00, 'Hyderabad'),
('Rahul', 'Current', 50000.00, 'Bangalore'),
('Priya', 'Savings', 35000.50, 'Chennai'),
('Anil', 'Salary', 42000.00, 'Hyderabad'),
('Kavya', 'Savings', 18000.75, 'Mumbai');
Verify the records:

SELECT * FROM bank;
If you already have a bank_db database or bank table, inspect its structure before running the CREATE statements. Do not create duplicate objects unnecessarily.

6. Configure the MySQL Connection
The get_connection() function in app.py connects to MySQL using:

Host: localhost
User: root
Database: bank_db
Password: your own MySQL password
Important security note: The supplied source code contains a hard-coded database password. Do not publish that password in this README or commit it to GitHub. Replace it with your own local credential and preferably read it from an environment variable. For example:

import os
import mysql.connector

def get_connection():
    return mysql.connector.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASSWORD"),
        database=os.getenv("DB_NAME", "bank_db")
    )
Set the environment variables in the terminal before starting the app. In Windows Command Prompt:

set DB_HOST=localhost
set DB_USER=root
set DB_PASSWORD=your_mysql_password
set DB_NAME=bank_db
If you keep the original hard-coded connection function for local practice, ensure its password matches your MySQL account and never share that version publicly.

7. Install Python Dependencies
Create and move into the project folder:

mkdir Bank-Management-API
cd Bank-Management-API
Create a virtual environment:

python -m venv venv
Activate it on Windows Command Prompt:

venv\Scripts\activate
Activate it in Git Bash:

source venv/Scripts/activate
Create requirements.txt with:

Flask
mysql-connector-python
Install dependencies:

python -m pip install --upgrade pip
pip install -r requirements.txt
You can also install the packages directly:

pip install Flask mysql-connector-python
8. Run the Flask Application
Make sure:

MySQL Server is running.
The bank_db database exists.
The bank table exists with the expected columns.
The database credentials in app.py are correct.
The virtual environment is activated and dependencies are installed.
Start the application:

python app.py
The supplied code starts Flask on port 5000 with debug mode enabled.

Base URL:

http://127.0.0.1:5000
Keep the terminal running while testing in Postman. Press Ctrl + C to stop the server.

Debug mode is suitable only for local development. Do not run a debug server in production.

9. API Base URL and Common Postman Settings
For all examples below, use:

http://127.0.0.1:5000
For requests with a JSON body:

Open Postman.
Select the required HTTP method.
Enter the request URL.
Open Body.
Select raw.
Select JSON from the format dropdown.
Enter the JSON object.
Click Send.
Postman should send this header for JSON requests:

Content-Type: application/json
The API expects a JSON object for POST, PUT, and PATCH. Do not send form-data or x-www-form-urlencoded for these endpoints.

10. API Endpoint Summary
#	Method	Endpoint	Purpose
1	GET	/	Check API status
2	GET	/accounts	Get all accounts
3	GET	/accounts/<account_id>	Get one account by ID
4	POST	/accounts	Create an account
5	PUT	/accounts/<account_id>	Replace all account fields
6	PATCH	/accounts/<account_id>	Update selected account fields
7	DELETE	/accounts/<account_id>	Delete an account
8	GET	/accounts/search/<name>	Search by account-holder name
9	GET	/accounts/branch/<branch>	Filter by exact branch
10	GET	/accounts/count	Get total account count
11	GET	/accounts/total-balance	Get total balance
Replace <account_id>, <name>, and <branch> with actual values. For example, use /accounts/1.

11. Complete Postman Testing
Test 1: Check API Status
Method: GET

URL:

http://127.0.0.1:5000/
No request body is required.

Expected status: 200 OK

Expected response:

{
    "message": "Welcome to Bank Management API",
    "status": "Running"
}
Test 2: Get All Accounts
Method: GET

URL:

http://127.0.0.1:5000/accounts
No request body is required.

Expected status: 200 OK

Example response:

[
    {
        "account_id": 1,
        "account_holder": "Surya",
        "account_type": "Savings",
        "balance": "25000.00",
        "branch": "Hyderabad"
    },
    {
        "account_id": 2,
        "account_holder": "Rahul",
        "account_type": "Current",
        "balance": "50000.00",
        "branch": "Bangalore"
    }
]
The actual records and balance representation depend on the database data and MySQL connector.

Test 3: Get Account by ID
Method: GET

URL:

http://127.0.0.1:5000/accounts/1
No request body is required.

Expected status when found: 200 OK

Example response:

{
    "account_id": 1,
    "account_holder": "Surya",
    "account_type": "Savings",
    "balance": "25000.00",
    "branch": "Hyderabad"
}
For an ID that does not exist, expected status: 404 Not Found

{
    "message": "Account not found"
}
Test 4: Create a New Account
Method: POST

URL:

http://127.0.0.1:5000/accounts
Header:

Content-Type: application/json
Body → raw → JSON:

{
    "account_holder": "Arjun",
    "account_type": "Savings",
    "balance": 30000.50,
    "branch": "Hyderabad"
}
All four fields are required.

Expected status: 201 Created

Example response:

{
    "message": "Account created successfully",
    "account_id": 6
}
The returned account_id is generated by MySQL. Your ID may be different.

Verify the new record:

GET http://127.0.0.1:5000/accounts/6
Use the actual ID returned by your POST response.

Test 5: Update Complete Account Using PUT
PUT requires all four account fields. It replaces the account's supplied field values.

Method: PUT

URL:

http://127.0.0.1:5000/accounts/6
Replace 6 with an existing account ID.

Header:

Content-Type: application/json
Body → raw → JSON:

{
    "account_holder": "Arjun Kumar",
    "account_type": "Current",
    "balance": 45000.00,
    "branch": "Bangalore"
}
Expected status when the database reports an affected row: 200 OK

{
    "message": "Account updated successfully"
}
If no row is affected, the supplied code returns 404 Not Found:

{
    "message": "Account not found or no changes made"
}
Note: The code uses MySQL cursor rowcount. Depending on MySQL connector behavior, an update that does not change any values may return zero and produce the above 404 response even if the account exists.

Test 6: Partial Update Using PATCH
PATCH updates only the fields included in the JSON body. At least one allowed field must be supplied.

Method: PATCH

URL:

http://127.0.0.1:5000/accounts/6
Header:

Content-Type: application/json
Body → raw → JSON:

{
    "balance": 60000.00
}
Expected status when the database reports an affected row: 200 OK

{
    "message": "Account partially updated successfully"
}
You can also update multiple selected fields:

{
    "account_type": "Savings",
    "branch": "Chennai"
}
You do not need to send the other fields for PATCH.

If no row is affected, the code returns:

{
    "message": "Account not found or no changes made"
}
with status 404 Not Found.

Test 7: Delete an Account
Method: DELETE

URL:

http://127.0.0.1:5000/accounts/6
Replace 6 with the ID you want to delete.

No request body is required.

Expected status when deleted: 200 OK

{
    "message": "Account deleted successfully"
}
If the account ID does not exist:

Expected status: 404 Not Found

{
    "message": "Account not found"
}
Verify deletion by sending:

GET http://127.0.0.1:5000/accounts/6
The expected response is 404 Not Found.

Test 8: Search Accounts by Account-Holder Name
Method: GET

URL:

http://127.0.0.1:5000/accounts/search/Surya
No request body is required.

Expected status: 200 OK

Example response:

[
    {
        "account_id": 1,
        "account_holder": "Surya",
        "account_type": "Savings",
        "balance": "25000.00",
        "branch": "Hyderabad"
    }
]
The search uses SQL LIKE with a wildcard before and after the supplied name. It can therefore return partial-name matches. If no matching accounts exist, it returns an empty array:

[]
Test 9: Get Accounts by Branch
Method: GET

URL:

http://127.0.0.1:5000/accounts/branch/Hyderabad
No request body is required.

Expected status: 200 OK

Example response:

[
    {
        "account_id": 1,
        "account_holder": "Surya",
        "account_type": "Savings",
        "balance": "25000.00",
        "branch": "Hyderabad"
    }
]
This endpoint checks for an exact branch match. If no accounts match, it returns [].

Test 10: Get Total Account Count
Method: GET

URL:

http://127.0.0.1:5000/accounts/count
No request body is required.

Expected status: 200 OK

Example response:

{
    "total_accounts": 5
}
The count depends on the current number of rows in the bank table.

Test 11: Get Total Bank Balance
Method: GET

URL:

http://127.0.0.1:5000/accounts/total-balance
No request body is required.

Expected status: 200 OK

Example response:

{
    "total_balance": "170000.25"
}
The value is the sum of all account balances. If the table has no rows, COALESCE makes the returned total zero.

12. Request Validation and Negative Testing
The validate_account_data() helper validates the request body for POST, PUT, and PATCH.

Allowed fields:

account_holder
account_type
balance
branch
For POST and PUT, all four fields are mandatory. For PATCH, one or more allowed fields are sufficient.

Validation rules
Field/rule	Expected behavior
Request body	Must be a JSON object
Empty JSON object	Rejected
Unknown field	Rejected
account_holder	Must be a non-empty string when supplied
account_type	Must be a non-empty string when supplied
branch	Must be a non-empty string when supplied
balance	Must be a valid number
Negative balance	Rejected
Non-finite balance	Rejected
Balance above 9999999999.99	Rejected
POST/PUT required fields	All four fields must be present
PATCH required fields	At least one allowed field must be present
Validation errors return 400 Bad Request with a JSON object containing an error field.

Negative Test 1: Missing Required Fields
Method: POST

URL:

http://127.0.0.1:5000/accounts
Body:

{
    "account_holder": "Test User",
    "account_type": "Savings"
}
Expected status: 400 Bad Request

{
    "error": "Missing fields: balance, branch"
}
Negative Test 2: Empty JSON Object
Method: POST

Body:

{}
Expected status: 400 Bad Request

{
    "error": "Request body cannot be empty"
}
Negative Test 3: Unknown Field
Method: POST

Body:

{
    "account_holder": "Test User",
    "account_type": "Savings",
    "balance": 10000,
    "branch": "Hyderabad",
    "email": "test@example.com"
}
Expected status: 400 Bad Request

{
    "error": "Invalid field: email"
}
Negative Test 4: Empty Account Holder
Method: POST

Body:

{
    "account_holder": "   ",
    "account_type": "Savings",
    "balance": 10000,
    "branch": "Hyderabad"
}
Expected status: 400 Bad Request

{
    "error": "account_holder must be a non-empty string"
}
The same non-empty string validation applies to account_type and branch.

Negative Test 5: Negative Balance
Method: POST

Body:

{
    "account_holder": "Test User",
    "account_type": "Savings",
    "balance": -500,
    "branch": "Hyderabad"
}
Expected status: 400 Bad Request

{
    "error": "Balance must be a valid non-negative number"
}
Negative Test 6: Invalid Balance Text
Method: POST

Body:

{
    "account_holder": "Test User",
    "account_type": "Savings",
    "balance": "abc",
    "branch": "Hyderabad"
}
Expected status: 400 Bad Request

{
    "error": "Balance must be a valid number"
}
Negative Test 7: Balance Above the Allowed Limit
Method: POST

Body:

{
    "account_holder": "Test User",
    "account_type": "Savings",
    "balance": 10000000000,
    "branch": "Hyderabad"
}
Expected status: 400 Bad Request

{
    "error": "Balance exceeds the allowed limit"
}
Negative Test 8: JSON Array Instead of JSON Object
Method: POST

Body:

[
    {
        "account_holder": "Test User",
        "account_type": "Savings",
        "balance": 10000,
        "branch": "Hyderabad"
    }
]
Expected status: 400 Bad Request

{
    "error": "Request body must be a JSON object"
}
Negative Test 9: PATCH with Empty JSON Object
Method: PATCH

URL:

http://127.0.0.1:5000/accounts/1
Body:

{}
Expected status: 400 Bad Request

{
    "error": "Request body cannot be empty"
}
Negative Test 10: PUT with Missing Fields
Method: PUT

URL:

http://127.0.0.1:5000/accounts/1
Body:

{
    "balance": 20000
}
Expected status: 400 Bad Request

The response lists the missing fields.

Negative Test 11: Account ID Does Not Exist
Test these requests with an ID that does not exist in your database:

GET    http://127.0.0.1:5000/accounts/999999
PUT    http://127.0.0.1:5000/accounts/999999
PATCH  http://127.0.0.1:5000/accounts/999999
DELETE http://127.0.0.1:5000/accounts/999999
Expected status: 404 Not Found for each route, with the message defined by that route. For PUT and PATCH, the supplied code uses Account not found or no changes made.

Negative Test 12: Invalid JSON or Missing JSON Content Type
Send malformed JSON or a body that is not JSON to a POST, PUT, or PATCH endpoint. Because the code uses request.get_json(silent=True), parsing failure produces None, which is rejected by validation.

Expected status: 400 Bad Request

{
    "error": "Request body must be a JSON object"
}
13. Complete Postman Test Checklist
Use this checklist to track your manual testing:

#	Test	Method	Expected result
1	API status	GET /	200
2	Get all accounts	GET /accounts	200
3	Get existing account	GET /accounts/1	200
4	Get non-existing account	GET /accounts/999999	404
5	Create account with valid data	POST /accounts	201
6	Create account with missing fields	POST /accounts	400
7	Create account with empty body	POST /accounts	400
8	Create account with invalid field	POST /accounts	400
9	Create account with invalid balance	POST /accounts	400
10	Full account update	PUT /accounts/1	200 if row affected
11	PUT with missing fields	PUT /accounts/1	400
12	Partial balance update	PATCH /accounts/1	200 if row affected
13	PATCH with empty body	PATCH /accounts/1	400
14	Delete existing account	DELETE /accounts/1	200
15	Delete non-existing account	DELETE /accounts/999999	404
16	Search by name	GET /accounts/search/Surya	200
17	Search by branch	GET /accounts/branch/Hyderabad	200
18	Total account count	GET /accounts/count	200
19	Total balance	GET /accounts/total-balance	200
For PUT and PATCH, the supplied implementation checks cursor.rowcount; an unchanged update can return the route's 404 response. Use a value that actually changes when testing a successful update.

14. Suggested Postman Collection Organization
Create a collection named Bank Management API and add these folders:

Bank Management API
│
├── 01 - Home
│   └── Check API Status
│
├── 02 - Read Accounts
│   ├── Get All Accounts
│   └── Get Account By ID
│
├── 03 - Create Account
│   └── Create Account
│
├── 04 - Update Account
│   ├── PUT - Complete Update
│   └── PATCH - Partial Update
│
├── 05 - Delete Account
│   └── Delete Account
│
├── 06 - Search Accounts
│   ├── Search By Name
│   └── Search By Branch
│
├── 07 - Account Summary
│   ├── Total Account Count
│   └── Total Bank Balance
│
└── 08 - Negative Testing
    ├── Missing Required Fields
    ├── Empty JSON
    ├── Invalid Field
    ├── Empty Account Holder
    ├── Negative Balance
    ├── Invalid Balance
    ├── Balance Limit
    ├── JSON Array Instead of Object
    └── Invalid JSON
You can create a collection variable named base_url with this value:

http://127.0.0.1:5000
Then use {{base_url}}/accounts in request URLs.

15. HTTP Methods Used in This Project
HTTP method	Meaning	Usage in this project
GET	Read data	Retrieve accounts and summaries
POST	Create data	Insert a new account
PUT	Full update	Update all four account fields
PATCH	Partial update	Update one or more selected fields
DELETE	Remove data	Delete an account
16. HTTP Status Codes Used
Status code	Meaning	Where it is used
200 OK	Request completed successfully	GET, successful PUT/PATCH/DELETE
201 Created	Resource created	Successful POST
400 Bad Request	Request validation failed	Invalid POST/PUT/PATCH body
404 Not Found	Requested account not found or no row affected	Account lookup, update, or delete
Database connection failures and other unhandled server exceptions are not converted into custom JSON error responses by the supplied code. They may result in a server error; check the Flask terminal output when troubleshooting.

17. How the Application Works
A client sends an HTTP request from Postman.
Flask matches the URL and HTTP method to a route.
For POST, PUT, and PATCH, the application reads the JSON body.
validate_account_data() checks the request data and allowed fields.
get_connection() creates a MySQL connection.
The route executes its SQL query using a cursor.
Write operations commit changes using conn.commit().
The route returns a JSON response and HTTP status code.
The cursor and database connection are closed in the route's finally block.
Helper function: get_connection()
Creates and returns a connection to the bank_db MySQL database.

Helper function: validate_account_data(data, partial=False)
Validates the JSON body, required fields, allowed field names, string values, and balance limits. When partial=True, it allows PATCH requests to include only selected fields.

Database safety practices in the supplied code
SQL values are passed as parameters for account IDs, search values, and inserted/updated data.
The PATCH query's column names are selected from a fixed allowlist.
The create route rolls back the transaction if an exception occurs.
18. Troubleshooting
Problem 1: ModuleNotFoundError: No module named 'flask'
Install dependencies:

pip install Flask
Problem 2: ModuleNotFoundError: No module named 'mysql'
Install the MySQL connector:

pip install mysql-connector-python
Problem 3: MySQL connection error
Check:

MySQL Server is running.
The host is correct.
The MySQL username and password are correct.
The bank_db database exists.
The MySQL server is listening on the configured port.
You can test the database login from a terminal:

mysql -u root -p
Problem 4: Unknown database 'bank_db'
Create and select the database:

CREATE DATABASE bank_db;
USE bank_db;
Problem 5: Table 'bank_db.bank' doesn't exist
Create the bank table using the SQL in Section 5.

Problem 6: Postman returns Request body must be a JSON object
In Postman:

Select Body.
Select raw.
Select JSON.
Ensure the body is a JSON object enclosed in { }, not an array enclosed in [ ].
Check that the JSON syntax is valid.
Correct example:

{
    "account_holder": "Surya",
    "account_type": "Savings",
    "balance": 25000,
    "branch": "Hyderabad"
}
Problem 7: Postman cannot connect to the server
Confirm python app.py is still running.
Confirm the URL uses port 5000.
Use http://127.0.0.1:5000, not an unrelated port.
Check the Flask terminal for errors.
19. Current Scope and Limitations
The following are not implemented in the supplied source code:

User login or authentication
Role-based authorization
Pagination
Sorting
Dedicated API error handlers for database failures
Automated unit or integration test suite
API documentation using Swagger/OpenAPI
Production server configuration
These can be added as future enhancements.

20. Future Enhancements
Add secure environment-based configuration.
Add authentication and authorization.
Add pagination and sorting to account listing.
Add structured logging and centralized error handling.
Add automated tests using pytest.
Add Swagger/OpenAPI documentation.
Deploy using a production WSGI server.
21. Git Commands
Initialize a Git repository:

git init
Check changed files:

git status
Add files:

git add app.py requirements.txt README.md
Commit:

git commit -m "Add Bank Management REST API"
Add your GitHub repository as the remote:

git remote add origin <your-github-repository-url>
Push the code:

git branch -M main
git push -u origin main
Before pushing, remove hard-coded credentials from app.py and make sure secret files are excluded from Git.

Example .gitignore:

venv/
__pycache__/
*.pyc
.env
22. Project Summary
This Bank Management REST API demonstrates how to build a Flask application connected to a MySQL database and test its endpoints using Postman. It covers account CRUD operations, input validation, search and branch filtering, account count, and total balance calculation.

Main learning outcomes:

Building REST APIs using Flask
Connecting Python applications to MySQL
Writing SQL queries from Python
Handling JSON requests and responses
Implementing GET, POST, PUT, PATCH, and DELETE
Validating incoming API data
Testing successful and unsuccessful API scenarios in Postman




