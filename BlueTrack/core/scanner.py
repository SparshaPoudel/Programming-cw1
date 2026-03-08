"""
BlueTrack - Bluetooth Scanner Engine
Uses 'bleak' library for BLE scanning on Windows/Mac/Linux.
Falls back to simulation mode if bleak is unavailable or no adapter found.
"""

import threading
import asyncio
import time
import random
from datetime import datetime

SIMULATED_DEVICES = [
    ("AA:BB:CC:11:22:33", "iPhone 14 Pro",       "Phone",       -45),
    ("DD:EE:FF:44:55:66", "Samsung Galaxy S23",   "Phone",       -62),
    ("11:22:33:AA:BB:CC", "MacBook Pro",           "Computer",    -71),
    ("44:55:66:DD:EE:FF", "AirPods Pro",           "Audio/Video", -38),
    ("77:88:99:AA:BB:CC", "Xiaomi Band 7",          "Wearable",    -55),
    ("AA:11:BB:22:CC:33", "Unknown Device",         "Unknown",     -29),
    ("BB:22:CC:33:DD:44", "JBL Flip 6",            "Audio/Video", -80),
    ("CC:33:DD:44:EE:55", "Fitbit Charge 5",        "Wearable",    -67),
    ("DD:44:EE:55:FF:66", "Dell XPS Laptop",        "Computer",    -73),
    ("EE:55:FF:66:00:77", "Logitech MX Mouse",      "Peripheral",  -58),
    ("FF:66:00:77:11:88", "HP LaserJet",            "Imaging",     -85),
    ("00:77:11:88:22:99", "Unknown BLE Tracker",    "Unknown",     -31),
]


def _rssi_to_distance(rssi: int) -> str:
    if rssi >= -40:   return "< 1m"
    elif rssi >= -55: return "1-3m"
    elif rssi >= -70: return "3-10m"
    else:             return "> 10m"


def _threat_level(rssi: int, seen_count: int, device_class: str) -> str:
    score = 0
    if rssi > -40:               score += 3
    elif rssi > -55:             score += 1
    if seen_count > 5:           score += 2
    if device_class == "Unknown": score += 2
    if score >= 5:   return "CRITICAL"
    elif score >= 3: return "HIGH"
    elif score >= 1: return "MEDIUM"
    return "LOW"


def _guess_class(name: str) -> str:
    """Guess device class from advertised name."""
    if not name:
        return "Unknown"
    n = name.lower()
    if any(x in n for x in ["iphone","samsung","pixel","phone","huawei","xiaomi","oppo","vivo","redmi"]):
        return "Phone"
    if any(x in n for x in ["macbook","laptop","pc","computer","dell","hp","lenovo","asus","acer","surface"]):
        return "Computer"
    if any(x in n for x in ["airpods","buds","headphone","speaker","jbl","sony","bose","earphone","audio"]):
        return "Audio/Video"
    if any(x in n for x in ["watch","band","fitbit","garmin","polar","amazfit","wear"]):
        return "Wearable"
    if any(x in n for x in ["mouse","keyboard","controller","gamepad","logitech"]):
        return "Peripheral"
    if any(x in n for x in ["printer","hp","canon","epson"]):
        return "Imaging"
    return "Unknown"


class BluetoothScanner:
    """
    Bluetooth scanner using bleak (BLE) with simulation fallback.
    Calls on_device_found(device_dict) for each discovered device.
    """

    def __init__(self):
        self._scanning = False
        self._thread = None
        self._seen_counts = {}
        self.on_device_found = None
        self.on_scan_complete = None
        self.on_error = None
        self._use_simulation = False  # will detect on first scan

    def _make_device(self, mac, name, cls, rssi):
        mac = mac.upper()
        self._seen_counts[mac] = self._seen_counts.get(mac, 0) + 1
        seen = self._seen_counts[mac]
        return {
            "mac":          mac,
            "name":         name or "Unknown",
            "rssi":         rssi,
            "device_class": cls,
            "distance":     _rssi_to_distance(rssi),
            "threat":       _threat_level(rssi, seen, cls),
            "seen_count":   seen,
            "timestamp":    datetime.now().strftime("%H:%M:%S"),
        }

    def start_scan(self, duration: int = 10):
        if self._scanning:
            return
        self._scanning = True
        self._thread = threading.Thread(
            target=self._worker, args=(duration,), daemon=True)
        self._thread.start()

    def stop_scan(self):
        self._scanning = False

    def _worker(self, duration: int):
        try:
            # Try real bleak scan first
            result = self._try_bleak_scan(duration)
            if result is None:
                # bleak failed — fall back to simulation
                self._use_simulation = True
                self._sim_scan(duration)
        except Exception as e:
            if self.on_error:
                self.on_error(str(e))
            self._use_simulation = True
            self._sim_scan(duration)
        finally:
            self._scanning = False

    def _try_bleak_scan(self, duration: int):
        """
        Run a real BLE scan using bleak.
        Returns count of devices found, or None if scan failed.
        """
        try:
            import bleak
            import asyncio

            found_devices = []

            async def _scan():
                try:
                    devices = await bleak.BleakScanner.discover(
                        timeout=float(duration),
                        return_adv=True
                    )
                    return devices
                except Exception as e:
                    return None

            # Run async scan in this thread's event loop
            try:
                loop = asyncio.new_event_loop()
                asyncio.set_event_loop(loop)
                result = loop.run_until_complete(_scan())
                loop.close()
            except Exception:
                return None

            if result is None:
                return None

            count = 0
            for addr, (device, adv_data) in result.items():
                if not self._scanning:
                    break
                name = device.name or adv_data.local_name or "Unknown"
                rssi = adv_data.rssi if adv_data.rssi else -70
                cls = _guess_class(name)
                dev = self._make_device(addr, name, cls, rssi)
                if self.on_device_found:
                    self.on_device_found(dev)
                count += 1

            if self.on_scan_complete:
                self.on_scan_complete(count)
            return count

        except ImportError:
            return None
        except Exception:
            return None

    def _sim_scan(self, duration: int):
        """Simulation fallback with realistic device profiles."""
        pool = random.sample(SIMULATED_DEVICES,
                             k=random.randint(5, len(SIMULATED_DEVICES)))
        delay = duration / max(len(pool), 1)
        count = 0
        for mac, name, cls, base_rssi in pool:
            if not self._scanning:
                break
            time.sleep(min(delay, 1.2))
            rssi = base_rssi + random.randint(-6, 6)
            dev = self._make_device(mac, name, cls, rssi)
            if self.on_device_found:
                self.on_device_found(dev)
            count += 1
        if self.on_scan_complete:
            self.on_scan_complete(count)

    @property
    def is_scanning(self) -> bool:
        return self._scanning

    @property
    def mode(self) -> str:
        return "SIMULATION" if self._use_simulation else "LIVE"
