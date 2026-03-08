"""
BlueTrack - Custom Hash Map
Maps MAC addresses to device profiles using polynomial rolling hash + chaining.
"""


class HashEntry:
    def __init__(self, key: str, value):
        self.key = key
        self.value = value
        self.next = None


class HashMap:
    """Custom hash map with separate chaining for O(1) average MAC lookup."""

    def __init__(self, size: int = 256):
        if size <= 0:
            raise ValueError("HashMap size must be a positive integer.")
        self._size = size
        self._buckets = [None] * self._size
        self._count = 0

    def _hash(self, key: str) -> int:
        """Polynomial rolling hash. Time complexity: O(k)"""
        h, prime = 0, 31
        for ch in key:
            h = (h * prime + ord(ch)) % self._size
        return h

    def insert(self, key: str, value) -> None:
        """Insert or update key-value pair. Time complexity: O(1) average"""
        idx = self._hash(key)
        cur = self._buckets[idx]
        while cur is not None:
            if cur.key == key:
                cur.value = value
                return
            cur = cur.next
        entry = HashEntry(key, value)
        entry.next = self._buckets[idx]
        self._buckets[idx] = entry
        self._count += 1

    def get(self, key: str):
        """Retrieve value for key. Time complexity: O(1) average"""
        idx = self._hash(key)
        cur = self._buckets[idx]
        while cur is not None:
            if cur.key == key:
                return cur.value
            cur = cur.next
        return None

    def delete(self, key: str) -> bool:
        """Remove key-value pair. Time complexity: O(1) average"""
        idx = self._hash(key)
        cur, prev = self._buckets[idx], None
        while cur is not None:
            if cur.key == key:
                if prev is None:
                    self._buckets[idx] = cur.next
                else:
                    prev.next = cur.next
                self._count -= 1
                return True
            prev, cur = cur, cur.next
        return False

    def contains(self, key: str) -> bool:
        return self.get(key) is not None

    def keys(self) -> list:
        result = []
        for bucket in self._buckets:
            cur = bucket
            while cur is not None:
                result.append(cur.key)
                cur = cur.next
        return result

    def values(self) -> list:
        result = []
        for bucket in self._buckets:
            cur = bucket
            while cur is not None:
                result.append(cur.value)
                cur = cur.next
        return result

    def __len__(self):
        return self._count

    def __repr__(self):
        return f"HashMap(size={self._size}, count={self._count})"
