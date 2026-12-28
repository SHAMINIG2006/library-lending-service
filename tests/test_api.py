
import pytest
from fastapi.testclient import TestClient

from api import create_app
from store import create_default_service


@pytest.fixture
def client():

    service = create_default_service()

    app = create_app(service)

    with TestClient(app) as test_client:

        yield test_client


# Test 1: Successful checkout

def test_checkout_success(client):

    response = client.post(
        "/checkout",
        json={
            "isbn": "B001",
            "borrower_name": "Shamini"
        }
    )

    assert response.status_code == 200

    data = response.json()

    assert data["isbn"] == "B001"
    assert data["borrower_name"] == "Shamini"
    assert data["returned"] is False


# Test 2: Checkout when no copies available

def test_checkout_no_copies(client):

    response = client.post(
        "/checkout",
        json={
            "isbn": "B005",
            "borrower_name": "Shamini"
        }
    )

    assert response.status_code == 409

    assert "No copies available" in response.json()["detail"]


# Test 3: Unknown loan ID

def test_unknown_loan(client):

    response = client.get(
        "/loans/INVALID001"
    )

    assert response.status_code == 404

    assert response.json()["detail"] == "Loan not found"


# Test 4: Search ranking

def test_search_ranking(client):

    response = client.get(
        "/books/search?q=python"
    )

    assert response.status_code == 200

    results = response.json()

    assert len(results) > 1

    # Exact title match must come first

    assert results[0]["title"] == "Python"

    assert results[0]["isbn"] == "B001"

    # Search results should not exceed 10

    assert len(results) <= 10


# Test 5: Search case-insensitive

def test_search_case_insensitive(client):

    response = client.get(
        "/books/search?q=PYTHON"
    )

    assert response.status_code == 200

    results = response.json()

    assert len(results) > 1

    assert results[0]["title"] == "Python"


# Test 6: Common word search

def test_common_word_search(client):

    response = client.get(
        "/books/search?q=python"
    )

    assert response.status_code == 200

    results = response.json()

    titles = [
        book["title"]
        for book in results
    ]

    assert "Python" in titles
    assert "Python Basics" in titles
    assert "Advanced Python" in titles

    # Exact match should rank above partial matches

    assert titles.index("Python") < titles.index("Python Basics")


# Test 7: Return a book

def test_return_book(client):

    checkout_response = client.post(
        "/checkout",
        json={
            "isbn": "B001",
            "borrower_name": "Shamini"
        }
    )

    loan_id = checkout_response.json()["loan_id"]

    return_response = client.post(
        f"/return/{loan_id}"
    )

    assert return_response.status_code == 200

    assert return_response.json()["returned"] is True


# Test 8: Get all books

def test_get_books(client):

    response = client.get("/books")

    assert response.status_code == 200

    assert len(response.json()) == 20
