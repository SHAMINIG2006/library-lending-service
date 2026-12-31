
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from store import create_configured_service
from library_service import (
    NoCopyAvailableError,
    LoanNotFoundError,
    BookNotFoundError,
    LoanAlreadyReturnedError
)


# Request body model

class CheckoutRequest(BaseModel):

    isbn: str = Field(min_length=1)
    borrower_name: str = Field(min_length=1)


# Create application

def create_app(service=None):

    if service is None:
        service = create_configured_service()

    app = FastAPI(
        title="Library Lending Service API",
        description="API for book lending and ranked book search",
        version="1.0.0"
    )

    app.state.library_service = service

    # Convert book object into JSON-friendly dictionary

    def book_to_dict(book):

        copies = service.copy_repository.list_by_isbn(
            book.isbn
        )

        available = sum(
            1 for copy in copies if copy.is_available
        )

        return {
            "isbn": book.isbn,
            "title": book.title,
            "author": book.author,
            "total_copies": len(copies),
            "available_copies": available
        }

    # Convert loan object into JSON-friendly dictionary

    def loan_to_dict(loan):

        return {
            "loan_id": loan.loan_id,
            "isbn": loan.copy.book.isbn,
            "book_title": loan.copy.book.title,
            "borrower_name": loan.borrower_name,
            "due_date": loan.due_date.isoformat(),
            "returned": loan.returned
        }

    # 1. Checkout API

    @app.post("/checkout")
    def checkout_book(request: CheckoutRequest):

        try:

            loan = service.checkout(
                request.isbn,
                request.borrower_name
            )

            return loan_to_dict(loan)

        except NoCopyAvailableError as error:

            raise HTTPException(
                status_code=409,
                detail=str(error)
            )

        except BookNotFoundError as error:

            raise HTTPException(
                status_code=404,
                detail=str(error)
            )

    # 2. Return API

    @app.post("/return/{loan_id}")
    def return_book(loan_id: str):

        try:

            loan = service.return_copy(loan_id)

            return loan_to_dict(loan)

        except LoanNotFoundError as error:

            raise HTTPException(
                status_code=404,
                detail=str(error)
            )

        except LoanAlreadyReturnedError as error:

            raise HTTPException(
                status_code=409,
                detail=str(error)
            )

    # 3. Get all books API

    @app.get("/books")
    def get_books():

        books = service.list_books()

        return [
            book_to_dict(book)
            for book in books
        ]

    # 4. Get loan details API

    @app.get("/loans/{loan_id}")
    def get_loan(loan_id: str):

        try:

            loan = service.get_loan(loan_id)

            return loan_to_dict(loan)

        except LoanNotFoundError as error:

            raise HTTPException(
                status_code=404,
                detail=str(error)
            )

    # 5. Search books API

    @app.get("/books/search")
    def search_books(q: str):

        if not q.strip():

            raise HTTPException(
                status_code=422,
                detail="Search query cannot be empty"
            )

        results = service.search_books(q)

        return [
            book_to_dict(book)
            for book in results
        ]
    @app.get("/")
    def home():
        return {
        "message": "Welcome to Library Lending Service API",
        "docs": "/docs",
        "status": "running"
    }

    
    
    

    return app


# Application instance

app = create_app()
