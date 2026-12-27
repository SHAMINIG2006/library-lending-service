
from datetime import date, timedelta

import pytest

from models import Book, Copy
from store import (
    BookRepository,
    CopyRepository,
    LoanRepository
)

from library_service import (
    LibraryService,
    NoCopyAvailableError,
    LoanNotFoundError,
    LoanAlreadyReturnedError
)


@pytest.fixture
def setup_library():

    book_repo = BookRepository()
    copy_repo = CopyRepository()
    loan_repo = LoanRepository()

    book = Book(
        title="Python Basics",
        author="John",
        isbn="12345"
    )

    book_repo.add(book)

    copy = Copy(
        copy_id="C001",
        book=book
    )

    copy_repo.add(copy)

    service = LibraryService(
        book_repo,
        copy_repo,
        loan_repo
    )

    return service, copy


def test_successful_checkout(setup_library):

    service, copy = setup_library

    loan = service.checkout(
        "12345",
        "Shamini"
    )

    assert loan.borrower_name == "Shamini"
    assert loan.due_date == date.today() + timedelta(days=14)
    assert loan.returned is False
    assert copy.is_available is False


def test_checkout_no_copies_available(setup_library):

    service, copy = setup_library

    service.checkout("12345", "Student 1")

    with pytest.raises(NoCopyAvailableError):
        service.checkout("12345", "Student 2")


def test_successful_return(setup_library):

    service, copy = setup_library

    loan = service.checkout(
        "12345",
        "Shamini"
    )

    returned_loan = service.return_copy(loan.loan_id)

    assert returned_loan.returned is True
    assert copy.is_available is True


def test_return_already_returned_loan(setup_library):

    service, copy = setup_library

    loan = service.checkout(
        "12345",
        "Shamini"
    )

    service.return_copy(loan.loan_id)

    with pytest.raises(LoanAlreadyReturnedError):
        service.return_copy(loan.loan_id)


def test_return_invalid_loan_id(setup_library):

    service, copy = setup_library

    with pytest.raises(LoanNotFoundError):
        service.return_copy("INVALID-ID")
