
# Deployment and Setup Guide

This document explains how to configure and run the Library Lending Service.

## Prerequisites

Install the following:

- Python 3.13
- Git
- pip

## 1. Clone the Project

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd library-lending-service
```

## 2. Create Virtual Environment

```powershell
python -m venv venv
```

Activate:

```powershell
.\venv\Scripts\Activate.ps1
```

## 3. Install Dependencies

```bash
python -m pip install -r requirements.txt
```

## 4. Configure Storage

SQLite is the default backend.

```powershell
$env:LIBRARY_STORAGE = "sqlite"
```

To use in-memory storage:

```powershell
$env:LIBRARY_STORAGE = "memory"
```

To specify a custom SQLite database:

```powershell
$env:LIBRARY_DATABASE_PATH = "database/custom_library.db"
```

## 5. Start the API Server

```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

## 6. Verify Application

Open:

- API: http://127.0.0.1:8000
- Swagger documentation: http://127.0.0.1:8000/docs
- Health check: http://127.0.0.1:8000/health

Expected health response:

```json
{
  "status": "healthy",
  "service": "Library Lending Service"
}
```

## 7. Run Automated Tests

Open another terminal, activate the virtual environment, and execute:

```bash
python -m pytest -v
```

## 8. Continuous Integration

The project includes a GitHub Actions workflow at:

`.github/workflows/ci.yml`

It automatically installs dependencies and executes the test suite on pushes and pull requests targeting main.

## Troubleshooting

### Python command not found

Check Python installation:

```bash
python --version
```

### Dependencies missing

```bash
python -m pip install -r requirements.txt
```

### Port already in use

Run the application using another port:

```bash
uvicorn main:app --port 8001
```

### SQLite database issues

Check the `LIBRARY_STORAGE` and `LIBRARY_DATABASE_PATH` environment variables.

---

**Note:** This guide describes local setup and execution. Production deployment requires an appropriate hosting platform, server configuration, and security settings.
