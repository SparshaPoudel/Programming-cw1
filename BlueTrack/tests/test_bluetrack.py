"""
BlueTrack - Complete Unit Test Suite
Tests all custom data structures and storage.
Run: python -m unittest discover -s tests -v
"""
import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import unittest
from core.linked_list import DeviceHistoryList, DeviceNode
from core.hash_map import HashMap
from core.graph import DeviceGraph
from storage.database import Database


# ── LinkedList Tests ──────────────────────────────────────────────────

class TestDeviceNode(unittest.TestCase):
    def test_stores_mac(self):
        n = DeviceNode("AA:BB:CC:DD:EE:FF", "Phone", -55, "Phone", "12:00")
        self.assertEqual(n.mac, "AA:BB:CC:DD:EE:FF")

    def test_stores_rssi(self):
        n = DeviceNode("AA:BB", "X", -70, "Unknown", "t")
        self.assertEqual(n.rssi, -70)

    def test_prev_next_none(self):
        n = DeviceNode("AA:BB", "X", -70, "Unknown", "t")
        self.assertIsNone(n.prev)
        self.assertIsNone(n.next)


class TestDeviceHistoryList(unittest.TestCase):
    def setUp(self):
        self.ll = DeviceHistoryList()

    def test_empty_initially(self):
        self.assertEqual(len(self.ll), 0)

    def test_prepend_increases_size(self):
        self.ll.prepend("AA:BB", "Phone", -55, "Phone", "t")
        self.assertEqual(len(self.ll), 1)

    def test_prepend_returns_node(self):
        n = self.ll.prepend("AA:BB", "Phone", -55, "Phone", "t")
        self.assertIsInstance(n, DeviceNode)

    def test_head_is_most_recent(self):
        self.ll.prepend("AA:BB", "First", -55, "Phone", "t1")
        self.ll.prepend("CC:DD", "Second", -60, "Phone", "t2")
        self.assertEqual(self.ll.head.mac, "CC:DD")

    def test_tail_is_oldest(self):
        self.ll.prepend("AA:BB", "First", -55, "Phone", "t1")
        self.ll.prepend("CC:DD", "Second", -60, "Phone", "t2")
        self.assertEqual(self.ll.tail.mac, "AA:BB")

    def test_search_found(self):
        self.ll.prepend("AA:BB", "X", -55, "Phone", "t")
        self.assertIsNotNone(self.ll.search_by_mac("AA:BB"))

    def test_search_not_found(self):
        self.assertIsNone(self.ll.search_by_mac("ZZ:ZZ"))

    def test_to_list_length(self):
        for i in range(5):
            self.ll.prepend(f"AA:{i:02X}", "X", -55, "Phone", "t")
        self.assertEqual(len(self.ll.to_list()), 5)

    def test_suspicious_count(self):
        self.ll.prepend("AA:BB", "Close", -30, "Unknown", "t")   # suspicious
        self.ll.prepend("CC:DD", "Far",   -80, "Phone",   "t")   # not suspicious
        self.assertEqual(self.ll.get_suspicious_count(), 1)

    def test_get_by_class(self):
        self.ll.prepend("AA:BB", "X", -55, "Phone", "t")
        self.ll.prepend("CC:DD", "Y", -60, "Computer", "t")
        phones = self.ll.get_by_class("Phone")
        self.assertEqual(len(phones), 1)

    def test_clear(self):
        self.ll.prepend("AA:BB", "X", -55, "Phone", "t")
        self.ll.clear()
        self.assertEqual(len(self.ll), 0)
        self.assertIsNone(self.ll.head)
        self.assertIsNone(self.ll.tail)


# ── HashMap Tests ────────────────────────────────────────────────────

class TestHashMapInit(unittest.TestCase):
    def test_empty(self):
        self.assertEqual(len(HashMap()), 0)

    def test_invalid_size(self):
        with self.assertRaises(ValueError):
            HashMap(size=0)

    def test_negative_size(self):
        with self.assertRaises(ValueError):
            HashMap(size=-1)


class TestHashMapOps(unittest.TestCase):
    def setUp(self):
        self.hm = HashMap()

    def test_insert_get(self):
        self.hm.insert("AA:BB", {"rssi": -55})
        self.assertEqual(self.hm.get("AA:BB"), {"rssi": -55})

    def test_get_missing(self):
        self.assertIsNone(self.hm.get("ZZ:ZZ"))

    def test_update_existing(self):
        self.hm.insert("AA:BB", "old")
        self.hm.insert("AA:BB", "new")
        self.assertEqual(self.hm.get("AA:BB"), "new")

    def test_no_size_growth_on_update(self):
        self.hm.insert("k", 1)
        self.hm.insert("k", 2)
        self.assertEqual(len(self.hm), 1)

    def test_contains_true(self):
        self.hm.insert("AA:BB", 1)
        self.assertTrue(self.hm.contains("AA:BB"))

    def test_contains_false(self):
        self.assertFalse(self.hm.contains("ZZ"))

    def test_delete_returns_true(self):
        self.hm.insert("AA:BB", 1)
        self.assertTrue(self.hm.delete("AA:BB"))

    def test_delete_reduces_count(self):
        self.hm.insert("AA:BB", 1)
        self.hm.delete("AA:BB")
        self.assertEqual(len(self.hm), 0)

    def test_delete_missing_returns_false(self):
        self.assertFalse(self.hm.delete("ZZ"))

    def test_deleted_not_retrievable(self):
        self.hm.insert("k", 1)
        self.hm.delete("k")
        self.assertIsNone(self.hm.get("k"))

    def test_collision_handling(self):
        hm = HashMap(size=4)
        for i in range(20):
            hm.insert(f"MAC:{i}", i)
        for i in range(20):
            self.assertEqual(hm.get(f"MAC:{i}"), i)

    def test_keys_list(self):
        self.hm.insert("A", 1)
        self.hm.insert("B", 2)
        self.assertIn("A", self.hm.keys())
        self.assertIn("B", self.hm.keys())

    def test_values_list(self):
        self.hm.insert("A", 99)
        self.assertIn(99, self.hm.values())


# ── Graph Tests ──────────────────────────────────────────────────────

class TestDeviceGraph(unittest.TestCase):
    def setUp(self):
        self.g = DeviceGraph()

    def test_add_node(self):
        self.g.add_node("AA:BB", "Phone", "Phone")
        self.assertEqual(self.g.node_count(), 1)

    def test_add_duplicate_node(self):
        self.g.add_node("AA:BB", "Phone", "Phone")
        self.g.add_node("AA:BB", "Phone", "Phone")
        self.assertEqual(self.g.node_count(), 1)

    def test_get_node(self):
        self.g.add_node("AA:BB", "MyPhone", "Phone")
        node = self.g.get_node("AA:BB")
        self.assertIsNotNone(node)
        self.assertEqual(node.name, "MyPhone")

    def test_add_edge(self):
        self.g.add_node("AA:BB", "A", "Phone")
        self.g.add_node("CC:DD", "B", "Computer")
        self.g.add_edge("AA:BB", "CC:DD")
        self.assertEqual(self.g.edge_count(), 1)

    def test_undirected_edge(self):
        self.g.add_node("AA:BB", "A", "Phone")
        self.g.add_node("CC:DD", "B", "Computer")
        self.g.add_edge("AA:BB", "CC:DD")
        self.assertIn("CC:DD", self.g.get_neighbours("AA:BB"))
        self.assertIn("AA:BB", self.g.get_neighbours("CC:DD"))

    def test_update_rssi(self):
        self.g.add_node("AA:BB", "A", "Phone")
        self.g.update_rssi("AA:BB", "12:00", -55)
        node = self.g.get_node("AA:BB")
        self.assertEqual(node.latest_rssi(), -55)

    def test_average_rssi(self):
        self.g.add_node("AA:BB", "A", "Phone")
        self.g.update_rssi("AA:BB", "t1", -60)
        self.g.update_rssi("AA:BB", "t2", -40)
        self.assertAlmostEqual(self.g.get_node("AA:BB").average_rssi(), -50.0)

    def test_bfs_single_node(self):
        self.g.add_node("AA:BB", "A", "Phone")
        result = self.g.bfs("AA:BB")
        self.assertEqual(result, ["AA:BB"])

    def test_bfs_connected(self):
        self.g.add_node("AA:BB", "A", "Phone")
        self.g.add_node("CC:DD", "B", "Computer")
        self.g.add_edge("AA:BB", "CC:DD")
        result = self.g.bfs("AA:BB")
        self.assertIn("AA:BB", result)
        self.assertIn("CC:DD", result)

    def test_bfs_unknown_node(self):
        result = self.g.bfs("ZZ:ZZ")
        self.assertEqual(result, [])

    def test_suspicious_detection(self):
        self.g.add_node("AA:BB", "Unknown Device", "Unknown")
        node = self.g.get_node("AA:BB")
        for _ in range(6):
            node.add_rssi("t", -35)   # very close + many times
        suspicious = self.g.get_suspicious_devices()
        self.assertGreater(len(suspicious), 0)

    def test_clear(self):
        self.g.add_node("AA:BB", "A", "Phone")
        self.g.clear()
        self.assertEqual(self.g.node_count(), 0)


# ── Database Tests ────────────────────────────────────────────────────

class TestDatabase(unittest.TestCase):
    def setUp(self):
        self.db = Database(db_path=":memory:")
        self.sid = self.db.create_session("SIMULATION")

    def test_session_returns_int(self):
        self.assertIsInstance(self.sid, int)

    def test_session_positive(self):
        self.assertGreater(self.sid, 0)

    def _sample_device(self, mac="AA:BB:CC:DD:EE:FF"):
        return {"mac": mac, "name": "Test Phone", "rssi": -55,
                "device_class": "Phone", "distance": "1-3m",
                "threat": "LOW", "seen_count": 1}

    def test_save_device(self):
        self.db.save_device(self.sid, self._sample_device())
        rows = self.db.get_all_devices()
        self.assertEqual(len(rows), 1)

    def test_save_multiple_devices(self):
        self.db.save_device(self.sid, self._sample_device("AA:11"))
        self.db.save_device(self.sid, self._sample_device("BB:22"))
        rows = self.db.get_all_devices()
        self.assertEqual(len(rows), 2)

    def test_get_stats_total(self):
        self.db.save_device(self.sid, self._sample_device())
        self.assertEqual(self.db.get_stats()["total_devices"], 1)

    def test_get_stats_critical(self):
        d = self._sample_device()
        d["threat"] = "CRITICAL"
        self.db.save_device(self.sid, d)
        self.assertEqual(self.db.get_stats()["critical"], 1)

    def test_rssi_history_saved(self):
        self.db.save_device(self.sid, self._sample_device())
        history = self.db.get_rssi_history("AA:BB:CC:DD:EE:FF")
        self.assertEqual(len(history), 1)

    def test_clear_all(self):
        self.db.save_device(self.sid, self._sample_device())
        self.db.clear_all()
        self.assertEqual(len(self.db.get_all_devices()), 0)

    def test_close_session(self):
        # Should not raise
        self.db.close_session(self.sid, suspicious_count=2)


if __name__ == "__main__":
    unittest.main(verbosity=2)
