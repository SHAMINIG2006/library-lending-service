
import logging
import time

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from store import create_configured_service
from models import Book

from library_service import (
    NoCopyAvailableError,
    LoanNotFoundError,
    BookNotFoundError,
    LoanAlreadyReturnedError
)


# =====================================
# LOGGING CONFIGURATION
# =====================================

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(name)s | %(message)s"
)

logger = logging.getLogger("library_api")


# =====================================
# 1. REQUEST BODY MODELS
# =====================================

class CheckoutRequest(BaseModel):

    isbn: str = Field(min_length=1)
    borrower_name: str = Field(min_length=1)


class ImportBookRequest(BaseModel):

    title: str = Field(min_length=1)
    author: str = Field(min_length=1)
    isbn: str = Field(min_length=1)


class ImportBooksRequest(BaseModel):

    books: list[ImportBookRequest] = Field(min_length=1)


# =====================================
# 2. CREATE APPLICATION
# =====================================

def create_app(service=None):

    if service is None:
        service = create_configured_service()

    app = FastAPI(
        title="Library Lending Service API",
        description="API for book lending, ranked search and bulk import",
        version="1.1.0"
    )

    app.state.library_service = service

    # =================================
    # REQUEST LOGGING MIDDLEWARE
    # =================================

    @app.middleware("http")
    async def log_requests(request, call_next):

        start_time = time.perf_counter()

        try:

            response = await call_next(request)

            duration = (
                time.perf_counter() - start_time
            ) * 1000

            log_message = (
                f"{request.method} {request.url.path} "
                f"status={response.status_code} "
                f"duration_ms={duration:.2f}"
            )

            if response.status_code >= 500:
                logger.error(log_message)

            elif response.status_code >= 400:
                logger.warning(log_message)

            else:
                logger.info(log_message)

            return response

        except Exception:

            logger.exception(
                "Unhandled exception during %s %s",
                request.method,
                request.url.path
            )

            raise

    # =================================
    # BOOK RESPONSE CONVERSION
    # =================================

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

    # =================================
    # LOAN RESPONSE CONVERSION
    # =================================

    def loan_to_dict(loan):

        return {
            "loan_id": loan.loan_id,
            "isbn": loan.copy.book.isbn,
            "book_title": loan.copy.book.title,
            "borrower_name": loan.borrower_name,
            "due_date": loan.due_date.isoformat(),
            "returned": loan.returned
        }

    # =================================
    # 1. CHECKOUT API
    # =================================

    @app.post("/checkout")
    def checkout_book(request: CheckoutRequest):

        try:

            loan = service.checkout(
                request.isbn,
                request.borrower_name
            )

            logger.info(
                "Book checkout successful: ISBN=%s Borrower=%s",
                request.isbn,
                request.borrower_name
            )

            return loan_to_dict(loan)

        except NoCopyAvailableError as error:

            logger.warning(
                "Checkout failed: No copies available for ISBN=%s",
                request.isbn
            )

            raise HTTPException(
                status_code=409,
                detail=str(error)
            )

        except BookNotFoundError as error:

            logger.warning(
                "Checkout failed: Book not found ISBN=%s",
                request.isbn
            )

            raise HTTPException(
                status_code=404,
                detail=str(error)
            )

    # =================================
    # 2. RETURN API
    # =================================

    @app.post("/return/{loan_id}")
    def return_book(loan_id: str):

        try:

            loan = service.return_copy(loan_id)

            logger.info(
                "Book returned successfully: Loan ID=%s",
                loan_id
            )

            return loan_to_dict(loan)

        except LoanNotFoundError as error:

            logger.warning(
                "Return failed: Loan not found ID=%s",
                loan_id
            )

            raise HTTPException(
                status_code=404,
                detail=str(error)
            )

        except LoanAlreadyReturnedError as error:

            logger.warning(
                "Return failed: Loan already returned ID=%s",
                loan_id
            )

            raise HTTPException(
                status_code=409,
                detail=str(error)
            )

    # =================================
    # 3. BULK IMPORT BOOKS API
    # =================================

    @app.post("/books/import")
    def import_books(request: ImportBooksRequest):

        books = [
            Book(
                title=book.title,
                author=book.author,
                isbn=book.isbn
            )
            for book in request.books
        ]

        result = service.import_books(books)

        logger.info(
            "Bulk import completed: received=%s imported=%s duplicates=%s",
            result["total_received"],
            result["imported"],
            result["skipped_duplicates"]
        )

        return result

    # =================================
    # 4. GET ALL BOOKS API
    # =================================

    @app.get("/books")
    def get_books():

        books = service.list_books()

        return [
            book_to_dict(book)
            for book in books
        ]

    # =================================
    # 5. GET LOAN DETAILS API
    # =================================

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

    # =================================
    # 6. SEARCH BOOKS API
    # =================================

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

    # =================================
    # 7. HEALTH CHECK API
    # =================================

    @app.get("/health")
    def health_check():

        logger.info("Health check successful")

        return {
            "status": "healthy",
            "service": "Library Lending Service"
        }

    # =================================
    # 8. HOME API
    # =================================

    @app.get("/")
    def home():

        return {
            "message": "Welcome to Library Lending Service API",
            "docs": "/docs",
            "status": "running"
        }

    return app


# =====================================
# 3. APPLICATION INSTANCE
# =====================================

app = create_app()
