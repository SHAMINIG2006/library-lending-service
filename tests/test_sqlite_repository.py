
from datetime import date

import pytest

from database.connection import (
    get_connection,
    initialize_database
)

from models import Book, Copy, Loan

from repositories.sqlite_repositories import (
    SqliteBookRepository,
    SqliteCopyRepository,
    SqliteLoanRepository
)


@pytest.fixture
def db_path(tmp_path):
    """Create a fresh temporary SQLite database."""

    path = tmp_path / "test_library.db"

    initialize_database(path)

    return path


@pytest.fixture
def repositories(db_path):
    """Create all SQLite repositories."""

    return {
        "books": SqliteBookRepository(db_path),
        "copies": SqliteCopyRepository(db_path),
        "loans": SqliteLoanRepository(db_path)
    }


def test_book_repository_add_get_and_list(repositories):
    books = repositories["books"]

    book = Book(
        isbn="TEST001",
        title="Python Basics",
        author="John Smith"
    )

    books.add(book)

    found = books.get("TEST001")

    assert found is not None
    assert found.isbn == "TEST001"
    assert found.title == "Python Basics"
    assert found.author == "John Smith"

    all_books = books.list_all()

    assert len(all_books) == 1
    assert all_books[0].isbn == "TEST001"


def test_book_repository_get_unknown_book(repositories):
    books = repositories["books"]

    assert books.get("UNKNOWN") is None


def test_copy_repository_add_get_and_list(repositories):
    books = repositories["books"]
    copies = repositories["copies"]

    book = Book(
        isbn="TEST002",
        title="Java Basics",
        author="James Smith"
    )

    books.add(book)

    copy = Copy(
        copy_id="TEST002-C1",
        book=book,
        is_available=True
    )

    copies.add(copy)

    found = copies.get("TEST002-C1")

    assert found is not None
    assert found.copy_id == "TEST002-C1"
    assert found.book.isbn == "TEST002"
    assert found.is_available is True

    all_copies = copies.list_all()

    assert len(all_copies) == 1


def test_copy_repository_list_by_isbn(repositories):
    books = repositories["books"]
    copies = repositories["copies"]

    book = Book(
        isbn="TEST003",
        title="Database Systems",
        author="David Smith"
    )

    books.add(book)

    copies.add(
        Copy("TEST003-C1", book, True)
    )

    copies.add(
        Copy("TEST003-C2", book, False)
    )

    result = copies.list_by_isbn("TEST003")

    assert len(result) == 2
    assert result[0].copy_id == "TEST003-C1"
    assert result[1].copy_id == "TEST003-C2"

    assert result[0].is_available is True
    assert result[1].is_available is False


def test_copy_repository_get_unknown_copy(repositories):
    copies = repositories["copies"]

    assert copies.get("UNKNOWN-COPY") is None


def test_loan_repository_add_get_and_list(repositories):
    books = repositories["books"]
    copies = repositories["copies"]
    loans = repositories["loans"]

    book = Book(
        isbn="TEST004",
        title="Algorithms",
        author="Robert Smith"
    )

    books.add(book)

    copy = Copy(
        copy_id="TEST004-C1",
        book=book,
        is_available=False
    )

    copies.add(copy)

    loan = Loan(
        loan_id="L0001",
        copy=copy,
        borrower_name="Shamini",
        due_date=date(2027, 1, 10),
        returned=False
    )

    loans.add(loan)

    found = loans.get("L0001")

    assert found is not None
    assert found.loan_id == "L0001"
    assert found.borrower_name == "Shamini"
    assert found.copy.copy_id == "TEST004-C1"
    assert found.due_date == date(2027, 1, 10)
    assert found.returned is False

    all_loans = loans.list_all()

    assert len(all_loans) == 1
    assert all_loans[0].loan_id == "L0001"


def test_loan_repository_get_unknown_loan(repositories):
    loans = repositories["loans"]

    assert loans.get("UNKNOWN") is None


def test_checkout_and_create_loan(repositories):
    books = repositories["books"]
    copies = repositories["copies"]

    book = Book(
        isbn="TEST005",
        title="FastAPI",
        author="Python Expert"
    )

    books.add(book)

    copies.add(
        Copy("TEST005-C1", book, True)
    )

    loan = copies.checkout_and_create_loan(
        isbn="TEST005",
        borrower_name="Shamini",
        due_date=date(2027, 1, 10)
    )

    assert loan.loan_id == "L0001"
    assert loan.borrower_name == "Shamini"
    assert loan.copy.copy_id == "TEST005-C1"
    assert loan.returned is False

    updated_copy = copies.get("TEST005-C1")

    assert updated_copy.is_available is False

    active_loans = repositories["loans"].list_all()

    assert len(active_loans) == 1


def test_checkout_without_available_copy(repositories):
    from library_service import NoCopyAvailableError

    books = repositories["books"]
    copies = repositories["copies"]

    book = Book(
        isbn="TEST006",
        title="Unavailable Book",
        author="Test Author"
    )

    books.add(book)

    copies.add(
        Copy("TEST006-C1", book, False)
    )

    with pytest.raises(NoCopyAvailableError):
        copies.checkout_and_create_loan(
            isbn="TEST006",
            borrower_name="User",
            due_date=date(2027, 1, 10)
        )


def test_checkout_unknown_book(repositories):
    from library_service import BookNotFoundError

    copies = repositories["copies"]

    with pytest.raises(BookNotFoundError):
        copies.checkout_and_create_loan(
            isbn="UNKNOWN",
            borrower_name="User",
            due_date=date(2027, 1, 10)
        )


def test_return_loan(repositories):
    books = repositories["books"]
    copies = repositories["copies"]
    loans = repositories["loans"]

    book = Book(
        isbn="TEST007",
        title="Software Engineering",
        author="Pressman"
    )

    books.add(book)

    copies.add(
        Copy("TEST007-C1", book, True)
    )

    loan = copies.checkout_and_create_loan(
        isbn="TEST007",
        borrower_name="Shamini",
        due_date=date(2027, 1, 10)
    )

    loans.return_loan(loan.loan_id)

    returned_loan = loans.get(loan.loan_id)

    assert returned_loan.returned is True

    available_copy = copies.get("TEST007-C1")

    assert available_copy.is_available is True


def test_return_unknown_loan(repositories):
    from library_service import LoanNotFoundError

    loans = repositories["loans"]

    with pytest.raises(LoanNotFoundError):
        loans.return_loan("UNKNOWN")


def test_return_same_loan_twice(repositories):
    from library_service import LoanAlreadyReturnedError

    books = repositories["books"]
    copies = repositories["copies"]
    loans = repositories["loans"]

    book = Book(
        isbn="TEST008",
        title="Testing Book",
        author="Test Author"
    )

    books.add(book)

    copies.add(
        Copy("TEST008-C1", book, True)
    )

    loan = copies.checkout_and_create_loan(
        isbn="TEST008",
        borrower_name="User",
        due_date=date(2027, 1, 10)
    )

    loans.return_loan(loan.loan_id)

    with pytest.raises(LoanAlreadyReturnedError):
        loans.return_loan(loan.loan_id)


def test_foreign_key_constraint(db_path):
    connection = get_connection(db_path)

    try:
        with pytest.raises(Exception):
            connection.execute(
                """
                INSERT INTO copies
                (copy_id, isbn, is_available)
                VALUES (?, ?, ?)
                """,
                ("INVALID-COPY", "UNKNOWN-ISBN", 1)
            )

        connection.rollback()

        foreign_keys = connection.execute(
            "PRAGMA foreign_keys"
        ).fetchone()[0]

        assert foreign_keys == 1

    finally:
        connection.close()


def test_unique_active_loan_constraint(db_path):
    connection = get_connection(db_path)

    try:
        connection.execute(
            """
            INSERT INTO books (isbn, title, author)
            VALUES (?, ?, ?)
            """,
            ("TEST009", "Database Book", "Author")
        )

        connection.execute(
            """
            INSERT INTO copies (copy_id, isbn, is_available)
            VALUES (?, ?, ?)
            """,
            ("TEST009-C1", "TEST009", 0)
        )

        connection.execute(
            """
            INSERT INTO loans
            (loan_id, copy_id, borrower_name, due_date, returned)
            VALUES (?, ?, ?, ?, ?)
            """,
            (
                "L0001",
                "TEST009-C1",
                "User A",
                "2027-01-10",
                0
            )
        )

        with pytest.raises(Exception):
            connection.execute(
                """
                INSERT INTO loans
                (loan_id, copy_id, borrower_name, due_date, returned)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    "L0002",
                    "TEST009-C1",
                    "User B",
                    "2027-01-10",
                    0
                )
            )

        connection.rollback()

    finally:
        connection.close()
