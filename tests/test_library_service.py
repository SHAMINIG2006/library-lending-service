
import pytest
from datetime import date, timedelta

from models import Book, Copy
from store import (
    BookRepository,
    CopyRepository,
    LoanRepository
)

from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError
)


@pytest.fixture
def service():

    book_repo = BookRepository()
    copy_repo = CopyRepository()
    loan_repo = LoanRepository()

    book = Book(
        isbn="B001",
        title="Python",
        author="John Smith"
    )

    book_repo.add(book)

    copy = Copy(
        copy_id="C001",
        book=book
    )

    copy_repo.add(copy)

    return LibraryService(
        book_repo,
        copy_repo,
        loan_repo
    )


def test_checkout_success(service):

    loan = service.checkout(
        "B001",
        "Shamini"
    )

    assert loan.borrower_name == "Shamini"
    assert loan.copy.is_available is False
    assert loan.returned is False

    assert loan.due_date == date.today() + timedelta(days=14)


def test_no_copy_available(service):

    service.checkout("B001", "Shamini")

    with pytest.raises(NoCopyAvailableError):

        service.checkout("B001", "Another User")


def test_return_book(service):

    loan = service.checkout(
        "B001",
        "Shamini"
    )

    returned_loan = service.return_copy(loan.loan_id)

    assert returned_loan.returned is True
    assert returned_loan.copy.is_available is True


def test_unknown_loan(service):

    with pytest.raises(LoanNotFoundError):

        service.get_loan("INVALID001")


def test_search_books(service):

    results = service.search_books("python")

    assert len(results) == 1
    assert results[0].title == "Python"
