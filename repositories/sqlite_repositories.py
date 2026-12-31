
from datetime import date

from database.connection import get_connection
from models import Book, Copy, Loan


class SqliteBookRepository:
    def __init__(self, db_path=None):
        self.db_path = db_path

    def add(self, book):
        connection = get_connection(self.db_path)

        try:
            connection.execute(
                """
                INSERT OR REPLACE INTO books
                (isbn, title, author)
                VALUES (?, ?, ?)
                """,
                (book.isbn, book.title, book.author)
            )
            connection.commit()
        finally:
            connection.close()

    def get(self, isbn):
        connection = get_connection(self.db_path)

        try:
            row = connection.execute(
                """
                SELECT isbn, title, author
                FROM books
                WHERE isbn = ?
                """,
                (isbn,)
            ).fetchone()

            if row is None:
                return None

            return Book(
                isbn=row["isbn"],
                title=row["title"],
                author=row["author"]
            )
        finally:
            connection.close()

    def list_all(self):
        connection = get_connection(self.db_path)

        try:
            rows = connection.execute(
                """
                SELECT isbn, title, author
                FROM books
                ORDER BY isbn
                """
            ).fetchall()

            return [
                Book(
                    isbn=row["isbn"],
                    title=row["title"],
                    author=row["author"]
                )
                for row in rows
            ]
        finally:
            connection.close()


class SqliteCopyRepository:
    def __init__(self, db_path=None):
        self.db_path = db_path

    def add(self, copy):
        connection = get_connection(self.db_path)

        try:
            connection.execute(
                """
                INSERT OR REPLACE INTO copies
                (copy_id, isbn, is_available)
                VALUES (?, ?, ?)
                """,
                (
                    copy.copy_id,
                    copy.book.isbn,
                    int(copy.is_available)
                )
            )
            connection.commit()
        finally:
            connection.close()

    def get(self, copy_id):
        connection = get_connection(self.db_path)

        try:
            row = connection.execute(
                """
                SELECT
                    c.copy_id,
                    c.is_available,
                    b.isbn,
                    b.title,
                    b.author
                FROM copies c
                JOIN books b ON c.isbn = b.isbn
                WHERE c.copy_id = ?
                """,
                (copy_id,)
            ).fetchone()

            if row is None:
                return None

            book = Book(
                isbn=row["isbn"],
                title=row["title"],
                author=row["author"]
            )

            return Copy(
                copy_id=row["copy_id"],
                book=book,
                is_available=bool(row["is_available"])
            )
        finally:
            connection.close()

    def list_all(self):
        connection = get_connection(self.db_path)

        try:
            rows = connection.execute(
                """
                SELECT
                    c.copy_id,
                    c.is_available,
                    b.isbn,
                    b.title,
                    b.author
                FROM copies c
                JOIN books b ON c.isbn = b.isbn
                ORDER BY c.copy_id
                """
            ).fetchall()

            copies = []

            for row in rows:
                book = Book(
                    isbn=row["isbn"],
                    title=row["title"],
                    author=row["author"]
                )

                copies.append(
                    Copy(
                        copy_id=row["copy_id"],
                        book=book,
                        is_available=bool(row["is_available"])
                    )
                )

            return copies
        finally:
            connection.close()

    def list_by_isbn(self, isbn):
        connection = get_connection(self.db_path)

        try:
            rows = connection.execute(
                """
                SELECT
                    c.copy_id,
                    c.is_available,
                    b.isbn,
                    b.title,
                    b.author
                FROM copies c
                JOIN books b ON c.isbn = b.isbn
                WHERE c.isbn = ?
                ORDER BY c.copy_id
                """,
                (isbn,)
            ).fetchall()

            copies = []

            for row in rows:
                book = Book(
                    isbn=row["isbn"],
                    title=row["title"],
                    author=row["author"]
                )

                copies.append(
                    Copy(
                        copy_id=row["copy_id"],
                        book=book,
                        is_available=bool(row["is_available"])
                    )
                )

            return copies
        finally:
            connection.close()

    def checkout_and_create_loan(self, isbn, borrower_name, due_date):
        """
        Atomically select an available copy and create a loan.
        BEGIN IMMEDIATE prevents competing writers from
        simultaneously checking out the same last copy.
        """

        from library_service import (
            BookNotFoundError,
            NoCopyAvailableError
        )

        connection = get_connection(self.db_path)

        try:
            connection.execute("BEGIN IMMEDIATE")

            book_row = connection.execute(
                """
                SELECT isbn, title, author
                FROM books
                WHERE isbn = ?
                """,
                (isbn,)
            ).fetchone()

            if book_row is None:
                raise BookNotFoundError("Book not found")

            copy_row = connection.execute(
                """
                SELECT copy_id
                FROM copies
                WHERE isbn = ? AND is_available = 1
                ORDER BY copy_id
                LIMIT 1
                """,
                (isbn,)
            ).fetchone()

            if copy_row is None:
                raise NoCopyAvailableError(
                    "No copies available for this book"
                )

            copy_id = copy_row["copy_id"]

            update_result = connection.execute(
                """
                UPDATE copies
                SET is_available = 0
                WHERE copy_id = ? AND is_available = 1
                """,
                (copy_id,)
            )

            if update_result.rowcount != 1:
                raise NoCopyAvailableError(
                    "No copies available for this book"
                )

            existing_ids = connection.execute(
                """
                SELECT loan_id
                FROM loans
                """
            ).fetchall()

            highest_number = 0

            for row in existing_ids:
                loan_id = row["loan_id"]

                if (
                    loan_id.startswith("L")
                    and loan_id[1:].isdigit()
                ):
                    highest_number = max(
                        highest_number,
                        int(loan_id[1:])
                    )

            loan_id = f"L{highest_number + 1:04d}"

            connection.execute(
                """
                INSERT INTO loans
                (loan_id, copy_id, borrower_name, due_date, returned)
                VALUES (?, ?, ?, ?, 0)
                """,
                (
                    loan_id,
                    copy_id,
                    borrower_name,
                    due_date.isoformat()
                )
            )

            connection.commit()

            book = Book(
                isbn=book_row["isbn"],
                title=book_row["title"],
                author=book_row["author"]
            )

            copy = Copy(
                copy_id=copy_id,
                book=book,
                is_available=False
            )

            return Loan(
                loan_id=loan_id,
                copy=copy,
                borrower_name=borrower_name,
                due_date=due_date,
                returned=False
            )

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()


class SqliteLoanRepository:
    def __init__(self, db_path=None):
        self.db_path = db_path

    def _loan_from_row(self, row):
        book = Book(
            isbn=row["isbn"],
            title=row["title"],
            author=row["author"]
        )

        copy = Copy(
            copy_id=row["copy_id"],
            book=book,
            is_available=bool(row["is_available"])
        )

        return Loan(
            loan_id=row["loan_id"],
            copy=copy,
            borrower_name=row["borrower_name"],
            due_date=date.fromisoformat(row["due_date"]),
            returned=bool(row["returned"])
        )

    def add(self, loan):
        connection = get_connection(self.db_path)

        try:
            connection.execute(
                """
                INSERT INTO loans
                (loan_id, copy_id, borrower_name, due_date, returned)
                VALUES (?, ?, ?, ?, ?)
                """,
                (
                    loan.loan_id,
                    loan.copy.copy_id,
                    loan.borrower_name,
                    loan.due_date.isoformat(),
                    int(loan.returned)
                )
            )
            connection.commit()
        finally:
            connection.close()

    def get(self, loan_id):
        connection = get_connection(self.db_path)

        try:
            row = connection.execute(
                """
                SELECT
                    l.loan_id,
                    l.borrower_name,
                    l.due_date,
                    l.returned,
                    c.copy_id,
                    c.is_available,
                    b.isbn,
                    b.title,
                    b.author
                FROM loans l
                JOIN copies c ON l.copy_id = c.copy_id
                JOIN books b ON c.isbn = b.isbn
                WHERE l.loan_id = ?
                """,
                (loan_id,)
            ).fetchone()

            if row is None:
                return None

            return self._loan_from_row(row)
        finally:
            connection.close()

    def list_all(self):
        connection = get_connection(self.db_path)

        try:
            rows = connection.execute(
                """
                SELECT
                    l.loan_id,
                    l.borrower_name,
                    l.due_date,
                    l.returned,
                    c.copy_id,
                    c.is_available,
                    b.isbn,
                    b.title,
                    b.author
                FROM loans l
                JOIN copies c ON l.copy_id = c.copy_id
                JOIN books b ON c.isbn = b.isbn
                ORDER BY l.loan_id
                """
            ).fetchall()

            return [
                self._loan_from_row(row)
                for row in rows
            ]
        finally:
            connection.close()

    def return_loan(self, loan_id):
        """
        Atomically mark a loan returned and make its copy available.
        """

        from library_service import (
            LoanNotFoundError,
            LoanAlreadyReturnedError
        )

        connection = get_connection(self.db_path)

        try:
            connection.execute("BEGIN IMMEDIATE")

            row = connection.execute(
                """
                SELECT copy_id, returned
                FROM loans
                WHERE loan_id = ?
                """,
                (loan_id,)
            ).fetchone()

            if row is None:
                raise LoanNotFoundError("Loan not found")

            if row["returned"]:
                raise LoanAlreadyReturnedError(
                    "This book has already been returned"
                )

            connection.execute(
                """
                UPDATE loans
                SET returned = 1
                WHERE loan_id = ?
                """,
                (loan_id,)
            )

            connection.execute(
                """
                UPDATE copies
                SET is_available = 1
                WHERE copy_id = ?
                """,
                (row["copy_id"],)
            )

            connection.commit()

        except Exception:
            connection.rollback()
            raise

        finally:
            connection.close()

        return self.get(loan_id)


def seed_default_data(db_path=None):
    """
    Insert the original 20 books and their copies.
    Existing records are not overwritten.
    """

    books = [
        ("B001", "Python", "John Smith", 2),
        ("B002", "Python Basics", "David Miller", 2),
        ("B003", "Advanced Python", "Robert Brown", 2),
        ("B004", "Python Programming", "John Miller", 2),
        ("B005", "Java", "James Gosling", 0),
        ("B006", "Java Basics", "David Smith", 2),
        ("B007", "Advanced Java", "Robert Miller", 2),
        ("B008", "Java Programming", "John Brown", 2),
        ("B009", "Data Structures", "Mark Allen", 2),
        ("B010", "Data Structures in Python", "David Miller", 2),
        ("B011", "Algorithms", "Thomas Cormen", 2),
        ("B012", "Python Algorithms", "Mark Smith", 2),
        ("B013", "Web Development", "Sarah Johnson", 2),
        ("B014", "FastAPI Guide", "Python Expert", 2),
        ("B015", "Flask for Beginners", "David Brown", 2),
        ("B016", "Machine Learning", "Andrew Ng", 2),
        ("B017", "Deep Learning", "Ian Goodfellow", 2),
        ("B018", "Database Management", "Abraham Silberschatz", 2),
        ("B019", "Software Engineering", "Roger Pressman", 2),
        ("B020", "Computer Networks", "James Kurose", 2),
    ]

    connection = get_connection(db_path)

    try:
        connection.execute("BEGIN IMMEDIATE")

        for isbn, title, author, number_of_copies in books:
            connection.execute(
                """
                INSERT OR IGNORE INTO books
                (isbn, title, author)
                VALUES (?, ?, ?)
                """,
                (isbn, title, author)
            )

            for number in range(1, number_of_copies + 1):
                copy_id = f"{isbn}-C{number}"

                connection.execute(
                    """
                    INSERT OR IGNORE INTO copies
                    (copy_id, isbn, is_available)
                    VALUES (?, ?, 1)
                    """,
                    (copy_id, isbn)
                )

        connection.commit()

    except Exception:
        connection.rollback()
        raise

    finally:
        connection.close()
