
# CENDARA Leads REST API

A backend application built with Python, FastAPI and PostgreSQL for managing business leads through RESTful API endpoints.

## Project Overview

CENDARA Leads API provides a structured backend for creating, retrieving, updating and deleting business lead records.

It uses PostgreSQL for persistent data storage and FastAPI for API development and request handling.

## Technology Stack

- Python
- FastAPI
- PostgreSQL (Neon)
- SQLModel
- Pydantic
- Psycopg
- Uvicorn
- python-dotenv

## Features

- Create new leads
- Retrieve all leads
- Retrieve individual leads by ID
- Partially update existing leads
- Delete leads
- Validate incoming request data
- Persist records in PostgreSQL
- Handle missing records using HTTP exceptions
- Interactive API documentation through Swagger UI

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | API welcome message |
| GET | /health | Health check |
| POST | /leads | Create a lead |
| GET | /leads | Retrieve all leads |
| GET | /leads/{lead_id} | Retrieve one lead |
| PATCH | /leads/{lead_id} | Update a lead |
| DELETE | /leads/{lead_id} | Delete a lead |

## Project Structure

cendara-leads-api/
├── main.py
├── database.py
├── requirements.txt
├── .env
├── .gitignore
└── README.md

## Local Setup

### 1. Clone the repository

git clone https://github.com/felixbix/cendara-leads-api.git

cd cendara-leads-api

### 2. Create a virtual environment

python -m venv .venv

### 3. Activate the environment (Windows PowerShell)

.\.venv\Scripts\Activate.ps1

### 4. Install dependencies

python -m pip install -r requirements.txt

### 5. Configure environment variables

Create a .env file in the project directory.

Add your PostgreSQL connection string:

DATABASE_URL="postgresql+psycopg://USERNAME:PASSWORD@HOST/DATABASE?sslmode=require"

Use your own Neon database credentials. Never commit the .env file.

### 6. Start the API

python -m uvicorn main:app --reload

## API Documentation

Once the server is running, open:

http://127.0.0.1:8000/docs

FastAPI provides interactive Swagger documentation for testing endpoints.

## Database

The application uses PostgreSQL through Neon.

SQLModel handles database models, sessions and database operations.

The current implementation creates the leads table automatically during application startup.

## Current Scope and Limitations

- Authentication and authorization are not implemented.
- Pagination is not yet implemented.
- Database migrations are not yet configured.
- Automated test coverage is not yet included.
- The application has been tested locally with a Neon PostgreSQL database.

## Learning Outcomes

This project demonstrates practical experience with REST API development, backend programming, database integration, request validation, CRUD operations and persistent data storage.

## Author

Felix Edinoh

GitHub: https://github.com/felixbix

Portfolio: https://felixbix.github.io
