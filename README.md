# Library Lending Service – REST API & Smart Book Search

A Python-based Library Lending Service that manages book checkouts, returns, loan records, and relevance-ranked book searches using FastAPI.

## Project Overview

This project extends a Python-based Library Lending Service by introducing REST API functionality and a relevance-ranked search feature.

It uses an in-memory repository architecture to manage books, copies, and loans without requiring an external database.

## Features

- Book management
- Book checkout and return
- Loan tracking
- REST API using FastAPI
- Custom exception handling
- HTTP status code mapping
- Case-insensitive book search
- Relevance-based search ranking
- Top 10 search results
- In-memory data storage
- Unit testing using Pytest
- API testing using FastAPI TestClient

## Technologies Used

- Python
- FastAPI
- Uvicorn
- Pytest
- HTTPX
- Git
- GitHub

## Project Structure

```text
library-lending-service/
│
├── models.py
├── store.py
├── library_service.py
├── api.py
├── main.py
│
├── tests/
│   ├── test_library_service.py
│   └── test_api.py
│
├── README.md
├── requirements.txt
└── .gitignore
```

## Installation

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_URL
cd library-lending-service
```

### 2. Create virtual environment

```bash
python -m venv .venv
```

### 3. Activate virtual environment

Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install -r requirements.txt
```

## Run the Application

```bash
python main.py
```

The API runs at:

http://127.0.0.1:8000

Interactive API documentation:

http://127.0.0.1:8000/docs

## API Endpoints

| HTTP Method | Endpoint | Description |
|---|---|---|
| POST | `/checkout` | Checkout a book |
| POST | `/return/{loan_id}` | Return a borrowed book |
| GET | `/books` | Retrieve all books |
| GET | `/loans/{loan_id}` | Retrieve loan details |
| GET | `/books/search?q=python` | Search books by relevance |

## Example API Requests

### 1. Checkout a Book

POST `/checkout`

Request:

```json
{
    "isbn": "B001",
    "borrower_name": "Shamini"
}
```

### 2. Return a Book

POST `/return/L0001`

### 3. Get All Books

GET `/books`

### 4. Get Loan Details

GET `/loans/L0001`

### 5. Search Books

GET `/books/search?q=python`

## Search Ranking Logic

The search feature uses a simple relevance scoring algorithm.

| Matching Condition | Score |
|---|---:|
| Exact title match | +10 |
| Title contains query | +5 |
| Author contains query | +3 |

Search is case-insensitive and results are sorted by relevance score in descending order using Python's sorting functionality.

Only the top 10 matching books are returned.

## HTTP Error Handling

| HTTP Status | Description |
|---|---|
| 409 Conflict | No copies available |
| 404 Not Found | Book or loan not found |
| 422 Unprocessable Entity | Invalid request or empty search query |

Custom service exceptions are converted into HTTP errors inside the API layer.

## Testing

The project maintains separate unit tests and API tests.

Run all tests:

```bash
python -m pytest -v
```

Run service unit tests:

```bash
python -m pytest tests/test_library_service.py -v
```

Run API tests:

```bash
python -m pytest tests/test_api.py -v
```

## Data Storage

The application uses in-memory Python repositories for books, copies, and loans.

Data is reset when the application restarts.

## Author

Shamini Govindharaj

## Learning Outcomes

- Understanding REST API development using FastAPI
- Applying service-layer architecture
- Implementing custom exception handling
- Building relevance-ranked search
- Using string matching and sorting
- Writing API-level tests
- Managing a Python project using Git and GitHub