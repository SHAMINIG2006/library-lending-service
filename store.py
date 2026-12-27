
from models import Book, Copy, Loan


class BookRepository:

    def __init__(self):
        self.books = {}

    def add(self, book: Book):
        self.books[book.isbn] = book

    def get(self, isbn: str):
        return self.books.get(isbn)

    def list(self):
        return list(self.books.values())


class CopyRepository:

    def __init__(self):
        self.copies = {}

    def add(self, copy: Copy):
        self.copies[copy.copy_id] = copy

    def get(self, copy_id: str):
        return self.copies.get(copy_id)

    def list(self):
        return list(self.copies.values())

    def list_by_isbn(self, isbn: str):
        return [
            copy
            for copy in self.copies.values()
            if copy.book.isbn == isbn
        ]


class LoanRepository:

    def __init__(self):
        self.loans = {}

    def add(self, loan: Loan):
        self.loans[loan.loan_id] = loan

    def get(self, loan_id: str):
        return self.loans.get(loan_id)

    def list(self):
        return list(self.loans.values())
