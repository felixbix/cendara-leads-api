
# CENDARA Leads REST API

[![CENDARA Leads API CI](https://github.com/felixbix/cendara-leads-api/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/felixbix/cendara-leads-api/actions/workflows/ci.yml)

A Python backend API for creating, retrieving, updating and deleting business leads. Built with FastAPI, SQLModel and PostgreSQL (Neon), the project demonstrates REST API development, request validation, database persistence, pagination, automated testing and database-aware health checks.

> **Project status:** Local portfolio application. Tested locally against a Neon PostgreSQL database. It is not publicly deployed and is not production-ready for multi-user use. Authentication and authorization are not implemented.

---

## API Demo

Watch the 1-minute 13-second demonstration of the CENDARA Leads REST API.

The walkthrough showcases:

- Creating a lead using POST.
- Retrieving a lead using GET.
- Updating lead information using PATCH.
- Deleting a lead using DELETE.
- Handling requests for nonexistent records.
- Validating invalid input and returning appropriate HTTP errors.

**[▶ Watch the CENDARA Leads API Demo (1:13)](docs/videos/cendara-leads-api-demo.mp4)**

---

## API Screenshots

### 1. Swagger UI — API Documentation

![CENDARA API Swagger documentation](docs/images/cendara-api-swagger.png)

### 2. Create Lead — POST Request

![Successful lead creation](docs/images/cendara-api-create.png)

### 3. Update Lead — PATCH Request

![Successful lead update](docs/images/cendara-api-patch-response.png)

### 4. Input Validation — Invalid Lead

![CENDARA API validation errors](docs/images/cendara-api-validation.png)

---

## What This Project Demonstrates

- REST API development using FastAPI.
- Request validation using Pydantic and EmailStr.
- SQLModel data models and PostgreSQL integration.
- CRUD operations for business lead records.
- HTTP status codes and error handling, including 404 and 422 responses.
- Offset-based pagination with bounded limits.
- Database-aware health checks.
- Automated API testing using pytest and FastAPI TestClient.
- GitHub Actions for continuous integration.
- Environment-based database configuration and credential protection.

## Architecture

```text
                  Client
                    |
                    v
             FastAPI Application
                    |
                    v
          Pydantic Request Validation
                    |
                    v
              SQLModel Session
                    |
                    v
           PostgreSQL Database
                 (Neon)


          Automated Test Environment
                    |
                    v
             FastAPI TestClient
                    |
                    v
             In-memory SQLite
```

The application uses PostgreSQL for persistent lead records. Automated tests use a separate in-memory SQLite database and do not read or modify the Neon database.

## Technology Stack

| Area | Technology |
|---|---|
| Language | Python |
| API Framework | FastAPI |
| Validation | Pydantic / EmailStr |
| ORM and Models | SQLModel |
| Database | PostgreSQL / Neon |
| Database Driver | Psycopg |
| Configuration | python-dotenv |
| Testing | pytest, FastAPI TestClient, HTTPX |
| API Documentation | OpenAPI / Swagger UI |
| CI | GitHub Actions |
| Version Control | Git and GitHub |

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome message and status |
| GET | `/health` | Checks database connectivity |
| POST | `/leads` | Create a new lead |
| GET | `/leads` | Retrieve leads with pagination |
| GET | `/leads/{lead_id}` | Retrieve one lead |
| PATCH | `/leads/{lead_id}` | Partially update a lead |
| DELETE | `/leads/{lead_id}` | Delete a lead |

### Pagination

The `GET /leads` endpoint supports:

- `offset`: Number of records to skip. Default: `0`. Minimum: `0`.
- `limit`: Maximum number of records to return. Default: `50`. Allowed range: `1–100`.

Example:

```text
GET /leads?offset=0&limit=20
```

### Example: Create a Lead

Request:

```json
{
  "name": "Ada Lovelace",
  "email": "ada@example.com",
  "service_requested": "Website development",
  "budget": 2500
}
```

A successful create request returns HTTP `201 Created` and the saved lead, including its generated ID.

Invalid email addresses, names or service descriptions that fail validation, and negative budgets are rejected with HTTP `422 Unprocessable Entity`.

### Example: Update a Lead

Request:

```json
{
  "service_requested": "E-commerce development",
  "budget": 3500
}
```

A successful update returns HTTP `200 OK` with the updated lead.

## Project Structure

```text
cendara-leads-api/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── docs/
│   ├── images/
│   │   ├── cendara-api-swagger.png
│   │   ├── cendara-api-create.png
│   │   ├── cendara-api-patch-response.png
│   │   └── cendara-api-validation.png
│   │
│   └── videos/
│       └── cendara-leads-api-demo.mp4
│
├── tests/
│   └── test_main.py
│
├── .env.example
├── .gitignore
├── database.py
├── main.py
├── requirements.txt
└── README.md
```

## Run Locally — Windows PowerShell

### 1. Clone the repository

```powershell
git clone https://github.com/felixbix/cendara-leads-api.git

Set-Location cendara-leads-api
```

### 2. Create a virtual environment

```powershell
py -m venv .venv
```

Activate it:

```powershell
.\.venv\Scripts\Activate.ps1
```

Alternatively, you can run the environment's Python executable directly without activating it.

### 3. Install dependencies

```powershell
python -m pip install -r requirements.txt
```

### 4. Configure the database

Create your local environment file:

```powershell
Copy-Item .env.example .env
```

Open `.env` and replace the example connection string with your own PostgreSQL or Neon connection string.

Keep database credentials private. The `.env` file is excluded from Git through `.gitignore`.

### 5. Start the API

```powershell
python -m uvicorn main:app --reload
```

### 6. Open the API documentation

Swagger UI:

http://127.0.0.1:8000/docs

Alternative API documentation:

http://127.0.0.1:8000/redoc

Health check:

http://127.0.0.1:8000/health

The health endpoint should report a healthy status when the database connection is available.

## Run Automated Tests

Run the test suite:

```powershell
python -m pytest -q
```

The automated tests use an isolated in-memory SQLite database. They do not require a live Neon database connection and do not modify persistent database records.

The test suite covers API behavior, database health handling, lead creation, invalid input, pagination, retrieval, partial updates and deletion.

## Continuous Integration

The repository includes a GitHub Actions workflow at:

```text
.github/workflows/ci.yml
```

The workflow runs automated tests when changes are pushed to the main branch or when a pull request targets main.

Workflow:

1. Check out the repository.
2. Install project dependencies.
3. Run the automated API tests.
4. Report the workflow result.

View the workflow:

https://github.com/felixbix/cendara-leads-api/actions

## Database Behavior

The application currently uses:

```python
SQLModel.metadata.create_all(engine)
```

during application startup to create missing database tables.

This keeps local setup straightforward for the current portfolio project.

Before production deployment, the project should adopt version-controlled Alembic migrations and a controlled database migration process.

## Security and Current Limitations

The current implementation is a portfolio demonstration, not a production-ready multi-user application.

- Authentication and authorization are not implemented.
- Tenant isolation and per-user access controls are not implemented.
- Rate limiting and request throttling are not configured.
- Alembic database migrations are not yet configured.
- Production CORS and TLS configuration are not implemented.
- The API has not been deployed to a public hosting provider.
- Real customer information should not be submitted to this demonstration API.

Database credentials and other secrets must be stored in environment variables and must never be committed to Git.

## Future Improvements

- Add authentication and role-based authorization.
- Implement tenant isolation for multiple organizations.
- Introduce Alembic database migrations.
- Add rate limiting and request throttling.
- Add structured logging and monitoring.
- Improve API documentation with additional examples.
- Deploy a secured demonstration environment.

## Author

**Felix Edinoh**

AI Automation Builder | Backend and AI Systems Development

GitHub: https://github.com/felixbix

Portfolio: https://felixbix.github.io/
