# Library Lending Service

A Python-based library lending service built with FastAPI. It supports book management, copy checkout and return, SQLite persistence, configurable storage backends, LRU caching, and concurrency-safe checkout operations.

## Features

- FastAPI REST API.
- Book, copy, and loan management.
- SQLite database persistence.
- In-memory and SQLite storage backends.
- LRU cache implemented using Python's `OrderedDict`.
- Search result caching and cache invalidation after checkout and return.
- Concurrency-safe checkout using SQLite transactions.
- Automated tests using Pytest.

## Requirements

- Python 3.10 or later
- pip

## Installation

Clone the repository:

```powershell
git clone <your-github-repository-url>
cd library-lending-service
```

Create and activate a virtual environment:

```powershell
python -m venv venv
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```powershell
pip install -r requirements.txt
```

## Storage Configuration

The application supports two storage backends.

### SQLite backend

SQLite is the default backend. The database is stored at:

```text
database/library.db
```

To select SQLite:

```powershell
$env:LIBRARY_STORAGE = "sqlite"
```

### In-memory backend

To use in-memory repositories:

```powershell
$env:LIBRARY_STORAGE = "memory"
```

To restore the default configuration:

```powershell
Remove-Item Env:LIBRARY_STORAGE -ErrorAction SilentlyContinue
```

An optional database path can be configured using:

```powershell
$env:LIBRARY_DATABASE_PATH = "database/library.db"
```

## Running the Application

Start the API server:

```powershell
python main.py
```

The API runs at:

```text
http://127.0.0.1:8000
```

Interactive API documentation:

```text
http://127.0.0.1:8000/docs
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/` | API welcome and status |
| GET | `/books` | List books |
| GET | `/books/search?q=python` | Search books |
| POST | `/checkout` | Check out a book |
| POST | `/return/{loan_id}` | Return a borrowed copy |
| GET | `/loans/{loan_id}` | Get loan details |

Use the interactive Swagger documentation at `/docs` to try the endpoints.

## LRU Cache

The search cache uses Python's `OrderedDict`.

- Recently accessed items move to the most-recently-used position.
- When capacity is exceeded, the least-recently-used item is removed.
- Search results are cached to reduce repeated repository calls.
- Cache entries are cleared after successful checkout and return operations.

## SQLite Concurrency Protection

Checkout operations use SQLite transactions with `BEGIN IMMEDIATE`.

The repository checks for an available copy and updates its availability inside the transaction. This prevents two concurrent checkout requests from successfully borrowing the same last available copy.

A partial unique index also prevents multiple active loans for the same copy.

## Running Tests

Run the complete test suite:

```powershell
python -m pytest -v
```

Run individual test modules:

```powershell
python -m pytest -v tests/test_lru_cache.py
python -m pytest -v tests/test_sqlite_repository.py
python -m pytest -v tests/test_concurrency.py
```

The test suite covers:

- API functionality.
- Library service operations.
- LRU cache behaviour.
- SQLite repository operations.
- Concurrent checkout protection.
- Sold-out book integration scenarios.

## Project Structure

```text
library-lending-service/
│
├── cache/
│   └── lru_cache.py
│
├── database/
│   ├── connection.py
│   └── schema.sql
│
├── repositories/
│   └── sqlite_repositories.py
│
├── tests/
│   ├── test_api.py
│   ├── test_library_service.py
│   ├── test_lru_cache.py
│   ├── test_sqlite_repository.py
│   ├── test_concurrency.py
│   └── test_sold_out_integration.py
│
├── api.py
├── config.py
├── library_service.py
├── main.py
├── models.py
├── store.py
├── requirements.txt
├── README.md
└── .gitignore
```

## Week 3 Implementation

This project includes SQLite persistence, configurable storage backends, LRU search caching, and concurrency-safe checkout functionality.