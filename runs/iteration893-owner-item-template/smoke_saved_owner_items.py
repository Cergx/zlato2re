"""Exercise the saved owner-item viewer against an existing read-only save."""
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
OUTPUT = Path(__file__).resolve().parent

import tkinter
from tkinter import ttk
from PIL import ImageGrab

from replay import input_play


def descendants(widget):
    for child in widget.winfo_children():
        yield child
        yield from descendants(child)


errors = []
result = {'native_game_launched': False, 'read_only_save': True}
_original_tk = tkinter.Tk


class CapturingTk(_original_tk):
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.after(1200, self.open_save_browser)

    def button(self, prefix, parent=None):
        parent = self if parent is None else parent
        for child in descendants(parent):
            if (isinstance(child, tkinter.Button)
                    and child.cget('text').startswith(prefix)):
                return child
        raise AssertionError('button not found: %s' % prefix)

    def open_save_browser(self):
        try:
            self.button('Browse save slots').invoke()
            self.after(1000, self.load_save)
        except Exception as exc:
            errors.append('open_save_browser: %s' % repr(exc))
            self.after(500, self.close_viewer)

    def load_save(self):
        try:
            window = next(
                child for child in self.winfo_children()
                if isinstance(child, tkinter.Toplevel)
                and child.title().startswith('Save slot browser'))
            table = next(
                child for child in descendants(window)
                if isinstance(child, ttk.Treeview))
            rows = table.get_children()
            if not rows:
                raise AssertionError('no save slots were offered')
            selected = next((row for row in rows
                             if 'slot0' in row.lower()), rows[0])
            table.selection_set(selected)
            table.event_generate('<<TreeviewSelect>>')
            load_button = self.button('Load wallet into inventory', window)
            if str(load_button.cget('state')) != 'normal':
                raise AssertionError('wallet-load button did not enable')
            result['selected_save'] = selected
            load_button.invoke()
            self.after(1200, self.open_saved_owner_view)
        except Exception as exc:
            errors.append('load_save: %s' % repr(exc))
            self.after(500, self.close_viewer)

    def open_saved_owner_view(self):
        try:
            button = self.button('Show saved owner-item records')
            if str(button.cget('state')) != 'normal':
                raise AssertionError('saved-owner view did not enable')
            button.invoke()
            self.after(900, self.capture_saved_owner_view)
        except Exception as exc:
            errors.append('open_saved_owner_view: %s' % repr(exc))
            self.after(500, self.close_viewer)

    def capture_saved_owner_view(self):
        try:
            window = next(
                child for child in self.winfo_children()
                if isinstance(child, tkinter.Toplevel)
                and child.title().startswith('Saved BT_HERO owner records'))
            window.lift()
            window.update_idletasks()
            text = next(
                child for child in descendants(window)
                if isinstance(child, tkinter.Text))
            lines = text.get('1.0', 'end-1c')
            images = text.image_names()
            if 'reference=1019' not in lines or 'reference=812' not in lines:
                raise AssertionError('expected reference-1019/812 records: %r'
                                     % lines)
            if len(images) < 2:
                raise AssertionError('expected both template icons; found %d'
                                     % len(images))
            left, top = window.winfo_rootx(), window.winfo_rooty()
            bounds = (left, top, left + window.winfo_width(),
                      top + window.winfo_height())
            image = ImageGrab.grab(bbox=bounds)
            capture = OUTPUT / 'saved-owner-items-window.png'
            image.save(capture)
            if image.width < 300 or image.height < 160:
                raise AssertionError('unexpectedly small capture: %r'
                                     % (image.size,))
            result.update({
                'window_title': window.title(),
                'capture': capture.name,
                'capture_dimensions': image.size,
                'capture_sha256': hashlib.sha256(
                    capture.read_bytes()).hexdigest(),
                'saved_record_lines': [line for line in lines.splitlines()
                                       if 'reference=' in line],
                'visible_icon_count': len(images),
                'backend': 'Pillow ImageGrab of actual Tk Toplevel',
            })
            self.after(700, self.close_viewer)
        except Exception as exc:
            errors.append('capture_saved_owner_view: %s' % repr(exc))
            self.after(500, self.close_viewer)

    def close_viewer(self):
        try:
            self.button('Quit viewer').invoke()
        except Exception as exc:
            errors.append('close_viewer: %s' % repr(exc))
            try:
                self.destroy()
            except tkinter.TclError:
                pass


try:
    tkinter.Tk = CapturingTk
    input_play.main(['--play', '--output', str(OUTPUT / 'viewer-output')])
except Exception as exc:
    errors.append('viewer: %s' % repr(exc))
finally:
    tkinter.Tk = _original_tk

result['errors'] = errors
result['clean_exit'] = not errors
(OUTPUT / 'gui-smoke.json').write_text(
    json.dumps(result, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(result, ensure_ascii=False, indent=2))
if errors:
    raise SystemExit(1)
