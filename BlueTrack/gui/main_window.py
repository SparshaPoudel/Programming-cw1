"""
BlueTrack - Redesigned GUI
Readable fonts, proper spacing, clean layout.
Keeps the dark cyberpunk feel but everything is LARGE and clear.
"""

import tkinter as tk
from tkinter import ttk, messagebox
import math, random, time, threading
from datetime import datetime
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from core.scanner import BluetoothScanner
from core.linked_list import DeviceHistoryList
from core.hash_map import HashMap
from core.graph import DeviceGraph
from storage.database import Database, FileExport

# ── Colours ────────────────────────────────────────────────────────
BG        = "#0a0f0a"
PANEL     = "#111811"
CARD      = "#162016"
PHOSPHOR  = "#00e836"
PHOSLOW   = "#007a1e"
GLOW      = "#39ff14"
AMBER     = "#ffb800"
RED       = "#ff3333"
CYAN      = "#00d4ff"
TEXT      = "#d0ffd0"
DIMTEXT   = "#6ab06a"
BORDER    = "#1e4a1e"
WHITE     = "#ffffff"

THREAT_COL = {
    "CRITICAL": "#ff3333",
    "HIGH":     "#ff8c00",
    "MEDIUM":   "#ffb800",
    "LOW":      "#00e836",
}

FONT_TITLE  = ("Consolas", 16, "bold")
FONT_HEAD   = ("Consolas", 12, "bold")
FONT_BODY   = ("Consolas", 11)
FONT_SMALL  = ("Consolas", 10)
FONT_BIG    = ("Consolas", 28, "bold")
FONT_MED    = ("Consolas", 18, "bold")

# ── Radar Canvas ────────────────────────────────────────────────────
class RadarCanvas(tk.Canvas):
    RINGS = 4
    def __init__(self, parent, size=340, **kw):
        super().__init__(parent, width=size, height=size,
                         bg=BG, highlightthickness=0, **kw)
        self.size = size
        self.cx = size // 2
        self.cy = size // 2
        self.radius = size // 2 - 16
        self._angle = 0.0
        self._devices = {}
        self._running = False

    def start(self):
        self._running = True
        self._loop()

    def stop(self):
        self._running = False

    def _loop(self):
        if not self._running:
            return
        self._draw()
        self._angle = (self._angle + 2.5) % 360
        self.after(30, self._loop)

    def _draw(self):
        self.delete("all")
        self._rings()
        self._cross()
        self._sweep()
        self._blips()

    def _rings(self):
        labels = ["1m", "3m", "7m", "15m"]
        for i in range(self.RINGS):
            r = (i + 1) * self.radius // self.RINGS
            self.create_oval(self.cx-r, self.cy-r, self.cx+r, self.cy+r,
                             outline=PHOSLOW, width=1, dash=(4, 8))
            self.create_text(self.cx + r - 2, self.cy - 10,
                             text=labels[i], fill=DIMTEXT,
                             font=("Consolas", 9), anchor="e")
        self.create_oval(self.cx-self.radius, self.cy-self.radius,
                         self.cx+self.radius, self.cy+self.radius,
                         outline=PHOSPHOR, width=2)

    def _cross(self):
        r = self.radius
        for a, b in [((self.cx, self.cy-r),(self.cx, self.cy+r)),
                     ((self.cx-r, self.cy),(self.cx+r, self.cy))]:
            self.create_line(a[0], a[1], b[0], b[1],
                             fill=PHOSLOW, width=1, dash=(3, 10))

    def _sweep(self):
        ar = math.radians(self._angle)
        steps = 18
        for i in range(steps):
            trail = self._angle - (50 * i / steps)
            tr = math.radians(trail)
            g = int(230 * (1 - i/steps) * 0.6)
            col = f"#00{g:02x}00"
            ex = self.cx + self.radius * math.cos(tr)
            ey = self.cy + self.radius * math.sin(tr)
            w = max(1, 3 - i // 6)
            self.create_line(self.cx, self.cy, ex, ey, fill=col, width=w)
        ex = self.cx + self.radius * math.cos(ar)
        ey = self.cy + self.radius * math.sin(ar)
        self.create_line(self.cx, self.cy, ex, ey, fill=GLOW, width=2)
        self.create_oval(self.cx-5, self.cy-5, self.cx+5, self.cy+5,
                         fill=PHOSPHOR, outline=GLOW)

    def _blips(self):
        for mac, d in self._devices.items():
            x, y, col, name = d["x"], d["y"], d["col"], d["name"]
            dev_ang = math.degrees(math.atan2(y-self.cy, x-self.cx)) % 360
            near = abs((self._angle % 360 - dev_ang + 540) % 360 - 180) < 6
            if near:
                d["pulse"] = min(d.get("pulse", 0) + 10, 14)
            p = d.get("pulse", 0)
            r = 7 + p
            if p > 0:
                self.create_oval(x-r-5, y-r-5, x+r+5, y+r+5,
                                 outline=col, width=1, fill="")
                d["pulse"] = max(0, p - 1)
            self.create_oval(x-r, y-r, x+r, y+r, fill=col, outline=WHITE, width=1)
            lx = x + 13 if x > self.cx else x - 13
            anch = "w" if x > self.cx else "e"
            self.create_text(lx, y - 4, text=name[:10],
                             fill=PHOSPHOR, font=("Consolas", 9), anchor=anch)

    def place_device(self, mac, rssi, name, threat):
        h = sum(ord(c) for c in mac)
        ang = math.radians((h * 137.508) % 360)
        ring_i = (0 if rssi>=-40 else 1 if rssi>=-55 else 2 if rssi>=-70 else 3)
        dist = (ring_i + 0.6) * (self.radius / self.RINGS)
        self._devices[mac] = {
            "x": self.cx + dist * math.cos(ang),
            "y": self.cy + dist * math.sin(ang),
            "col": THREAT_COL.get(threat, PHOSPHOR),
            "name": name, "pulse": 0,
        }

    def clear_devices(self):
        self._devices.clear()


# ── Helpers ─────────────────────────────────────────────────────────
def card(parent, **kw):
    return tk.Frame(parent, bg=CARD, highlightthickness=1,
                    highlightbackground=BORDER, **kw)

def label(parent, text, font=FONT_BODY, fg=TEXT, **kw):
    return tk.Label(parent, text=text, font=font, bg=parent["bg"], fg=fg, **kw)

def btn(parent, text, cmd, fg=PHOSPHOR, width=12):
    b = tk.Button(parent, text=text, command=cmd,
                  font=FONT_HEAD, bg=CARD, fg=fg,
                  activebackground=fg, activeforeground=BG,
                  relief="flat", cursor="hand2", width=width, pady=8,
                  highlightthickness=1, highlightbackground=fg)
    return b


class StatCard(tk.Frame):
    def __init__(self, parent, title, color=PHOSPHOR, **kw):
        super().__init__(parent, bg=CARD, highlightthickness=1,
                         highlightbackground=color, **kw)
        tk.Label(self, text=title, font=FONT_SMALL, bg=CARD,
                 fg=DIMTEXT).pack(pady=(10,2))
        self._v = tk.StringVar(value="0")
        tk.Label(self, textvariable=self._v, font=FONT_BIG,
                 bg=CARD, fg=color).pack(pady=(0,10))
    def set(self, v): self._v.set(str(v))


# ── Main App ─────────────────────────────────────────────────────────
class BlueTrackApp:
    def __init__(self, root):
        self.root = root
        self.root.title("BlueTrack — Bluetooth Device Scanner & Tracker")
        self.root.configure(bg=BG)
        self.root.geometry("1280x800")
        self.root.minsize(1100, 720)

        self.scanner    = BluetoothScanner()
        self.history    = DeviceHistoryList()
        self.cache      = HashMap(256)
        self.graph      = DeviceGraph()
        self.db         = Database()
        self.exporter   = FileExport()
        self.session_id = self.db.create_session(self.scanner.mode)
        self._rows      = {}
        self._scan_n    = 0
        self._sel_mac   = None
        self._rssi_buf  = []

        self._build()
        self._boot()
        self.radar.start()

    # ── Build UI ────────────────────────────────────────────────────

    def _build(self):
        self._topbar()
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill=tk.BOTH, expand=True, padx=10, pady=(4,10))
        self._left(body)
        self._center(body)
        self._right(body)
        self._statusbar()

    def _topbar(self):
        bar = tk.Frame(self.root, bg=PANEL, height=56)
        bar.pack(fill=tk.X)
        bar.pack_propagate(False)

        self._blink = tk.StringVar(value="◉")
        tk.Label(bar, textvariable=self._blink, font=("Consolas",20,"bold"),
                 bg=PANEL, fg=PHOSPHOR).pack(side=tk.LEFT, padx=(16,6))

        tk.Label(bar, text="BlueTrack", font=("Consolas",22,"bold"),
                 bg=PANEL, fg=GLOW).pack(side=tk.LEFT)

        tk.Label(bar, text="  Bluetooth Device Scanner & Threat Tracker",
                 font=("Consolas",13), bg=PANEL, fg=DIMTEXT).pack(side=tk.LEFT, padx=8)

        self._mode_v = tk.StringVar(value=f"[ {self.scanner.mode} ]")
        tk.Label(bar, textvariable=self._mode_v, font=FONT_HEAD,
                 bg=PANEL, fg=CYAN).pack(side=tk.RIGHT, padx=16)

        self._clock_v = tk.StringVar()
        tk.Label(bar, textvariable=self._clock_v, font=FONT_BODY,
                 bg=PANEL, fg=DIMTEXT).pack(side=tk.RIGHT, padx=16)

        tk.Frame(self.root, bg=PHOSPHOR, height=2).pack(fill=tk.X)
        self._tick_clock()
        self._blink_loop()

    def _left(self, parent):
        f = tk.Frame(parent, bg=BG, width=370)
        f.pack(side=tk.LEFT, fill=tk.Y, padx=(0,8), pady=4)
        f.pack_propagate(False)

        # Radar
        rc = card(f)
        rc.pack(fill=tk.X, pady=(0,8))
        label(rc, "◈  PROXIMITY RADAR", font=FONT_HEAD, fg=PHOSPHOR).pack(
            anchor=tk.W, padx=12, pady=(10,4))
        self.radar = RadarCanvas(rc, size=330)
        self.radar.pack(padx=12, pady=(0,12))

        # Scan controls
        cc = card(f)
        cc.pack(fill=tk.X, pady=(0,8))
        label(cc, "◈  CONTROLS", font=FONT_HEAD, fg=PHOSPHOR).pack(
            anchor=tk.W, padx=12, pady=(10,8))

        brow = tk.Frame(cc, bg=CARD)
        brow.pack(fill=tk.X, padx=12, pady=(0,8))
        self._scanbtn = btn(brow, "▶  START SCAN", self._toggle, PHOSPHOR, 14)
        self._scanbtn.pack(side=tk.LEFT, padx=(0,6))
        btn(brow, "⬇  EXPORT",  self._export,  CYAN, 10).pack(side=tk.LEFT, padx=(0,6))
        btn(brow, "✕  CLEAR",   self._clear,   RED,   8).pack(side=tk.LEFT)

        drow = tk.Frame(cc, bg=CARD)
        drow.pack(fill=tk.X, padx=12, pady=(0,12))
        label(drow, "Duration:", font=FONT_BODY, fg=DIMTEXT).pack(side=tk.LEFT)
        self._dur = tk.IntVar(value=10)
        tk.Scale(drow, from_=5, to=30, orient=tk.HORIZONTAL,
                 variable=self._dur, bg=CARD, fg=TEXT,
                 troughcolor=BORDER, highlightthickness=0,
                 activebackground=GLOW, font=FONT_SMALL,
                 length=180).pack(side=tk.LEFT, padx=8)
        label(drow, "sec", font=FONT_BODY, fg=DIMTEXT).pack(side=tk.LEFT)

        # Stat cards
        sc = card(f)
        sc.pack(fill=tk.X)
        label(sc, "◈  STATISTICS", font=FONT_HEAD, fg=PHOSPHOR).pack(
            anchor=tk.W, padx=12, pady=(10,8))
        row = tk.Frame(sc, bg=CARD)
        row.pack(fill=tk.X, padx=12, pady=(0,12))
        self._st_total = StatCard(row, "TOTAL",    PHOSPHOR)
        self._st_crit  = StatCard(row, "CRITICAL", RED)
        self._st_high  = StatCard(row, "HIGH",     AMBER)
        self._st_scans = StatCard(row, "SCANS",    CYAN)
        for s in (self._st_total, self._st_crit, self._st_high, self._st_scans):
            s.pack(side=tk.LEFT, expand=True, fill=tk.X, padx=3)

    def _center(self, parent):
        f = tk.Frame(parent, bg=BG)
        f.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0,8), pady=4)

        dc = card(f)
        dc.pack(fill=tk.BOTH, expand=True)
        label(dc, "◈  DETECTED DEVICES", font=FONT_HEAD, fg=PHOSPHOR).pack(
            anchor=tk.W, padx=14, pady=(12,6))

        # Filter row
        fr = tk.Frame(dc, bg=CARD)
        fr.pack(fill=tk.X, padx=14, pady=(0,8))
        label(fr, "Search:", font=FONT_BODY, fg=DIMTEXT).pack(side=tk.LEFT)
        self._filt = tk.StringVar()
        self._filt.trace("w", self._filter)
        tk.Entry(fr, textvariable=self._filt, font=FONT_BODY,
                 bg=PANEL, fg=TEXT, insertbackground=TEXT,
                 relief="flat", highlightthickness=1,
                 highlightbackground=BORDER, width=22
                 ).pack(side=tk.LEFT, padx=8, ipady=4)

        self._tfilt = tk.StringVar(value="ALL")
        for t in ("ALL","CRITICAL","HIGH","MEDIUM","LOW"):
            c = THREAT_COL.get(t, PHOSPHOR)
            tk.Radiobutton(fr, text=t, variable=self._tfilt,
                           value=t, command=self._filter,
                           bg=CARD, fg=c, activebackground=CARD,
                           selectcolor=CARD, font=FONT_SMALL,
                           highlightthickness=0).pack(side=tk.LEFT, padx=4)

        # Treeview
        tf = tk.Frame(dc, bg=CARD)
        tf.pack(fill=tk.BOTH, expand=True, padx=14, pady=(0,14))

        style = ttk.Style()
        style.theme_use("default")
        style.configure("BT.Treeview",
                        background=PANEL, foreground=TEXT,
                        fieldbackground=PANEL, rowheight=36,
                        font=FONT_BODY, borderwidth=0)
        style.configure("BT.Treeview.Heading",
                        background=CARD, foreground=PHOSPHOR,
                        font=FONT_HEAD, relief="flat")
        style.map("BT.Treeview",
                  background=[("selected","#1a3a1a")],
                  foreground=[("selected", GLOW)])

        cols = ("icon","name","mac","rssi","dist","type","threat","seen")
        self.tree = ttk.Treeview(tf, columns=cols,
                                 show="headings", style="BT.Treeview")
        hdrs = [("", 36),("Device Name",180),("MAC Address",160),
                ("Signal",80),("Distance",90),("Type",100),("Threat",90),("#",40)]
        for col,(h,w) in zip(cols, hdrs):
            self.tree.heading(col, text=h)
            self.tree.column(col, width=w,
                             anchor=tk.CENTER if w<100 else tk.W)

        sb = ttk.Scrollbar(tf, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        for t,c in THREAT_COL.items():
            self.tree.tag_configure(t.lower(), foreground=c)
        self.tree.bind("<<TreeviewSelect>>", self._sel)

    def _right(self, parent):
        f = tk.Frame(parent, bg=BG, width=300)
        f.pack(side=tk.LEFT, fill=tk.Y, pady=4)
        f.pack_propagate(False)

        # Log
        lc = card(f)
        lc.pack(fill=tk.BOTH, expand=True, pady=(0,8))
        label(lc, "◈  SCAN LOG", font=FONT_HEAD, fg=PHOSPHOR).pack(
            anchor=tk.W, padx=12, pady=(10,6))

        lf = tk.Frame(lc, bg=PANEL)
        lf.pack(fill=tk.BOTH, expand=True, padx=12, pady=(0,12))

        self.log = tk.Text(lf, font=FONT_BODY, bg=PANEL, fg=TEXT,
                           insertbackground=TEXT, relief="flat",
                           state=tk.DISABLED, wrap=tk.WORD)
        ls = ttk.Scrollbar(lf, orient=tk.VERTICAL, command=self.log.yview)
        self.log.configure(yscrollcommand=ls.set)
        self.log.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=4, pady=4)
        ls.pack(side=tk.RIGHT, fill=tk.Y)

        self.log.tag_config("critical", foreground=RED)
        self.log.tag_config("high",     foreground=AMBER)
        self.log.tag_config("medium",   foreground="#ffb800")
        self.log.tag_config("low",      foreground=PHOSPHOR)
        self.log.tag_config("dim",      foreground=DIMTEXT)
        self.log.tag_config("hdr",      foreground=GLOW)

        # Signal graph
        gc = card(f)
        gc.pack(fill=tk.X)
        label(gc, "◈  SIGNAL STRENGTH", font=FONT_HEAD, fg=PHOSPHOR).pack(
            anchor=tk.W, padx=12, pady=(10,4))
        self.sigcv = tk.Canvas(gc, height=130, bg=PANEL,
                               highlightthickness=0)
        self.sigcv.pack(fill=tk.X, padx=12, pady=(0,12))
        label(gc, "← Click a device to view signal history",
              font=FONT_SMALL, fg=DIMTEXT).pack(anchor=tk.W, padx=12, pady=(0,8))

    def _statusbar(self):
        tk.Frame(self.root, bg=PHOSLOW, height=1).pack(fill=tk.X)
        bar = tk.Frame(self.root, bg=PANEL, height=32)
        bar.pack(fill=tk.X, side=tk.BOTTOM)
        bar.pack_propagate(False)
        self._status = tk.StringVar(value="READY")
        tk.Label(bar, textvariable=self._status, font=FONT_BODY,
                 bg=PANEL, fg=TEXT).pack(side=tk.LEFT, padx=14)
        tk.Label(bar, text="ST5062CEM  //  BlueTrack v1.0  //  Softwarica College",
                 font=FONT_BODY, bg=PANEL, fg=DIMTEXT).pack(side=tk.RIGHT, padx=14)

    # ── Boot sequence ────────────────────────────────────────────────
    def _boot(self):
        msgs = [
            ("BlueTrack v1.0 — Bluetooth Surveillance\n", "hdr"),
            ("─"*38+"\n", "dim"),
            ("[OK]  Custom LinkedList     ready\n", "low"),
            ("[OK]  Custom HashMap        ready\n", "low"),
            ("[OK]  Custom DeviceGraph    ready\n", "low"),
            ("[OK]  SQLite database       ready\n", "low"),
            ("[OK]  JSON exporter         ready\n", "low"),
            (f"[OK]  Scanner mode:  {self.scanner.mode}\n", "hdr"),
            ("─"*38+"\n", "dim"),
            ("Awaiting scan command...\n\n", "dim"),
        ]
        d = 0
        for txt, tag in msgs:
            self.root.after(d, lambda t=txt, g=tag: self._log(t, g))
            d += 100

    # ── Actions ──────────────────────────────────────────────────────
    def _toggle(self):
        if self.scanner.is_scanning:
            self.scanner.stop_scan()
            self._scanbtn.config(text="▶  START SCAN", fg=PHOSPHOR,
                                 highlightbackground=PHOSPHOR)
            self._setstatus("Scan stopped.")
            self.db.close_session(self.session_id,
                                  self.history.get_suspicious_count())
        else:
            self.scanner.on_device_found  = self._on_dev
            self.scanner.on_scan_complete = self._on_done
            self.scanner.on_error         = lambda e: self._log(f"[ERROR] {e}\n","critical")
            dur = self._dur.get()
            self.scanner.start_scan(dur)
            self._scan_n += 1
            self._st_scans.set(self._scan_n)
            self.session_id = self.db.create_session(self.scanner.mode)
            self._scanbtn.config(text="◼  STOP SCAN", fg=RED,
                                 highlightbackground=RED)
            self._log(f"\n[{datetime.now().strftime('%H:%M:%S')}]  ", "dim")
            self._log(f"SCAN #{self._scan_n} STARTED  ({dur}s)\n", "hdr")
            self._setstatus(f"Scanning...  duration: {dur}s")

    def _on_dev(self, d):
        self.root.after(0, lambda dev=d: self._proc(dev))

    def _proc(self, d):
        mac, name, rssi = d["mac"], d["name"], d["rssi"]
        threat, cls = d["threat"], d["device_class"]
        icons = {"Phone":"📱","Computer":"💻","Audio/Video":"🎧",
                 "Wearable":"⌚","Peripheral":"🖱","Imaging":"🖨","Unknown":"❓"}
        icon = icons.get(cls, "❓")

        self.history.prepend(mac, name, rssi, cls, d["timestamp"])
        self.cache.insert(mac, d)
        self.graph.add_node(mac, name, cls)
        self.graph.update_rssi(mac, d["timestamp"], rssi)
        self.db.save_device(self.session_id, d)
        self.radar.place_device(mac, rssi, name, threat)

        vals = (icon, name, mac, f"{rssi} dBm",
                d["distance"], cls, threat, d["seen_count"])
        tag = threat.lower()
        if mac in self._rows:
            self.tree.item(self._rows[mac], values=vals, tags=(tag,))
        else:
            iid = self.tree.insert("", 0, values=vals, tags=(tag,))
            self._rows[mac] = iid

        self._log(f"[{d['timestamp']}]  ", "dim")
        self._log(f"{threat:<8}  ", tag)
        self._log(f"{icon} {name[:20]:<20}  {rssi:>4} dBm\n")

        self._refresh_stats()
        if self._sel_mac == mac:
            self._rssi_buf.append(rssi)
            self._draw_sig()

    def _on_done(self, count):
        self.root.after(0, lambda: self._finish(count))

    def _finish(self, count):
        # Update mode label now we know if real scan worked
        self._mode_v.set(f"[ {self.scanner.mode} ]")
        self._scanbtn.config(text="▶  START SCAN", fg=PHOSPHOR,
                             highlightbackground=PHOSPHOR)
        s = len(self.graph.get_suspicious_devices())
        self.db.close_session(self.session_id, s)
        self._log(f"\n{'─'*38}\n", "dim")
        self._log(f"Done.  {count} devices found,  {s} suspicious\n\n",
                  "critical" if s else "hdr")
        self._setstatus(f"Scan complete — {count} devices found,  {s} suspicious")

    def _refresh_stats(self):
        st = self.db.get_stats()
        self._st_total.set(st["total_devices"])
        self._st_crit.set(st["critical"])
        self._st_high.set(st["high"])

    def _sel(self, _):
        s = self.tree.selection()
        if not s: return
        vals = self.tree.item(s[0], "values")
        if len(vals) >= 3:
            mac = vals[2]
            self._sel_mac = mac
            rows = self.db.get_rssi_history(mac)
            self._rssi_buf = [r["rssi"] for r in rows]
            self._draw_sig()

    def _draw_sig(self):
        self.sigcv.delete("all")
        if not self._rssi_buf:
            return
        w = self.sigcv.winfo_width() or 270
        h = 130
        bars = self._rssi_buf[-20:]
        bw = max(6, (w - 20) // max(len(bars), 1))
        for i, rssi in enumerate(bars):
            norm = (rssi - (-100)) / ((-20) - (-100))
            bh = int(norm * (h - 24))
            x0 = 10 + i * bw
            y0 = h - 12 - bh
            col = RED if rssi>-40 else AMBER if rssi>-55 else PHOSPHOR
            self.sigcv.create_rectangle(x0, y0, x0+bw-2, h-12,
                                        fill=col, outline="")
        self.sigcv.create_text(10, 6, text=f"{-20} dBm",
                               anchor="w", fill=DIMTEXT, font=("Consolas",9))
        self.sigcv.create_text(10, h-16, text="-100 dBm",
                               anchor="w", fill=DIMTEXT, font=("Consolas",9))
        self.sigcv.create_text(w-6, 6, text=f"Latest: {self._rssi_buf[-1]} dBm",
                               anchor="e", fill=TEXT, font=("Consolas",10,"bold"))

    def _filter(self, *_):
        txt = self._filt.get().lower()
        tf  = self._tfilt.get()
        for mac, iid in self._rows.items():
            v = self.tree.item(iid, "values")
            if not v: continue
            tm = txt in str(v[1]).lower() or txt in str(v[2]).lower()
            tt = tf == "ALL" or str(v[6]) == tf
            if tm and tt: self.tree.reattach(iid, "", 0)
            else:          self.tree.detach(iid)

    def _export(self):
        devs = [{"mac":n.mac,"name":n.name,"rssi":n.rssi,
                 "class":n.device_class,"time":n.timestamp}
                for n in self.history.to_list()]
        if not devs:
            messagebox.showinfo("No Data", "Nothing to export yet — run a scan first.")
            return
        path = self.exporter.export(devs, self.db.get_stats())
        messagebox.showinfo("Exported", f"Saved to:\n{path}")
        self._setstatus(f"Exported {len(devs)} devices → {path}")

    def _clear(self):
        if not messagebox.askyesno("Clear", "Clear all scan data from memory?"):
            return
        self.history.clear()
        self.graph.clear()
        self.cache = HashMap(256)
        self.radar.clear_devices()
        for iid in self._rows.values():
            self.tree.delete(iid)
        self._rows.clear()
        self.log.config(state=tk.NORMAL)
        self.log.delete("1.0", tk.END)
        self.log.config(state=tk.DISABLED)
        self._rssi_buf.clear()
        self.sigcv.delete("all")
        self._st_total.set(0); self._st_crit.set(0); self._st_high.set(0)
        self._boot()
        self._setstatus("Cleared.")

    # ── Utilities ────────────────────────────────────────────────────
    def _log(self, text, tag=""):
        self.log.config(state=tk.NORMAL)
        if tag: self.log.insert(tk.END, text, tag)
        else:   self.log.insert(tk.END, text)
        self.log.see(tk.END)
        self.log.config(state=tk.DISABLED)

    def _setstatus(self, msg):
        ts = datetime.now().strftime("%H:%M:%S")
        self._status.set(f"[{ts}]   {msg}")

    def _tick_clock(self):
        self._clock_v.set(datetime.now().strftime("%Y-%m-%d   %H:%M:%S"))
        self.root.after(1000, self._tick_clock)

    def _blink_loop(self):
        self._blink.set("○" if self._blink.get()=="◉" else "◉")
        self.root.after(900, self._blink_loop)
