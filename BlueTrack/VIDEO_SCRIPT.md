# 🎬 BlueTrack — 10 Minute YouTube Demo Script
## ST5062CEM Coursework 1 Video Demonstration

---

## BEFORE YOU START
- Open terminal, navigate to ~/BlueTrack
- Make sure BlueTrack is NOT running yet
- Have a second terminal open showing the project folder structure
- Screen resolution: 1920x1080, record at 30fps
- Speak clearly and confidently — this is YOUR work, own it

---

## [00:00 – 00:30] INTRODUCTION

**[Show: Desktop — nothing running yet]**

> "Hello. My name is [YOUR NAME], student ID [YOUR ID], studying at Softwarica College.
> This is my coursework demonstration for ST5062CEM Programming and Algorithms 2.
>
> I built BlueTrack — a Bluetooth Device Scanner and Threat Tracker.
> BlueTrack scans the surrounding environment for Bluetooth devices, maps their signal
> strength over time using custom data structures I built from scratch, flags suspicious
> devices based on proximity and behaviour, and logs everything to both a SQLite database
> and JSON exports.
>
> This is a real-world cybersecurity tool. Bluetooth trackers like AirTags are used for
> stalking. BlueTrack detects them."

---

## [00:30 – 01:30] PROJECT STRUCTURE WALKTHROUGH

**[Show: Terminal — run: find ~/BlueTrack -type f -name "*.py" | sort]**

> "Let me show you the project structure before we run it.
> BlueTrack is organised into four Python packages."

**[Show: File manager or terminal tree output]**

> "The core package contains all my custom data structures:
> - linked_list.py — a custom doubly linked list storing scan history
> - hash_map.py — a custom hash map with polynomial rolling hash and separate chaining
> - graph.py — a custom adjacency list graph mapping device relationships
> - scanner.py — the Bluetooth scan engine
>
> The gui package has the entire radar interface in main_window.py.
> The storage package handles SQLite and JSON persistence.
> And the tests package has 51 unit tests."

---

## [01:30 – 02:30] UNIT TESTS

**[Show: Terminal]**

```bash
cd ~/BlueTrack
python -m unittest discover -s tests -v
```

> "Let me run the tests first to prove everything works.
> I have 51 unit tests covering every custom data structure."

**[Show: Tests running — wait for OK]**

> "51 tests, all passing, zero failures.
>
> I tested the linked list: insertion, search, traversal, suspicious device counting.
> The hash map: insertion, collision handling with a size-4 bucket table, deletion.
> The graph: BFS traversal, RSSI updates, suspicious device detection.
> And the database: session creation, device saving, RSSI history, statistics.
>
> All passing in under 0.1 seconds."

---

## [02:30 – 04:00] LAUNCHING THE APPLICATION

**[Show: Terminal]**

```bash
python main.py
```

> "Now let's launch BlueTrack."

**[Show: Application loading — point out the boot sequence in the terminal log]**

> "Notice the boot sequence in the scan log on the right — it confirms every module
> loaded successfully. You can see the custom linked list, hash map, graph, SQLite
> database, and JSON exporter all initialised.
>
> The mode indicator shows SIMULATION MODE — this is because we're running without
> physical Bluetooth hardware. In a real deployment on a device with Bluetooth, this
> would show LIVE MODE and scan real devices.
>
> The GUI uses a phosphor-green radar aesthetic on black — I designed this specifically
> because I wanted my tool to look completely different from generic student applications.
> This is what a real security tool looks like."

**[Point out GUI sections]**

> "On the left: the animated radar canvas with a rotating sweep line and hex grid background.
> In the centre: the device table with threat-level colour coding.
> On the right: the real-time scan log terminal and RSSI signal graph."

---

## [04:00 – 06:00] RUNNING A SCAN

**[Show: Application — click START SCAN]**

> "Let me start a scan. I'll set the duration to 10 seconds."

**[Show: Radar animating, devices appearing one by one]**

> "Watch the radar — as each device is discovered, a blip appears.
> The colour tells you the threat level immediately:
> - Red is CRITICAL — dangerously close, persistent, or unknown device type
> - Orange is HIGH
> - Yellow is MEDIUM
> - Green is LOW
>
> In the scan log on the right, you can see each device appearing in real time
> with its threat level, device name, and RSSI signal strength."

**[Wait for scan to complete]**

> "The scan has finished. You can see the statistics at the bottom of the radar:
> total devices found, critical threats, high threats, and total scans run."

**[Click on a CRITICAL or HIGH device in the table]**

> "If I click on this suspicious device here — watch the signal strength graph on the right.
> It shows the RSSI bar chart for this device's readings over time. The red bars indicate
> it's extremely close — less than one metre away. That's a tracker flag."

---

## [06:00 – 07:30] CUSTOM DATA STRUCTURES

**[Show: VS Code or text editor with linked_list.py open]**

> "Let me show you the data structures underneath.
>
> This is my custom doubly linked list. I built this entirely from scratch —
> no Python list internally. Each DeviceNode has prev and next pointers.
> New devices are inserted at the head in O(1) time.
> Searching is O(n) with full traversal."

**[Show: hash_map.py]**

> "This is my custom hash map. It uses a polynomial rolling hash function —
> hash equals the sum of (hash times 31 plus the ASCII value of each character)
> modulo the bucket count. Collisions are resolved with separate chaining —
> each bucket is the head of a linked chain of HashEntry nodes.
> This gives O(1) average time for insert, get, and delete."

**[Show: graph.py]**

> "And this is my adjacency list graph. Devices are nodes. If two devices appear
> in the same scan, they get an edge between them. I implemented BFS traversal
> from scratch. The suspicious device detection algorithm scores each device
> on proximity, frequency, and device class — devices scoring 2 or higher are flagged."

---

## [07:30 – 08:30] DATABASE AND EXPORT

**[Show: Application — click EXPORT button]**

> "BlueTrack saves everything to two places.
>
> First, SQLite — every device, every RSSI reading, every session is saved
> to data/bluetrack.db automatically during scanning.
> You don't have to do anything — it's persistent.
>
> Second, JSON export. Let me click Export now."

**[Show: Export dialog → OK → navigate to data/exports/]**

```bash
cat ~/BlueTrack/data/exports/bluetrack_scan_*.json | head -40
```

> "Here's the JSON file. It contains the export timestamp, session statistics,
> and the complete list of all detected devices with all their fields.
> This format can be imported into Python, analysed in a spreadsheet, or fed
> into a SIEM tool for further processing."

---

## [08:30 – 09:30] FILTERING AND THREAT ANALYSIS

**[Show: Application — use filter bar]**

> "The device table has a live filter. I can type a MAC address or device name
> to narrow down the results instantly."

**[Type 'Unknown' in filter]**

> "Here I'm filtering for Unknown devices — these are the ones with no
> identifiable device class. Combined with high proximity, these are the most
> suspicious — potential tracking devices.

**[Click CRITICAL radio button]**

> "I can also filter by threat level — clicking CRITICAL shows only the
> highest-risk devices. In a real investigation, this lets a security analyst
> focus on the most dangerous detections immediately."

---

## [09:30 – 10:00] CLOSING

**[Show: Application running with full device list]**

> "That's BlueTrack. To summarise what I built:
>
> Three custom data structures completely from scratch — doubly linked list,
> hash map with chaining, and adjacency list graph with BFS.
>
> A real Bluetooth scanner that works in live and simulation mode.
>
> A completely unique cyberpunk radar GUI that nobody else in the class has.
>
> SQLite and JSON dual persistence.
>
> 51 unit tests, all passing.
>
> And a tool that solves a genuine real-world security problem.
>
> This is BlueTrack. Thank you."

**[End recording]**

---

## 💡 RECORDING TIPS
- Keep BlueTrack's window maximised throughout
- Speak at a calm, confident pace — don't rush
- When showing code, zoom in (Ctrl+= in VS Code) so it's readable
- Do a test recording first to check audio levels
- Total time target: exactly 10 minutes
- Upload as unlisted on YouTube, copy the link for submission
