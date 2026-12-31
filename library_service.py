
from datetime import date, timedelta

from models import Loan
from cache.lru_cache import LRUCache


class NoCopyAvailableError(Exception):
    pass


class LoanNotFoundError(Exception):
    pass


class BookNotFoundError(Exception):
    pass


class LoanAlreadyReturnedError(Exception):
    pass


class LibraryService:

    def __init__(
        self,
        book_repository,
        copy_repository,
        loan_repository,
        search_cache=None
    ):

        self.book_repository = book_repository
        self.copy_repository = copy_repository
        self.loan_repository = loan_repository

        # LRU cache for repeated book searches
        self.search_cache = (
            search_cache
            if search_cache is not None
            else LRUCache(100)
        )

    # Clear cached search results
    def invalidate_search_cache(self):

        self.search_cache.clear()

    # 1. Checkout a book
    def checkout(self, isbn, borrower_name):

        if hasattr(
            self.copy_repository,
            "checkout_and_create_loan"
        ):

            loan = self.copy_repository.checkout_and_create_loan(
                isbn,
                borrower_name,
                date.today() + timedelta(days=14)
            )

            self.invalidate_search_cache()

            return loan

        book = self.book_repository.get(isbn)

        if book is None:
            raise BookNotFoundError("Book not found")

        copies = self.copy_repository.list_by_isbn(isbn)

        available_copy = next(
            (
                copy for copy in copies
                if copy.is_available
            ),
            None
        )

        if available_copy is None:
            raise NoCopyAvailableError(
                "No copies available for this book"
            )

        loan_id = (
            f"L{len(self.loan_repository.list_all()) + 1:04d}"
        )

        loan = Loan(
            loan_id=loan_id,
            copy=available_copy,
            borrower_name=borrower_name,
            due_date=date.today() + timedelta(days=14)
        )

        available_copy.is_available = False

        self.loan_repository.add(loan)

        self.invalidate_search_cache()

        return loan

    # 2. Return a book
    def return_copy(self, loan_id):

        if hasattr(self.loan_repository, "return_loan"):

            loan = self.loan_repository.return_loan(loan_id)

            self.invalidate_search_cache()

            return loan

        loan = self.loan_repository.get(loan_id)

        if loan is None:
            raise LoanNotFoundError("Loan not found")

        if loan.returned:
            raise LoanAlreadyReturnedError(
                "This book has already been returned"
            )

        loan.returned = True
        loan.copy.is_available = True

        self.invalidate_search_cache()

        return loan

    # 3. Get loan details
    def get_loan(self, loan_id):

        loan = self.loan_repository.get(loan_id)

        if loan is None:
            raise LoanNotFoundError("Loan not found")

        return loan

    # 4. Get all books
    def list_books(self):

        return self.book_repository.list_all()

    # 5. Search books with LRU caching and relevance ranking
    def search_books(self, query):

        query = query.strip().casefold()

        if not query:
            return []

        # Check cache first
        cached_results = self.search_cache.get(query)

        if cached_results is not None:
            return cached_results

        # Cache miss: retrieve books from repository
        books = self.book_repository.list_all()

        scored_results = []

        for book in books:

            score = 0

            title = book.title.casefold()
            author = book.author.casefold()

            # Exact title match: +10
            if title == query:
                score += 10

            # Title contains query: +5
            if query in title:
                score += 5

            # Author contains query: +3
            if query in author:
                score += 3

            if score > 0:
                scored_results.append((score, book))

        # Highest relevance score first
        sorted_results = sorted(
            scored_results,
            key=lambda item: item[0],
            reverse=True
        )

        # Return only top 10 books
        results = [
            book
            for score, book in sorted_results[:10]
        ]

        # Store results in LRU cache
        self.search_cache.put(query, results)

        return results
