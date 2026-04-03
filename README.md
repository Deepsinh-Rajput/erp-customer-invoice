# ERP Customer & Invoice Management System

A full-stack ERP module built with Python Flask, MySQL, and REST API.
Built as a learning project to understand ERP systems and web development.

## Features
- Complete Customer Management (CRUD)
- Invoice creation with line items and auto GST calculation
- Invoice status workflow: Draft → Sent → Paid → Overdue
- REST API with API key authentication
- Tested with Postman
- Export reports to Excel and CSV using Pandas
- Live dashboard with business stats

## Tech Stack
- Backend: Python + Flask
- Database: MySQL
- API: REST (JSON)
- Reports: Pandas + OpenPyXL
- Frontend: HTML + CSS + Jinja2

## Project Structure
erp_project/
├── app.py                  # Main Flask app
├── config.py               # DB configuration
├── models/
│   ├── customer.py         # Customer DB operations
│   └── invoice.py          # Invoice DB operations
├── routes/
│   ├── customer_routes.py  # Customer web routes
│   ├── invoice_routes.py   # Invoice web routes
│   └── api_routes.py       # REST API routes
├── templates/              # HTML templates
├── reports/
│   └── export.py           # Pandas Excel/CSV export
└── requirements.txt
## API Endpoints
| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | /api/customers | List all customers |
| GET | /api/customers/\<id\> | Get one customer |
| POST | /api/customers | Create customer |
| PUT | /api/customers/\<id\> | Update customer |
| DELETE | /api/customers/\<id\> | Delete customer |
| GET | /api/invoices | List all invoices |
| GET | /api/invoices/\<id\> | Get invoice with items |
| PATCH | /api/invoices/\<id\>/status | Update invoice status |
| GET | /api/dashboard/stats | Business summary |

## Setup Instructions
1. Clone this repository
2. Install dependencies:
   pip install -r requirements.txt
3. Create MySQL database:
   - Run the SQL from database.sql in MySQL Workbench
4. Create config.py with your credentials:
   MYSQL_HOST = 'localhost'
   MYSQL_USER = 'root'
   MYSQL_PASSWORD = 'your_password'
   MYSQL_DB = 'erp_db'
   SECRET_KEY = 'your_secret_key'
5. Run the app:
   python app.py
6. Open browser: http://127.0.0.1:5000

## API Authentication
All API endpoints require this header:
X-API-Key: erp-api-key-2024

## Author
Deepsinh Rajput
Data Analyst | Python Developer
rajputdeepsinh16@gmail.com