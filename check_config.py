
from store import create_configured_service
from repositories.sqlite_repositories import (
    SqliteBookRepository,
    SqliteCopyRepository,
    SqliteLoanRepository
)

service = create_configured_service()

print(
    "Book repository:",
    type(service.book_repository).__name__
)

print(
    "Copy repository:",
    type(service.copy_repository).__name__
)

print(
    "Loan repository:",
    type(service.loan_repository).__name__
)

print(
    "Total books:",
    len(service.list_books())
)

print(
    "Total copies:",
    len(service.copy_repository.list_all())
)

print("\nConfiguration working successfully!")
