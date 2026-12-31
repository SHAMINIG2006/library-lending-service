from store import create_configured_service
from library_service import NoCopyAvailableError


def test_sold_out_with_real_sqlite_database(tmp_path, monkeypatch):
    database_file = tmp_path / "test_library.db"

    monkeypatch.setenv("LIBRARY_STORAGE", "sqlite")

    service = create_configured_service(
        db_path=str(database_file)
    )

    # B005 is the Java book seeded with zero copies.
    try:
        service.checkout("B005", "Test Borrower")
        assert False, "Expected NoCopyAvailableError"
    except NoCopyAvailableError:
        pass

    assert database_file.exists()