
from datetime import date

from models import Book, Copy
from store import BookRepository, CopyRepository, LoanRepository

from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanAlreadyReturnedError
)


# Create repositories
book_repo = BookRepository()
copy_repo = CopyRepository()
loan_repo = LoanRepository()


# Create library service
library = LibraryService(
    book_repo,
    copy_repo,
    loan_repo
)


# Add a book
book = Book(
    title="Python Basics",
    author="John",
    isbn="12345"
)

book_repo.add(book)


# Add a physical copy
copy = Copy(
    copy_id="C001",
    book=book
)

copy_repo.add(copy)


print("\nLIBRARY LENDING SERVICE")
print("-----------------------")

print("\nBook:", book.title)
print("ISBN:", book.isbn)


# Checkout
print("\nCheckout:")

loan = library.checkout("12345", "Shamini")

print("Borrower:", loan.borrower_name)
print("Loan ID:", loan.loan_id)
print("Due Date:", loan.due_date.strftime("%d-%m-%Y"))
print("Copy Available:", copy.is_available)


# Return
print("\nReturn:")

returned_loan = library.return_copy(loan.loan_id)

print("Loan Status:", "Returned" if returned_loan.returned else "Active")
print("Copy Available:", copy.is_available)


# Attempt second return
print("\nSecond Return:")

try:
    library.return_copy(loan.loan_id)

except LoanAlreadyReturnedError as error:
    print("Error:", error)
