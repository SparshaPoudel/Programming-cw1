"""
BlueTrack - Custom Adjacency List Graph
Maps Bluetooth device relationships and proximity connections.
Built entirely from scratch without NetworkX or any graph library.
"""


class GraphNode:
    """Represents a single Bluetooth device as a graph vertex."""

    def __init__(self, mac: str, name: str, device_class: str):
        self.mac = mac
        self.name = name
        self.device_class = device_class
        self.rssi_history = []
        self.seen_count = 0

    def add_rssi(self, timestamp: str, rssi: int):
        self.rssi_history.append((timestamp, rssi))
        self.seen_count += 1

    def average_rssi(self) -> float:
        if not self.rssi_history:
            return 0.0
        return sum(r for _, r in self.rssi_history) / len(self.rssi_history)

    def latest_rssi(self) -> int:
        return self.rssi_history[-1][1] if self.rssi_history else -100


class DeviceGraph:
    """
    Custom adjacency list graph of Bluetooth devices.
    Nodes = devices, Edges = devices seen in the same scan.
    Supports BFS traversal and suspicious device detection.
    """

    def __init__(self):
        self._nodes = {}
        self._edges = {}
        self._edge_count = 0

    def add_node(self, mac: str, name: str, device_class: str) -> GraphNode:
        """Add device node if not present. Time complexity: O(1)"""
        if mac not in self._nodes:
            self._nodes[mac] = GraphNode(mac, name, device_class)
            self._edges[mac] = set()
        return self._nodes[mac]

    def update_rssi(self, mac: str, timestamp: str, rssi: int):
        if mac in self._nodes:
            self._nodes[mac].add_rssi(timestamp, rssi)

    def add_edge(self, mac1: str, mac2: str):
        """Add undirected edge between two devices. Time complexity: O(1)"""
        if mac1 in self._edges and mac2 in self._edges:
            if mac2 not in self._edges[mac1]:
                self._edges[mac1].add(mac2)
                self._edges[mac2].add(mac1)
                self._edge_count += 1

    def get_node(self, mac: str) -> GraphNode:
        return self._nodes.get(mac)

    def get_neighbours(self, mac: str) -> list:
        return list(self._edges.get(mac, set()))

    def bfs(self, start_mac: str) -> list:
        """BFS traversal from start device. Time complexity: O(V+E)"""
        if start_mac not in self._nodes:
            return []
        visited, queue, result = set(), [start_mac], []
        while queue:
            current = queue.pop(0)
            if current in visited:
                continue
            visited.add(current)
            result.append(current)
            for nb in self._edges.get(current, set()):
                if nb not in visited:
                    queue.append(nb)
        return result

    def get_suspicious_devices(self) -> list:
        """
        Flag devices as suspicious if:
        - RSSI > -40 dBm (very close)
        - Seen > 5 times (persistent tracker)
        - Unknown device class
        Returns list of suspicious GraphNode objects.
        """
        suspicious = []
        for node in self._nodes.values():
            score = 0
            if node.latest_rssi() > -40:
                score += 3
            if node.seen_count > 5:
                score += 2
            if node.device_class in ("Unknown", "Misc"):
                score += 2
            if score >= 2:
                suspicious.append(node)
        return suspicious

    def all_nodes(self) -> list:
        return list(self._nodes.values())

    def node_count(self) -> int:
        return len(self._nodes)

    def edge_count(self) -> int:
        return self._edge_count

    def clear(self):
        self._nodes.clear()
        self._edges.clear()
        self._edge_count = 0
