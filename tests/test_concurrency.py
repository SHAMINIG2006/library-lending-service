
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path
from threading import Barrier
import sqlite3

from database.connection import (
    get_connection,
    initialize_database
)
from library_service import NoCopyAvailableError
from repositories.sqlite_repositories import SqliteCopyRepository


def test_two_concurrent_checkouts_for_last_copy(tmp_path):
    """
    Verify that only one of two concurrent checkout attempts
    can borrow the last available physical copy.

    Uses a real temporary SQLite database and separate
    database connections through the repository.
    """

    # Create a temporary SQLite database.
    db_path = tmp_path / "concurrency_test.db"

    initialize_database(db_path)

    # Insert one book and exactly one available copy.
    connection = get_connection(db_path)

    try:
        connection.execute(
            """
            INSERT INTO books (isbn, title, author)
            VALUES (?, ?, ?)
            """,
            ("TEST001", "Python Basics", "Test Author")
        )

        connection.execute(
            """
            INSERT INTO copies (copy_id, isbn, is_available)
            VALUES (?, ?, ?)
            """,
            ("TEST001-C1", "TEST001", 1)
        )

        connection.commit()

    finally:
        connection.close()

    # Both threads wait here before attempting checkout.
    barrier = Barrier(2)

    def attempt_checkout(borrower_name):
        repository = SqliteCopyRepository(db_path)

        try:
            barrier.wait(timeout=10)

            loan = repository.checkout_and_create_loan(
                isbn="TEST001",
                borrower_name=borrower_name,
                due_date=date(2027, 1, 10)
            )

            return {
                "status": "SUCCESS",
                "borrower": borrower_name,
                "loan_id": loan.loan_id
            }

        except NoCopyAvailableError:
            return {
                "status": "FAILURE",
                "borrower": borrower_name,
                "message": "No copies available"
            }

    # Run two checkout attempts concurrently.
    with ThreadPoolExecutor(max_workers=2) as executor:

        future1 = executor.submit(
            attempt_checkout,
            "User A"
        )

        future2 = executor.submit(
            attempt_checkout,
            "User B"
        )

        results = [
            future1.result(timeout=20),
            future2.result(timeout=20)
        ]

    # Verify exactly one checkout succeeded.
    successful = [
        result for result in results
        if result["status"] == "SUCCESS"
    ]

    failed = [
        result for result in results
        if result["status"] == "FAILURE"
    ]

    assert len(successful) == 1
    assert len(failed) == 1

    assert failed[0]["message"] == "No copies available"

    # Verify actual database state.
    connection = get_connection(db_path)

    try:
        active_loans = connection.execute(
            """
            SELECT COUNT(*)
            FROM loans
            WHERE copy_id = ?
            AND returned = 0
            """,
            ("TEST001-C1",)
        ).fetchone()[0]

        available_copies = connection.execute(
            """
            SELECT COUNT(*)
            FROM copies
            WHERE copy_id = ?
            AND is_available = 1
            """,
            ("TEST001-C1",)
        ).fetchone()[0]

        assert active_loans == 1
        assert available_copies == 0

    finally:
        connection.close()

    print("\nConcurrent checkout results:")

    for result in results:
        print(result)

    print("\nConcurrency protection verified successfully!")
