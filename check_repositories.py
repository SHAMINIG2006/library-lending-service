
from database.connection import initialize_database
from repositories.sqlite_repositories import (
    SqliteBookRepository,
    SqliteCopyRepository,
    SqliteLoanRepository,
    seed_default_data
)

# Initialize SQLite database
initialize_database()

# Insert the original 20 books
seed_default_data()

# Create repositories
book_repo = SqliteBookRepository()
copy_repo = SqliteCopyRepository()
loan_repo = SqliteLoanRepository()

# Test book repository
books = book_repo.list_all()

print("Total books:", len(books))

# Test copy repository
copies = copy_repo.list_all()

print("Total copies:", len(copies))

# Test a particular book
book = book_repo.get("B001")

if book:
    print("Book found:", book.title)

# Test copies for B001
python_copies = copy_repo.list_by_isbn("B001")

print("B001 copies:", len(python_copies))

# Test loan repository
print("Total loans:", len(loan_repo.list_all()))

print("\nSQLite repositories working successfully!")
