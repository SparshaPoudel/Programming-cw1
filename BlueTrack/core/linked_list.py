"""
BlueTrack - Custom Doubly Linked List
Stores Bluetooth device scan history as a chain of DeviceNodes.
Built entirely from scratch without using Python built-in list internally.
"""


class DeviceNode:
    """A single node storing one Bluetooth device snapshot."""

    def __init__(self, mac: str, name: str, rssi: int, device_class: str, timestamp: str):
        self.mac = mac
        self.name = name
        self.rssi = rssi
        self.device_class = device_class
        self.timestamp = timestamp
        self.prev = None
        self.next = None

    def __repr__(self):
        return f"DeviceNode(mac={self.mac}, name={self.name!r}, rssi={self.rssi}dBm)"


class DeviceHistoryList:
    """
    Custom doubly linked list storing Bluetooth scan snapshots.
    O(1) head insertion, O(n) search, bidirectional traversal.
    """

    def __init__(self):
        self.head = None
        self.tail = None
        self._size = 0

    def prepend(self, mac: str, name: str, rssi: int, device_class: str, timestamp: str) -> DeviceNode:
        """Insert new device at head. Time complexity: O(1)"""
        node = DeviceNode(mac, name, rssi, device_class, timestamp)
        if self.head is None:
            self.head = node
            self.tail = node
        else:
            node.next = self.head
            self.head.prev = node
            self.head = node
        self._size += 1
        return node

    def search_by_mac(self, mac: str) -> DeviceNode:
        """Search for device by MAC. Time complexity: O(n)"""
        current = self.head
        while current is not None:
            if current.mac == mac:
                return current
            current = current.next
        return None

    def get_by_class(self, device_class: str) -> list:
        """Return all nodes matching a device class. Time complexity: O(n)"""
        result = []
        current = self.head
        while current is not None:
            if current.device_class == device_class:
                result.append(current)
            current = current.next
        return result

    def to_list(self) -> list:
        """Convert to Python list head-to-tail. Time complexity: O(n)"""
        result = []
        current = self.head
        while current is not None:
            result.append(current)
            current = current.next
        return result

    def get_suspicious_count(self) -> int:
        """Count devices with RSSI > -40 dBm (dangerously close). O(n)"""
        count = 0
        current = self.head
        while current is not None:
            if current.rssi > -40:
                count += 1
            current = current.next
        return count

    def clear(self):
        self.head = None
        self.tail = None
        self._size = 0

    def __len__(self):
        return self._size
