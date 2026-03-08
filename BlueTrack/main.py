"""
BlueTrack - Bluetooth Device Scanner & Tracker
ST5062CEM Programming and Algorithms 2 — Coursework 1

Run:  python main.py
"""
import tkinter as tk
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gui.main_window import BlueTrackApp

def main():
    root = tk.Tk()
    root.minsize(1000, 680)
    app = BlueTrackApp(root)
    root.mainloop()

if __name__ == "__main__":
    main()
