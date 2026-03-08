"""BlueTrack - SQLite + JSON Storage"""
import sqlite3, os, json
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data", "bluetrack.db")


class Database:
    def __init__(self, db_path=DB_PATH):
        self.db_path = db_path
        self._memory_conn = None
        if db_path == ":memory:":
            self._memory_conn = sqlite3.connect(":memory:", check_same_thread=False)
            self._memory_conn.row_factory = sqlite3.Row
        else:
            os.makedirs(os.path.dirname(db_path), exist_ok=True)
        self._init_tables()

    def _get_conn(self):
        if self._memory_conn is not None:
            return self._memory_conn
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _close(self, conn):
        if self._memory_conn is None:
            conn.close()

    def _init_tables(self):
        conn = self._get_conn()
        conn.executescript("""
            CREATE TABLE IF NOT EXISTS scan_sessions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                started_at TEXT NOT NULL, ended_at TEXT,
                total_devices INTEGER DEFAULT 0,
                suspicious_count INTEGER DEFAULT 0,
                scan_mode TEXT DEFAULT 'SIMULATION');
            CREATE TABLE IF NOT EXISTS devices (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                session_id INTEGER, mac TEXT NOT NULL, name TEXT,
                rssi INTEGER, device_class TEXT, distance TEXT,
                threat TEXT, seen_count INTEGER DEFAULT 1,
                first_seen TEXT, last_seen TEXT,
                FOREIGN KEY (session_id) REFERENCES scan_sessions(id));
            CREATE TABLE IF NOT EXISTS rssi_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                mac TEXT NOT NULL, rssi INTEGER, recorded_at TEXT);
        """)
        conn.commit()
        self._close(conn)

    def create_session(self, mode="SIMULATION"):
        conn = self._get_conn()
        cur = conn.execute(
            "INSERT INTO scan_sessions (started_at, scan_mode) VALUES (?,?)",
            (datetime.now().isoformat(), mode))
        conn.commit()
        sid = cur.lastrowid
        self._close(conn)
        return sid

    def close_session(self, session_id, suspicious_count=0):
        conn = self._get_conn()
        conn.execute(
            "UPDATE scan_sessions SET ended_at=?, suspicious_count=? WHERE id=?",
            (datetime.now().isoformat(), suspicious_count, session_id))
        conn.commit()
        self._close(conn)

    def save_device(self, session_id, device):
        conn = self._get_conn()
        now = datetime.now().isoformat()
        existing = conn.execute(
            "SELECT id FROM devices WHERE session_id=? AND mac=?",
            (session_id, device["mac"])).fetchone()
        if existing:
            conn.execute(
                "UPDATE devices SET rssi=?,last_seen=?,seen_count=seen_count+1,threat=? WHERE id=?",
                (device["rssi"], now, device["threat"], existing["id"]))
        else:
            conn.execute("""INSERT INTO devices
                (session_id,mac,name,rssi,device_class,distance,threat,seen_count,first_seen,last_seen)
                VALUES (?,?,?,?,?,?,?,?,?,?)""",
                (session_id, device["mac"], device["name"], device["rssi"],
                 device["device_class"], device["distance"], device["threat"],
                 device.get("seen_count", 1), now, now))
            conn.execute(
                "UPDATE scan_sessions SET total_devices=total_devices+1 WHERE id=?",
                (session_id,))
        conn.execute("INSERT INTO rssi_history (mac,rssi,recorded_at) VALUES (?,?,?)",
                     (device["mac"], device["rssi"], now))
        conn.commit()
        self._close(conn)

    def get_all_devices(self):
        conn = self._get_conn()
        rows = conn.execute("SELECT * FROM devices ORDER BY id DESC").fetchall()
        self._close(conn)
        return rows

    def get_rssi_history(self, mac):
        conn = self._get_conn()
        rows = conn.execute(
            "SELECT rssi, recorded_at FROM rssi_history WHERE mac=? ORDER BY id ASC",
            (mac,)).fetchall()
        self._close(conn)
        return rows

    def get_stats(self):
        conn = self._get_conn()
        total    = conn.execute("SELECT COUNT(*) FROM devices").fetchone()[0]
        critical = conn.execute("SELECT COUNT(*) FROM devices WHERE threat='CRITICAL'").fetchone()[0]
        high     = conn.execute("SELECT COUNT(*) FROM devices WHERE threat='HIGH'").fetchone()[0]
        sessions = conn.execute("SELECT COUNT(*) FROM scan_sessions").fetchone()[0]
        self._close(conn)
        return {"total_devices": total, "critical": critical, "high": high, "sessions": sessions}

    def clear_all(self):
        conn = self._get_conn()
        conn.execute("DELETE FROM devices")
        conn.execute("DELETE FROM scan_sessions")
        conn.execute("DELETE FROM rssi_history")
        conn.commit()
        self._close(conn)


class FileExport:
    def __init__(self):
        self.exports_dir = os.path.join(
            os.path.dirname(os.path.dirname(__file__)), "data", "exports")
        os.makedirs(self.exports_dir, exist_ok=True)

    def export(self, devices: list, stats: dict) -> str:
        ts = datetime.now().strftime("%Y%m%d_%H%M%S")
        path = os.path.join(self.exports_dir, f"bluetrack_{ts}.json")
        with open(path, "w", encoding="utf-8") as f:
            json.dump({
                "tool": "BlueTrack - Bluetooth Device Scanner & Tracker",
                "exported_at": datetime.now().isoformat(),
                "stats": stats,
                "devices": devices,
            }, f, indent=4)
        return path
