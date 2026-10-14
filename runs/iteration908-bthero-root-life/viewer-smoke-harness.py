import pathlib
import sys
import tkinter
from tkinter import ttk

repo = pathlib.Path(r'C:\re\zlato2re')
run_dir = repo / 'runs' / 'iteration908-bthero-root-life'
sys.path.insert(0, str(repo / 'replay'))
import input_play

real_button = tkinter.Button
real_selection = ttk.Treeview.selection


def auto_button(master, *args, **kwargs):
    button = real_button(master, *args, **kwargs)
    text = kwargs.get('text', '')
    command = kwargs.get('command')
    if text == 'Browse save slots (READ_ONLY / PORT_ONLY)' and command:
        button.after(300, command)
    elif text == 'Load wallet into inventory (BT_HERO only)' and command:
        button.after(500, command)
    return button


def slot1_selection(tree, *args):
    title = tree.winfo_toplevel().title()
    if title == 'Save slot browser — READ_ONLY / PORT_ONLY':
        return ('slot1.sav',)
    return real_selection(tree, *args)


tkinter.Button = auto_button
ttk.Treeview.selection = slot1_selection
input_play.main([
    '--play', 'rl_5', '--output', str(run_dir),
])
