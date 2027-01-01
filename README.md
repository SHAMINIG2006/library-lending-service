
# Library Lending Service

A Python-based Library Lending Service built using FastAPI and SQLite. 
The application provides book management, borrowing and returning operations, 
ranked book search, bulk book import, and automated testing.

## Features

- Book listing and management
- Book checkout and return
- Loan tracking and details
- Ranked and case-insensitive book search
- Bulk book import with duplicate ISBN detection
- SQLite database persistence
- In-memory and SQLite storage backends
- LRU caching and cache invalidation
- Request logging and response-time monitoring
- Health check endpoint
- Automated API testing using pytest
- GitHub Actions CI integration

## Technologies Used

- Python 3.13
- FastAPI
- SQLite
- Pydantic
- Pytest
- HTTPX
- Uvicorn
- Git and GitHub
- GitHub Actions

## Project Structure

```text
library-lending-service/
│
├── .github/
│   └── workflows/
│       └── ci.yml
│
├── database/
│   ├── schema.sql
│   └── library.db
│
├── tests/
│
├── api.py
├── main.py
├── config.py
├── store.py
├── models.py
├── library_service.py
├── requirements.txt
├── README.md
└── DEPLOY.md
```

## Installation

### 1. Clone the Repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd library-lending-service
```

### 2. Create a Virtual Environment

Windows:

```powershell
python -m venv venv
```

Activate it:

```powershell
.\venv\Scripts\Activate.ps1
```

### 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

## Configuration

The application supports two storage backends.

### SQLite (Default)

```powershell
$env:LIBRARY_STORAGE = "sqlite"
```

### In-Memory Storage

```powershell
$env:LIBRARY_STORAGE = "memory"
```

Optional custom SQLite database path:

```powershell
$env:LIBRARY_DATABASE_PATH = "database/custom_library.db"
```

## Running the Application

```bash
uvicorn main:app --reload
```

Application:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

Health check:

http://127.0.0.1:8000/health

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | Welcome endpoint |
| GET | `/health` | Health check |
| GET | `/books` | List all books |
| GET | `/books/search?q=python` | Search books |
| POST | `/books/import` | Bulk import books |
| POST | `/checkout` | Borrow a book |
| POST | `/return/{loan_id}` | Return a book |
| GET | `/loans/{loan_id}` | Get loan details |

## Bulk Import Example

Request:

```json
{
  "books": [
    {
      "title": "Python Programming",
      "author": "John Smith",
      "isbn": "PYTHON-001"
    },
    {
      "title": "Database Systems",
      "author": "Robert Brown",
      "isbn": "DB-001"
    }
  ]
}
```

Example response:

```json
{
  "message": "Books imported successfully",
  "total_received": 2,
  "imported": 2,
  "skipped_duplicates": 0
}
```

## Running Tests

Run all tests:

```bash
python -m pytest -v
```

Run a specific test file:

```bash
python -m pytest tests/test_api.py -v
```

## Continuous Integration

GitHub Actions automatically runs the test suite when code is pushed to the main branch or a pull request targets main.

Workflow configuration:

`.github/workflows/ci.yml`

## Logging

The application logs HTTP requests with:

- Request method
- Request URL path
- HTTP response status
- Request processing time
- Errors and exceptions

## Future Improvements

- Authentication and authorization
- Role-based access control
- Docker containerization
- Cloud deployment
- API rate limiting
- Frontend integration

## Author

Developed as a Python backend development project.
