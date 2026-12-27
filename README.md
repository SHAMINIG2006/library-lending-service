
# Library Lending Service

## About the Project

A simple Python-based Library Lending Service
that manages books, physical copies, and borrowing
transactions using an in-memory storage system.

## Features

- Book management
- Multiple copies per book
- Book checkout functionality
- Automatic 14-day due date
- Book return functionality
- Custom exception handling
- Unit testing using pytest
- In-memory repositories using Python dictionaries

## Project Structure

library-lending-service/
│
├── models.py
├── store.py
├── library_service.py
├── tests/
│   └── test_library_service.py
├── requirements.txt
└── README.md

## Technologies Used

- Python
- Dataclasses
- Dictionaries
- Pytest

## Installation

1. Clone the repository.

   git clone YOUR_GITHUB_REPOSITORY_URL

2. Navigate into the project folder.

   cd library-lending-service

3. Install dependencies.

   python -m pip install -r requirements.txt

## Run Tests

python -m pytest -v

## Business Rules

- Only available copies can be checked out.
- Every checkout has a due date 14 days from today.
- Returning a book makes its copy available again.
- A returned loan cannot be returned twice.
- Invalid loan IDs raise an appropriate error.

## Storage

The project uses in-memory Python dictionaries.
No external database is required.

## Author

Shamini Govindharaj
