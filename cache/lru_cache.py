from collections import OrderedDict


class LRUCache:
    """A small Least Recently Used cache."""

    def __init__(self, capacity=100):
        if not isinstance(capacity, int) or capacity < 1:
            raise ValueError("capacity must be a positive integer")

        self.capacity = capacity
        self._items = OrderedDict()

    def get(self, key):
        if key not in self._items:
            return None

        self._items.move_to_end(key)
        return self._items[key]

    def put(self, key, value):
        if key in self._items:
            self._items.move_to_end(key)

        self._items[key] = value

        if len(self._items) > self.capacity:
            self._items.popitem(last=False)

    def clear(self):
        self._items.clear()

    def __len__(self):
        return len(self._items)