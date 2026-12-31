
from models import Book, Copy, Loan


# =====================================
# 1. IN-MEMORY BOOK REPOSITORY
# =====================================

class BookRepository:

    def __init__(self):
        self.books = {}

    def add(self, book):
        self.books[book.isbn] = book

    def get(self, isbn):
        return self.books.get(isbn)

    def list_all(self):
        return list(self.books.values())


# =====================================
# 2. IN-MEMORY COPY REPOSITORY
# =====================================

class CopyRepository:

    def __init__(self):
        self.copies = {}

    def add(self, copy):
        self.copies[copy.copy_id] = copy

    def get(self, copy_id):
        return self.copies.get(copy_id)

    def list_all(self):
        return list(self.copies.values())

    def list_by_isbn(self, isbn):
        return [
            copy for copy in self.copies.values()
            if copy.book.isbn == isbn
        ]


# =====================================
# 3. IN-MEMORY LOAN REPOSITORY
# =====================================

class LoanRepository:

    def __init__(self):
        self.loans = {}

    def add(self, loan):
        self.loans[loan.loan_id] = loan

    def get(self, loan_id):
        return self.loans.get(loan_id)

    def list_all(self):
        return list(self.loans.values())


# =====================================
# 4. DEFAULT IN-MEMORY SERVICE
# =====================================

def create_default_service():

    from library_service import LibraryService

    book_repository = BookRepository()
    copy_repository = CopyRepository()
    loan_repository = LoanRepository()

    service = LibraryService(
        book_repository,
        copy_repository,
        loan_repository
    )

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

    for isbn, title, author, number_of_copies in books:

        book = Book(
            isbn=isbn,
            title=title,
            author=author
        )

        book_repository.add(book)

        for number in range(1, number_of_copies + 1):

            copy = Copy(
                copy_id=f"{isbn}-C{number}",
                book=book,
                is_available=True
            )

            copy_repository.add(copy)

    return service


# =====================================
# 5. CONFIGURED SERVICE
# =====================================

def create_configured_service(db_path=None):

    from library_service import LibraryService
    from config import STORAGE_BACKEND, DATABASE_PATH

    # MEMORY MODE
    if STORAGE_BACKEND == "memory":

        return create_default_service()

    # SQLITE MODE
    if STORAGE_BACKEND == "sqlite":

        from database.connection import initialize_database

        from repositories.sqlite_repositories import (
            SqliteBookRepository,
            SqliteCopyRepository,
            SqliteLoanRepository,
            seed_default_data
        )

        if db_path is None:
            db_path = DATABASE_PATH

        initialize_database(db_path)

        seed_default_data(db_path)

        book_repository = SqliteBookRepository(db_path)

        copy_repository = SqliteCopyRepository(db_path)

        loan_repository = SqliteLoanRepository(db_path)

        return LibraryService(
            book_repository,
            copy_repository,
            loan_repository
        )

    raise ValueError(
        "Unsupported storage backend"
    )
