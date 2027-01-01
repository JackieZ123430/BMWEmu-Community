"""Exercise the extracted launcher's widgets and an actual child self-test."""
from pathlib import Path
from unittest.mock import patch
import sys
import tkinter as tk
import tkinter.ttk as ttk

app = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(app))
from desktop.launcher import open_window

def widgets(widget):
    for child in widget.winfo_children():
        yield child
        yield from widgets(child)

window = tk.Tk()
window.withdraw()
passed = []

def verify():
    logs = [w.get('1.0','end') for w in widgets(window) if isinstance(w,tk.Text)]
    if logs and 'self-test · 0' in logs[0]:
        passed.append('OK')
        window.destroy()
    else:
        window.after(100,verify)

def invoke():
    buttons = [w for w in widgets(window) if isinstance(w,ttk.Button)]
    print('Desktop controls:',[b['text'] for b in buttons])
    next(b for b in buttons if b['text'] in ('Self-test','自检')).invoke()
    verify()

with patch.object(tk,'Tk',return_value=window):
    window.after(100,invoke)
    window.after(30000,window.destroy)
    open_window(app)
assert passed, 'Desktop self-test did not complete'
print('Desktop launch and self-test OK')
