
import pytest

from fastapi.testclient import TestClient

from api import create_app
from store import create_configured_service


@pytest.fixture
def client(tmp_path):

    # Create a separate database for each test
    test_db = tmp_path / "test_library.db"

    service = create_configured_service(
        db_path=str(test_db)
    )

    app = create_app(service=service)

    with TestClient(app) as test_client:
        yield test_client


def test_checkout_success(client):

    response = client.post(
        "/checkout",
        json={
            "isbn": "B001",
            "borrower_name": "Alice"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["isbn"] == "B001"
    assert data["borrower_name"] == "Alice"
    assert data["returned"] is False


def test_checkout_no_copies(client):

    response = client.post(
        "/checkout",
        json={
            "isbn": "B005",
            "borrower_name": "Alice"
        }
    )

    assert response.status_code == 409


def test_unknown_loan(client):

    response = client.get("/loans/UNKNOWN")

    assert response.status_code == 404


def test_search_ranking(client):

    response = client.get(
        "/books/search?q=Python"
    )

    assert response.status_code == 200

    results = response.json()

    assert len(results) > 0


def test_search_case_insensitive(client):

    response = client.get(
        "/books/search?q=python"
    )

    assert response.status_code == 200

    results = response.json()

    assert len(results) > 0


def test_common_word_search(client):

    response = client.get(
        "/books/search?q=the"
    )

    assert response.status_code == 200


def test_return_book(client):

    checkout_response = client.post(
        "/checkout",
        json={
            "isbn": "B001",
            "borrower_name": "Bob"
        }
    )

    assert checkout_response.status_code == 200

    loan_id = checkout_response.json()["loan_id"]

    return_response = client.post(
        f"/return/{loan_id}"
    )

    assert return_response.status_code == 200

    assert return_response.json()["returned"] is True


def test_get_books(client):

    response = client.get("/books")

    assert response.status_code == 200

    assert isinstance(response.json(), list)


def test_health_check(client):

    response = client.get("/health")

    assert response.status_code == 200

    assert response.json() == {
        "status": "healthy",
        "service": "Library Lending Service"
    }
