
from fastapi.testclient import TestClient

from api import create_app
from store import create_default_service


def test_import_multiple_books():

    service = create_default_service()
    app = create_app(service)

    client = TestClient(app)

    response = client.post(
        "/books/import",
        json={
            "books": [
                {
                    "title": "Test Python",
                    "author": "John Smith",
                    "isbn": "TEST-IMPORT-001"
                },
                {
                    "title": "Test Java",
                    "author": "David Miller",
                    "isbn": "TEST-IMPORT-002"
                }
            ]
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["total_received"] == 2
    assert data["imported"] == 2

    books = service.list_books()

    imported_isbns = {
        book.isbn for book in books
    }

    assert "TEST-IMPORT-001" in imported_isbns
    assert "TEST-IMPORT-002" in imported_isbns


def test_import_rejects_empty_book_list():

    service = create_default_service()
    app = create_app(service)

    client = TestClient(app)

    response = client.post(
        "/books/import",
        json={
            "books": []
        }
    )

    assert response.status_code == 422


def test_import_rejects_missing_book_fields():

    service = create_default_service()
    app = create_app(service)

    client = TestClient(app)

    response = client.post(
        "/books/import",
        json={
            "books": [
                {
                    "title": "Python",
                    "isbn": "TEST-IMPORT-003"
                }
            ]
        }
    )

    assert response.status_code == 422
