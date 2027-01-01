
import time

from fastapi.testclient import TestClient

from api import create_app
from store import create_configured_service


def test_import_500_books_performance(tmp_path):

    # Create an isolated SQLite database for this test
    test_db = tmp_path / "performance_test.db"

    service = create_configured_service(
        db_path=str(test_db)
    )

    app = create_app(service=service)

    with TestClient(app) as client:

        books = []

        for i in range(500):
            books.append({
                "title": f"Performance Book {i}",
                "author": f"Author {i}",
                "isbn": f"PERF-{i}"
            })

        # Add 50 duplicate ISBNs
        books.extend(books[:50])

        start_time = time.perf_counter()

        response = client.post(
            "/books/import",
            json={"books": books}
        )

        end_time = time.perf_counter()

        duration = end_time - start_time

        assert response.status_code == 200

        data = response.json()

        assert data["total_received"] == 550
        assert data["imported"] == 500
        assert data["skipped_duplicates"] == 50

        print(
            f"\nImport time for 550 records: "
            f"{duration:.4f} seconds"
        )
