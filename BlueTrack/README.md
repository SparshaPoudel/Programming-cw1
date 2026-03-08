# 📡 BlueTrack — Bluetooth Device Scanner & Threat Tracker
**ST5062CEM Programming and Algorithms 2 — Coursework 1**
Softwarica College / Coventry University

---

## 🚀 Run the Application

```bash
cd ~/BlueTrack
python main.py
```

## 🧪 Run Unit Tests

```bash
python -m unittest discover -s tests -v
```

## 📦 Package as .exe (Windows) or binary

```bash
pip install pyinstaller --break-system-packages
pyinstaller --onefile --windowed --name BlueTrack main.py
```

## 📁 Project Structure

```
BlueTrack/
├── main.py                    # Entry point
├── core/
│   ├── linked_list.py         # Custom Doubly Linked List
│   ├── hash_map.py            # Custom Hash Map (chaining)
│   ├── graph.py               # Custom Adjacency List Graph
│   └── scanner.py             # Bluetooth scanner engine
├── gui/
│   └── main_window.py         # Cyberpunk Radar GUI
├── storage/
│   └── database.py            # SQLite + JSON persistence
├── tests/
│   └── test_bluetrack.py      # 51 unit tests
├── data/
│   ├── bluetrack.db           # SQLite database
│   └── exports/               # JSON exports
└── requirements.txt
```

## 🔧 Requirements

- Python 3.8+
- tkinter (built-in)
- Optional: `bluetooth` library for real hardware scanning
  ```bash
  pip install pybluez --break-system-packages
  ```
  Without it, BlueTrack runs in **SIMULATION MODE** (realistic demo data).

## 🧠 Custom Data Structures Used

| Structure | File | Purpose |
|---|---|---|
| Doubly Linked List | core/linked_list.py | Stores device scan history |
| Hash Map (chaining) | core/hash_map.py | O(1) MAC address lookup cache |
| Adjacency List Graph | core/graph.py | Maps device relationships |

## 🎯 Features

- Animated phosphor-green radar sweep UI
- Real-time device discovery (live or simulation)
- Threat scoring: CRITICAL / HIGH / MEDIUM / LOW
- RSSI signal strength bar chart per device
- Filter by device name, MAC, or threat level
- SQLite persistence across sessions
- JSON export for reporting
