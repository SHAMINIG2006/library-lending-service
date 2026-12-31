from cache.lru_cache import LRUCache
from store import create_default_service


def test_lru_cache_get_put_and_clear():
    cache = LRUCache(capacity=2)

    cache.put("a", 1)
    cache.put("b", 2)

    assert cache.get("a") == 1

    # "a" recently used, so "b" should be removed.
    cache.put("c", 3)

    assert cache.get("b") is None
    assert cache.get("a") == 1
    assert cache.get("c") == 3

    cache.clear()
    assert len(cache) == 0


def test_repeat_search_uses_cache():
    service = create_default_service()

    original_list_all = service.book_repository.list_all
    calls = {"count": 0}

    def counted_list_all():
        calls["count"] += 1
        return original_list_all()

    service.book_repository.list_all = counted_list_all

    first_result = service.search_books("python")
    second_result = service.search_books("python")

    assert first_result == second_result
    assert calls["count"] == 1


def test_checkout_invalidates_search_cache():
    service = create_default_service()

    original_list_all = service.book_repository.list_all
    calls = {"count": 0}

    def counted_list_all():
        calls["count"] += 1
        return original_list_all()

    service.book_repository.list_all = counted_list_all

    service.search_books("python")
    service.search_books("python")
    assert calls["count"] == 1

    service.checkout("B001", "Test Borrower")

    service.search_books("python")
    assert calls["count"] == 2

def test_return_invalidates_search_cache():
    service = create_default_service()

    # Checkout first, so we have a valid loan to return.
    loan = service.checkout("B001", "Test Borrower")

    original_list_all = service.book_repository.list_all
    calls = {"count": 0}

    def counted_list_all():
        calls["count"] += 1
        return original_list_all()

    service.book_repository.list_all = counted_list_all

    # First search: cache miss.
    service.search_books("python")

    # Second search: cache hit.
    service.search_books("python")
    assert calls["count"] == 1

    # Return should invalidate the cache.
    service.return_copy(loan.loan_id)

    # Search again: should fetch books from repository.
    service.search_books("python")
    assert calls["count"] == 2