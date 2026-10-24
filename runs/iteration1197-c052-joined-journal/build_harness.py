from __future__ import annotations

import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys_path = ROOT / 'tools'
import sys
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(sys_path))
from automation.host_paths import (  # noqa: E402
    assert_writable_target, immutable_input_roots, is_within,
    resolve_host_path)

PROJECT = resolve_host_path('project_root').resolve()
OUT = assert_writable_target(
    (ROOT / 'runs' / 'iteration1197-c052-joined-journal').resolve())
if not is_within(OUT, PROJECT):
    raise RuntimeError('harness output escaped project_root')
for key, protected in immutable_input_roots().items():
    if is_within(OUT, protected):
        raise RuntimeError('harness output overlaps immutable input %s' % key)

BASE = ROOT / 'runs' / 'iteration1196-c052-journal-context' / 'attempt3_viewer_verify.py'
TARGET = OUT / 'viewer_verify.py'
if TARGET.exists():
    existing_target_hash = hashlib.sha256(TARGET.read_bytes()).hexdigest()
    if existing_target_hash != 'bde1210038ca4c8648c03c1bd05a515cb5acdb8e5e3f86a31b76f60d49d2bcc2':
        raise RuntimeError('refusing to overwrite unexpected harness: %s' % TARGET)
BASE_SHA256 = 'a978d8a'


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


if not BASE.is_file():
    raise RuntimeError('retained base harness is missing: %s' % BASE)
actual_base_hash = sha256(BASE)
if not actual_base_hash.startswith(BASE_SHA256):
    raise RuntimeError('retained base harness changed: %s' % actual_base_hash)

source_paths = (
    'replay/input_play.py', 'replay/quest_registration.py',
    'replay/game_clock.py', 'replay/cs_dialogue.py',
    'replay/dialogue_entry.py', 'replay/ui_panel.py')
prior_source_manifests = (
    ROOT / 'runs' / 'iteration1194-c052-composed-journal' / 'manifest.json',
    ROOT / 'runs' / 'iteration1195-c052-journal-connection' / 'manifest.json')
prior_pins = [json.loads(path.read_text(encoding='utf-8'))['source_hashes']
              for path in prior_source_manifests]
if prior_pins[0] != prior_pins[1]:
    raise RuntimeError('1194/1195 production source pins disagree')
current_pins = {name: sha256(ROOT / name) for name in source_paths}
if current_pins != prior_pins[0]:
    raise RuntimeError('production revision differs from retained joined-arm pins')

source = BASE.read_text(encoding='utf-8')


def sub(old, new, expected=1):
    global source
    count = source.count(old)
    if count != expected:
        raise RuntimeError('anchor count %d != %d for %r' % (count, expected, old[:100]))
    source = source.replace(old, new)


def between(start, end, replacement):
    global source
    if source.count(start) != 1 or source.count(end) != 1:
        raise RuntimeError('block anchors are not unique: %r / %r' % (start, end))
    first = source.index(start)
    last = source.index(end)
    if last <= first:
        raise RuntimeError('block anchors are out of order')
    source = source[:first] + replacement + source[last:]


sub("OUT = (ROOT / 'runs' / 'iteration1196-c052-journal-context').resolve()\n",
    "OUT = Path(__file__).resolve().parent\n"
    "BASE = ROOT / 'runs' / 'iteration1196-c052-journal-context' / 'attempt3_viewer_verify.py'\n")
sub("    journal_handler_returns = []\n    keyboard_action = {'name': None, 'event_type': None}\n",
    "    journal_handler_returns = []\n"
    "    key_event_observations = []\n"
    "    journal_open_calls = []\n"
    "    keyboard_action = {'name': None, 'event_type': None}\n"
    "    key_event_observer = {'original': None, 'wrapper': None,\n"
    "                          'restored': True,\n"
    "                          'original_binding_script_sha256': None}\n"
    "    journal_open_observer = {'cell': None, 'original': None,\n"
    "                             'wrapper': None, 'restored': True,\n"
    "                             'original_id': None, 'wrapper_id': None}\n"
    "    secondary_focus_widgets = {}\n"
    "    active_dialogue_evidence = {}\n"
    "    secondary_focus_evidence = {}\n"
    "    hud_evidence = {}\n"
    "    pan_evidence = {}\n")
sub("            'dialogue_index': state.get('dialogue_index'),\n",
    "            'dialogue_index': state.get('dialogue_index'),\n"
    "            'dialogue_page_kind': (None if page is None else page.get('kind')),\n")
sub("            'display_size': holder.get('display_size'),\n",
    "            'display_size': holder.get('display_size'),\n"
    "            'viewport_offset': tuple(ctx['viewport']['offset']),\n"
    "            'game_clock_public_words': (\n"
    "                None if state.get('game_clock') is None else\n"
    "                list(state['game_clock'].snapshot())),\n"
    "            'game_clock_last_tick': (\n"
    "                None if state.get('game_clock') is None else\n"
    "                state['game_clock'].last_tick),\n")
sub("        events.append(event)\n        return event\n\n    def journal_text():\n",
    "        events.append(event)\n"
    "        return event\n\n"
    "    stable_session_fields = (\n"
    "        'dialogue_admission', 'dialogue_index', 'dialogue_page_kind',\n"
    "        'inventory_visible', 'inventory_panel_loaded', 'keys', 'display_keys',\n"
    "        'lines', 'selectable_keys', 'calculated_only_selectable_keys',\n"
    "        'script_state', 'owner', 'owner_ref1019_count', 'owner_money',\n"
    "        'quest_pending', 'quest_roots', 'diary_roots', 'delivery_generation',\n"
    "        'delivery_active', 'presentation_cached_id', 'presentation_mirror_id',\n"
    "        'presentation_closed', 'journal_text', 'journal_visible',\n"
    "        'dialogue_error')\n\n"
    "    def assert_fields_unchanged(before, after, fields, label):\n"
    "        changed = {field: (before[field], after[field])\n"
    "                   for field in fields if before[field] != after[field]}\n"
    "        if changed:\n"
    "            raise AssertionError('%s changed session state: %r' % (label, changed))\n\n"
    "    def journal_text():\n")
sub("    def journal_context_allowed():\n"
    "        handler = key_connection.get('handler')\n"
    "        if handler is None:\n"
    "            raise AssertionError('original live on_key handler was not captured')\n"
    "        predicate = inspect.getclosurevars(handler).nonlocals.get(\n"
    "            'journal_action_context_allowed')\n"
    "        if not callable(predicate):\n"
    "            raise AssertionError('live on_key context predicate is unavailable')\n"
    "        return predicate()\n",
    "    def journal_context_allowed():\n"
    "        handler = key_connection.get('handler')\n"
    "        if handler is None:\n"
    "            candidates = [func for widget, func, _add in captured_key_bindings\n"
    "                          if widget is root and\n"
    "                          getattr(func, '__name__', '') == 'on_key']\n"
    "            if len(candidates) != 1:\n"
    "                raise AssertionError('expected one original live on_key callback')\n"
    "            handler = candidates[0]\n"
    "        predicate = inspect.getclosurevars(handler).nonlocals.get(\n"
    "            'journal_action_context_allowed')\n"
    "        if not callable(predicate):\n"
    "            raise AssertionError('live on_key context predicate is unavailable')\n"
    "        return predicate()\n")

observer_helpers = """    def install_key_event_observer(handler):
        if key_event_observer['original'] not in (None, handler):
            raise AssertionError('key event observer changed original callback')
        key_event_observer['original'] = handler

        def observed(event):
            result = handler(event)
            if (event.keysym or '').lower() == 'j':
                widget = event.widget
                top = widget.winfo_toplevel()
                key_event_observations.append({
                    'action': keyboard_action.get('name'),
                    'keysym': (event.keysym or '').lower(),
                    'state': int(getattr(event, 'state', 0)),
                    'widget_class': widget.winfo_class(),
                    'widget_id': int(widget.winfo_id()),
                    'focus_toplevel': ('primary-root' if top is root else
                                       'secondary-journal'),
                    'toplevel_hwnd': top_hwnd(top),
                    'root_hwnd': top_hwnd(root),
                    'result': result,
                    'dialogue_index': state.get('dialogue_index'),
                    'journal_visible': journal_visible(),
                    'viewport_offset': tuple(ctx['viewport']['offset']),
                })
            return result

        old_bind_all(root, '<Key>', observed)
        key_event_observer['wrapper'] = observed
        key_event_observer['restored'] = False
        return observed

    def restore_key_event_observer():
        if key_event_observer['wrapper'] is None or key_event_observer['restored']:
            return
        try:
            root_exists = bool(root.winfo_exists())
        except tkinter.TclError:
            root_exists = False
        if not root_exists:
            return
        old_bind_all(root, '<Key>', key_event_observer['original'])
        key_event_observer['restored'] = True

    def install_journal_open_observer(handler):
        freevars = handler.__code__.co_freevars
        if 'open_quest_journal' not in freevars or handler.__closure__ is None:
            raise AssertionError('live on_key Journal opener closure is unavailable')
        index = freevars.index('open_quest_journal')
        cell = handler.__closure__[index]
        original = cell.cell_contents
        if not callable(original):
            raise AssertionError('live on_key Journal opener is not callable')

        def observed_open():
            journal_open_calls.append({
                'action': keyboard_action.get('name'),
                'original_function_id': id(original),
            })
            return original()

        cell.cell_contents = observed_open
        journal_open_observer.update({
            'cell': cell, 'original': original, 'wrapper': observed_open,
            'restored': False, 'original_id': id(original),
            'wrapper_id': id(observed_open),
        })

    def restore_journal_open_observer():
        if journal_open_observer['cell'] is None or journal_open_observer['restored']:
            return
        cell = journal_open_observer['cell']
        if cell.cell_contents is not journal_open_observer['wrapper']:
            raise AssertionError('Journal opener closure changed before restore')
        cell.cell_contents = journal_open_observer['original']
        journal_open_observer['restored'] = True

"""
sub("    def journal_context_allowed():\n", observer_helpers +
    "    def journal_context_allowed():\n", expected=1)

secondary_sender = """    def send_j_to_secondary(action, window, focus_widget):
        keyboard_action['name'] = action
        hwnd = foreground_gate(window, action)
        focus_widget.focus_force()
        window.update_idletasks()
        focus = window.focus_get()
        if focus is not focus_widget:
            raise AssertionError('%s did not focus the intended secondary control' % action)
        if focus.winfo_toplevel() is not window:
            raise AssertionError('%s focus escaped the Journal Toplevel' % action)
        focus_class = focus.winfo_class()
        if focus_class not in ('Button', 'TButton'):
            raise AssertionError('%s focus is not a Journal control: %s' %
                                 (action, focus_class))
        foreground = int(user32.GetForegroundWindow() or 0)
        if foreground != hwnd:
            raise AssertionError('%s foreground HWND %x != Journal HWND %x' %
                                 (action, foreground, hwnd))
        down = INPUT()
        down.type = 1
        down.ki = KEYBDINPUT(0x4A, 0, 0, 0, 0)
        up = INPUT()
        up.type = 1
        up.ki = KEYBDINPUT(0x4A, 0, 0x0002, 0, 0)
        items = (INPUT * 2)(down, up)
        sent = int(user32.SendInput(2, items, ctypes.sizeof(INPUT)))
        if sent != 2:
            raise ctypes.WinError(ctypes.get_last_error())
        input_events.append({
            'kind': 'keyboard_sendinput', 'action': action, 'vk': 0x4A,
            'down_up_count': sent, 'focus_class': focus_class,
            'focus_toplevel': 'secondary-journal', 'target_hwnd': hwnd,
            'foreground_after': int(user32.GetForegroundWindow() or 0),
        })

"""
sub("    def send_v(action):\n        return send_key(action, 0x56)\n\n",
    "    def send_v(action):\n        return send_key(action, 0x56)\n\n" + secondary_sender)

capture_and_connection_arms = """    def capture_current_key_handler():
        candidates = [func for widget, func, _add in captured_key_bindings
                      if widget is root and getattr(func, '__name__', '') == 'on_key']
        if len(candidates) != 1:
            raise AssertionError('expected one unmodified root on_key callback, got %d'
                                 % len(candidates))
        handler = candidates[0]
        key_connection['handler'] = handler
        key_connection['restored'] = True
        inventory_context_evidence['original_on_key_handler'] = {
            'name': handler.__name__,
            'first_line': handler.__code__.co_firstlineno,
            'source_sha256': hashlib.sha256(
                inspect.getsource(handler).encode('utf-8')).hexdigest(),
            'callback_object_id': id(handler),
            'live_root_binding_count': len(candidates),
            'original_binding_script_sha256':
                key_event_observer['original_binding_script_sha256'],
            'observed_binding_script_sha256': hashlib.sha256(
                str(root.tk.call('bind', 'all', '<Key>')).encode('utf-8')).hexdigest(),
            'dispatcher_replaced': False,
        }
        if state.get('inventory_visible') is not False or journal_visible():
            raise AssertionError('connection control must begin settled and closed')
        connection_evidence['context_allowed_before_ablation'] = journal_context_allowed()
        if connection_evidence['context_allowed_before_ablation'] is not True:
            raise AssertionError('live Journal context is not admitted before ablation')
        connection_evidence['before_ablation'] = snapshot(
            'before-journal-key-connection-ablation')
        install_key_connection_ablation()
        send_j('journal-key-connection-ablation')
        later(journal_key_connection_refused)

    def journal_key_connection_refused():
        before = connection_evidence['before_ablation']
        after = snapshot('journal-key-connection-ablation-refused')
        assert_fields_unchanged(before, after, stable_session_fields,
                                'key connection ablation refusal')
        if journal_visible() or state.get('quest_window') is not None:
            raise AssertionError('ablated J opened the Journal')
        if journal_context_allowed() is not True:
            raise AssertionError('J refusal was not caused by connection ablation')
        if not journal_ablation_calls or journal_ablation_calls[-1].get('action') != \
                'journal-key-connection-ablation':
            raise AssertionError('ablated original handler did not reach disconnected opener')
        if not journal_handler_returns or journal_handler_returns[-1] != 'break':
            raise AssertionError('ablated J did not preserve on_key event consumption')
        connection_evidence['actual_j_refused_while_connection_ablated'] = True
        connection_evidence['context_allowed_after_refusal'] = journal_context_allowed()
        connection_evidence['viewport_unchanged_after_refusal'] = (
            before['viewport_offset'] == after['viewport_offset'])
        click_hud_journal()
        later(journal_opened_during_connection_ablation)

    def journal_opened_during_connection_ablation():
        if not journal_visible() or journal_text() != expected_text:
            raise AssertionError('HUD mouse action did not open earned Journal during ablation')
        if key_connection['restored']:
            raise AssertionError('mouse control ran after J connection was restored')
        connection_evidence['mouse_hud_opened_while_connection_ablated'] = True
        connection_evidence['journal_during_ablation'] = journal_capture(
            'journal-opened-by-hud-during-key-connection-ablation')
        click_widget(live_button('Close journal'),
                     'close-journal-during-key-connection-ablation')
        later(restore_journal_key_connection)

    def restore_journal_key_connection():
        if state.get('quest_window') is not None:
            raise AssertionError('Journal must close before restoring J connection')
        restore_key_connection()
        if not connection_evidence.get('restored_to_original_callback'):
            raise AssertionError('original on_key callback was not restored')
        if connection_evidence.get('restored_callback_object_id') != id(
                key_connection['handler']):
            raise AssertionError('restored callback object differs from original')
        install_key_event_observer(key_connection['handler'])
        install_journal_open_observer(key_connection['handler'])
        connection_evidence['release_repress_after_restoration'] = True
        send_j('j-after-key-connection-restoration')
        later(journal_opened_before_preview)

"""
between("    def capture_current_key_handler():\n",
        "    def journal_opened_before_preview():\n",
        capture_and_connection_arms)

secondary_focus_arm = """    def journal_opened_before_preview():
        if not journal_visible() or journal_text() != expected_text:
            raise AssertionError('restored J positive control did not open earned Journal')
        inventory_context_evidence['actual_j_opened_before_preview'] = True
        inventory_context_evidence['context_allowed_before_preview'] = (
            journal_context_allowed())
        if inventory_context_evidence['context_allowed_before_preview'] is not True:
            raise AssertionError('Journal context is not admitted after J restoration')
        inventory_context_evidence['journal_before_preview'] = journal_capture(
            'journal-earned-opened-after-key-connection-restoration')
        window = state['quest_window']
        body = state['quest_body']
        close_button = live_button('Close journal')
        secondary_focus_widgets.update({
            'window': window, 'body': body, 'close_button': close_button})
        secondary_focus_evidence.update({
            'context_allowed_before': journal_context_allowed(),
            'window_hwnd': top_hwnd(window),
            'window_widget_id': int(window.winfo_id()),
            'body_widget_id': int(body.winfo_id()),
            'close_button_widget_id': int(close_button.winfo_id()),
            'open_calls_before': len(journal_open_calls),
            'before': snapshot('journal-secondary-focus-before-j'),
            'journal_before': journal_capture('journal-secondary-focus-before-j'),
        })
        send_j_to_secondary('journal-secondary-focus-j-refused', window,
                            close_button)
        later(journal_secondary_focus_refused)

    def journal_secondary_focus_refused():
        window = secondary_focus_widgets['window']
        body = secondary_focus_widgets['body']
        before = secondary_focus_evidence['before']
        after = snapshot('journal-secondary-focus-after-j')
        journal_after = journal_capture('journal-secondary-focus-after-j')
        assert_fields_unchanged(before, after, stable_session_fields,
                                'secondary Journal focus J refusal')
        if not journal_visible() or state.get('quest_window') is not window:
            raise AssertionError('secondary-focus J changed Journal window identity')
        if state.get('quest_body') is not body or journal_text() != expected_text:
            raise AssertionError('secondary-focus J changed earned Journal content')
        if len(journal_open_calls) != secondary_focus_evidence['open_calls_before']:
            raise AssertionError('secondary-focus J invoked the Journal opener')
        if journal_context_allowed() is not True:
            raise AssertionError('secondary-focus J was not refused by focus guard')
        rows = [row for row in key_event_observations
                if row['action'] == 'journal-secondary-focus-j-refused']
        if len(rows) != 1:
            raise AssertionError('secondary J event did not reach on_key observer: %r' % rows)
        observed = rows[0]
        if (observed['focus_toplevel'] != 'secondary-journal'
                or observed['toplevel_hwnd'] != secondary_focus_evidence['window_hwnd']
                or observed['widget_class'] not in ('Button', 'TButton')
                or observed['result'] != 'break' or not observed['journal_visible']):
            raise AssertionError('secondary J focus evidence is incomplete: %r' % observed)
        secondary_focus_evidence.update({
            'actual_j_refused_from_secondary_focus': True,
            'context_allowed_during_refusal': True,
            'journal_after': journal_after,
            'handler_event': observed,
            'open_calls_after_refusal': len(journal_open_calls),
        })
        send_j('j-after-secondary-focus-primary-recovery')
        later(journal_secondary_primary_recovery)

    def journal_secondary_primary_recovery():
        window = secondary_focus_widgets['window']
        body = secondary_focus_widgets['body']
        if not journal_visible() or state.get('quest_window') is not window:
            raise AssertionError('primary J recovery did not reuse Journal window')
        if state.get('quest_body') is not body or journal_text() != expected_text:
            raise AssertionError('primary J recovery changed Journal content')
        if len(journal_open_calls) != secondary_focus_evidence['open_calls_before'] + 1:
            raise AssertionError('primary J recovery did not invoke opener exactly once')
        rows = [row for row in key_event_observations
                if row['action'] == 'j-after-secondary-focus-primary-recovery']
        if len(rows) != 1 or rows[0]['focus_toplevel'] != 'primary-root' \
                or rows[0]['result'] != 'break' or not rows[0]['journal_visible']:
            raise AssertionError('primary J recovery event is not verified: %r' % rows)
        secondary_focus_evidence.update({
            'primary_j_recovery_reused_same_window': True,
            'same_window_widget_id': int(window.winfo_id()),
            'same_body_widget_id': int(body.winfo_id()),
            'journal_after_primary_recovery': journal_capture(
                'journal-secondary-focus-primary-recovery'),
            'primary_recovery_handler_event': rows[0],
            'open_calls_after_primary_recovery': len(journal_open_calls),
        })
        restore_journal_open_observer()
        secondary_focus_evidence['journal_opener_observer_restored'] = \
            journal_open_observer['restored']
        click_widget(live_button('Close journal'),
                     'close-journal-after-secondary-focus-recovery')
        later(begin_inventory_context_arm)

"""
between("    def journal_opened_before_preview():\n",
        "    def begin_inventory_context_arm():\n",
        secondary_focus_arm)

sub("        stable_fields = ('dialogue_index', 'script_state', 'owner',\n"
    "                         'owner_ref1019_count', 'owner_money', 'quest_pending',\n"
    "                         'quest_roots', 'diary_roots', 'delivery_generation',\n"
    "                         'delivery_active', 'presentation_closed')\n"
    "        changed = {field: (baseline[field], refused[field])\n"
    "                   for field in stable_fields if baseline[field] != refused[field]}\n"
    "        if changed:\n"
    "            raise AssertionError('refused J changed settled session state: %r' % changed)\n",
    "        stable_fields = ('dialogue_index', 'dialogue_page_kind', 'script_state',\n"
    "                         'owner', 'owner_ref1019_count', 'owner_money',\n"
    "                         'quest_pending', 'quest_roots', 'diary_roots',\n"
    "                         'delivery_generation', 'delivery_active',\n"
    "                         'presentation_closed', 'viewport_offset')\n"
    "        assert_fields_unchanged(baseline, refused, stable_fields,\n"
    "                                'inventory-preview J refusal')\n")

sub("    def journal_opened_after_preview():\n"
    "        if not journal_visible() or journal_text() != expected_text:\n"
    "            raise AssertionError('actual J failed after same-session preview restoration')\n"
    "        inventory_context_evidence['same_session_actual_j_reopened_after_preview'] = True\n"
    "        inventory_context_evidence['journal_after_preview_restore'] = (\n"
    "            journal_capture('journal-earned-opened-after-inventory-preview-restoration'))\n"
    "        click_widget(live_button('Close journal'),\n"
    "                     'close-journal-after-inventory-preview-restoration')\n"
    "        later(start_retained_repeat)\n\n",
    "    def journal_opened_after_preview():\n"
    "        if not journal_visible() or journal_text() != expected_text:\n"
    "            raise AssertionError('actual J failed after same-session preview restoration')\n"
    "        inventory_context_evidence['same_session_actual_j_reopened_after_preview'] = True\n"
    "        inventory_context_evidence['journal_after_preview_restore'] = (\n"
    "            journal_capture('journal-earned-opened-after-inventory-preview-restoration'))\n"
    "        click_widget(live_button('Close journal'),\n"
    "                     'close-journal-after-inventory-preview-restoration')\n"
    "        later(start_hud_journal_action)\n\n"
    "    def start_hud_journal_action():\n"
    "        if journal_visible() or state.get('quest_window') is not None:\n"
    "            raise AssertionError('HUD control must start with Journal closed')\n"
    "        hud_evidence['context_allowed_before'] = journal_context_allowed()\n"
    "        if hud_evidence['context_allowed_before'] is not True:\n"
    "            raise AssertionError('HUD Journal context is not admitted')\n"
    "        hud_evidence['before'] = snapshot('before-hud-journal-action')\n"
    "        click_hud_journal()\n"
    "        later(hud_journal_opened)\n\n"
    "    def hud_journal_opened():\n"
    "        if not journal_visible() or journal_text() != expected_text:\n"
    "            raise AssertionError('actual HUD mouse action failed after context recovery')\n"
    "        hud_evidence['after'] = snapshot('hud-journal-opened')\n"
    "        hud_evidence['journal'] = journal_capture('journal-opened-by-hud-after-context-recovery')\n"
    "        hud_fields = tuple(field for field in stable_session_fields\n"
    "                           if field not in ('journal_text', 'journal_visible'))\n"
    "        assert_fields_unchanged(hud_evidence['before'], hud_evidence['after'],\n"
    "                                hud_fields, 'HUD Journal action')\n"
    "        hud_evidence['mouse_action_count'] = sum(\n"
    "            1 for row in input_events if row['kind'] == 'mouse_hud_click')\n"
    "        if hud_evidence['mouse_action_count'] != 1:\n"
    "            raise AssertionError('expected one actual HUD Journal mouse action')\n"
    "        click_widget(live_button('Close journal'),\n"
    "                     'close-journal-after-hud-context-recovery')\n"
    "        later(start_pan_action)\n\n"
    "    def start_pan_action():\n"
    "        if journal_visible() or state.get('quest_window') is not None:\n"
    "            raise AssertionError('pan control must start with Journal closed')\n"
    "        if input_play.PAN_KEYMAP.get('l') != (1, 0):\n"
    "            raise AssertionError('expected right-pan control L is unavailable')\n"
    "        pan_evidence['before'] = snapshot('before-ordinary-right-pan')\n"
    "        pan_evidence['step'] = input_play.VIEWPORT_STEP\n"
    "        send_key('ordinary-right-pan-after-hud-journal', 0x4C)\n"
    "        later(pan_action_completed)\n\n"
    "    def pan_action_completed():\n"
    "        pan_evidence['after'] = snapshot('after-ordinary-right-pan')\n"
    "        before = pan_evidence['before']\n"
    "        after = pan_evidence['after']\n"
    "        assert_fields_unchanged(before, after, stable_session_fields,\n"
    "                                'ordinary right pan')\n"
    "        if before['viewport_offset'] == after['viewport_offset']:\n"
    "            raise AssertionError('ordinary L pan did not move viewport')\n"
    "        pan_evidence['direction'] = 'right'\n"
    "        pan_evidence['viewport_changed'] = True\n"
    "        pan_evidence['game_clock_before'] = before['game_clock_public_words']\n"
    "        pan_evidence['game_clock_after'] = after['game_clock_public_words']\n"
    "        later(start_retained_repeat)\n\n")

sub("        snapshot('initial-page')\n        choose(0x3551, second_page)\n\n",
    "        active_dialogue_evidence['before'] = snapshot('initial-page')\n"
    "        active_dialogue_evidence['page_identity_before'] = id(state['dialogue_page'])\n"
    "        active_dialogue_evidence['context_allowed_before'] = journal_context_allowed()\n"
    "        if active_dialogue_evidence['context_allowed_before'] is not False:\n"
    "            raise AssertionError('active-dialogue Journal context should be refused')\n"
    "        send_j('active-dialogue-j-refused')\n"
    "        later(active_dialogue_j_refused)\n\n"
    "    def active_dialogue_j_refused():\n"
    "        after = snapshot('active-dialogue-j-refused')\n"
    "        before = active_dialogue_evidence['before']\n"
    "        assert_fields_unchanged(before, after,\n"
    "                                stable_session_fields + ('viewport_offset',),\n"
    "                                'active-dialogue J refusal')\n"
    "        if id(state.get('dialogue_page')) != active_dialogue_evidence['page_identity_before']:\n"
    "            raise AssertionError('active-dialogue J replaced the dialogue page')\n"
    "        if journal_visible() or state.get('quest_window') is not None:\n"
    "            raise AssertionError('active-dialogue J opened the Journal')\n"
    "        if journal_context_allowed() is not False:\n"
    "            raise AssertionError('active-dialogue refusal did not retain live guard')\n"
    "        rows = [row for row in key_event_observations\n"
    "                if row['action'] == 'active-dialogue-j-refused']\n"
    "        if len(rows) != 1 or rows[0]['result'] != 'break' \\\n"
    "                or rows[0]['focus_toplevel'] != 'primary-root' \\\n"
    "                or rows[0]['journal_visible']:\n"
    "            raise AssertionError('active-dialogue J event was not observed/refused: %r' % rows)\n"
    "        active_dialogue_evidence.update({\n"
    "            'after': after, 'actual_j_refused': True,\n"
    "            'context_allowed_after': False, 'handler_event': rows[0],\n"
    "            'dialogue_page_identity_preserved': True,\n"
    "            'viewport_unchanged': before['viewport_offset'] == after['viewport_offset'],\n"
    "        })\n"
    "        choose(0x3551, second_page)\n\n")

sub("    def retained_repeat_page():\n"
    "        page = state['dialogue_page']\n"
    "        assert page['keys'] == [0x3203, 0x321A], page\n"
    "        assert page['lines'] == ['Не задерживайся здесь. ', 'Да, учитель...'], page\n"
    "        assert state['dialogue_admission'] == 'retained_repeat', state\n"
    "        assert not page['state_writes'] and not page['item_commands'], page\n"
    "        assert not page['deferred_commands'] and not page['close_requested'], page\n"
    "        owner = state['current_person_owner'].current_owner\n"
    "        assert owner.count_reference(1019) == 1 and owner.money == 1000, owner\n"
    "        assert state['current_quests'].notification_count == 0\n"
    "        snapshot('retained-repeat-page')\n"
    "        click_widget(live_button('Quit viewer'), 'visible-quit')\n",
    "    def retained_repeat_page():\n"
    "        page = state['dialogue_page']\n"
    "        assert page['keys'] == [0x3203, 0x321A], page\n"
    "        assert page['lines'] == ['Не задерживайся здесь. ', 'Да, учитель...'], page\n"
    "        assert state['dialogue_admission'] == 'retained_repeat', state\n"
    "        assert not page['state_writes'] and not page['item_commands'], page\n"
    "        assert not page['deferred_commands'] and not page['close_requested'], page\n"
    "        owner = state['current_person_owner'].current_owner\n"
    "        assert owner.count_reference(1019) == 1 and owner.money == 1000, owner\n"
    "        assert state['current_quests'].notification_count == 0\n"
    "        snapshot('retained-repeat-page')\n"
    "        restore_journal_open_observer()\n"
    "        restore_key_event_observer()\n"
    "        if not key_event_observer['restored']:\n"
    "            raise AssertionError('event observer was not restored before visible Quit')\n"
    "        click_widget(live_button('Quit viewer'), 'visible-quit')\n")

sub("    def timeout():\n"
    "        raise RuntimeError('Iteration1196 inventory context refusal route timed out')\n\n"
    "    root.after(800, lambda: guarded(begin))\n",
    "    def timeout():\n"
    "        raise RuntimeError('Iteration1197 joined Journal matrix timed out')\n\n"
    "    original_key_candidates = [\n"
    "        func for widget, func, _add in captured_key_bindings\n"
    "        if widget is root and getattr(func, '__name__', '') == 'on_key']\n"
    "    if len(original_key_candidates) != 1:\n"
    "        raise AssertionError('expected one original root on_key callback before route')\n"
    "    original_binding_script = str(root.tk.call('bind', 'all', '<Key>'))\n"
    "    key_event_observer['original_binding_script_sha256'] = hashlib.sha256(\n"
    "        original_binding_script.encode('utf-8')).hexdigest()\n"
    "    install_key_event_observer(original_key_candidates[0])\n"
    "    root.after(800, lambda: guarded(begin))\n")

sub("        try:\n            restore_key_connection()\n        except Exception as error:\n            errors.append('key connection restore: %r' % (error,))\n",
    "        try:\n            restore_key_connection()\n        except Exception as error:\n            errors.append('key connection restore: %r' % (error,))\n"
    "        try:\n            restore_journal_open_observer()\n        except Exception as error:\n            errors.append('Journal opener observer restore: %r' % (error,))\n"
    "        try:\n            restore_key_event_observer()\n        except Exception as error:\n            errors.append('key event observer restore: %r' % (error,))\n")
sub("        'keyboard_connection_ablation': connection_evidence,\n"
    "        'inventory_context_refusal': inventory_context_evidence,\n",
    "        'keyboard_connection_ablation': connection_evidence,\n"
    "        'inventory_context_refusal': inventory_context_evidence,\n"
    "        'active_dialogue_j_refusal': active_dialogue_evidence,\n"
    "        'secondary_focus_j_refusal': secondary_focus_evidence,\n"
    "        'hud_journal_action': hud_evidence,\n"
    "        'ordinary_pan': pan_evidence,\n"
    "        'key_event_observations': key_event_observations,\n"
    "        'journal_open_calls': journal_open_calls,\n"
    "        'key_event_observer': {\n"
    "            'original_handler_id': (None if key_event_observer['original'] is None\n"
    "                                    else id(key_event_observer['original'])),\n"
    "            'wrapper_handler_id': (None if key_event_observer['wrapper'] is None\n"
    "                                   else id(key_event_observer['wrapper'])),\n"
    "            'restored_before_exit': key_event_observer['restored'],\n"
    "            'original_binding_script_sha256':\n"
    "                key_event_observer['original_binding_script_sha256'],\n"
    "        },\n"
    "        'journal_open_observer': {\n"
    "            'original_id': journal_open_observer['original_id'],\n"
    "            'wrapper_id': journal_open_observer['wrapper_id'],\n"
    "            'restored': journal_open_observer['restored'],\n"
    "        },\n")
sub("        'schema': 1, 'iteration': 1196, 'cycle': 'RE-C052 r2/G6',\n",
    "        'schema': 1, 'iteration': 1197, 'cycle': 'RE-C052 r3/G6',\n")
sub("        active_route = 'attempt3-journal-context-producer-scale%d' % active_scale\n",
    "        active_route = 'joined-journal-scale%d' % active_scale\n")
sub("    assert run['cursor_restored'] and run['foreground_restored'], (route, run)\n",
    "    assert run['cursor_restored'] and run['foreground_restored'], (route, run)\n"
    "    assert run['key_event_observer']['restored_before_exit'] is True, (route, run)\n"
    "    assert run['journal_open_observer']['restored'] is True, (route, run)\n")

sub("    context = run['inventory_context_refusal']\n",
    "    active_dialogue = run['active_dialogue_j_refusal']\n"
    "    assert active_dialogue['actual_j_refused'] is True, (route, active_dialogue)\n"
    "    assert active_dialogue['context_allowed_before'] is False, (route, active_dialogue)\n"
    "    assert active_dialogue['context_allowed_after'] is False, (route, active_dialogue)\n"
    "    assert active_dialogue['dialogue_page_identity_preserved'] is True, (route, active_dialogue)\n"
    "    assert active_dialogue['viewport_unchanged'] is True, (route, active_dialogue)\n"
    "    connection = run['keyboard_connection_ablation']\n"
    "    assert connection['context_allowed_before_ablation'] is True, (route, connection)\n"
    "    assert connection['actual_j_refused_while_connection_ablated'] is True, (route, connection)\n"
    "    assert connection['context_allowed_after_refusal'] is True, (route, connection)\n"
    "    assert connection['mouse_hud_opened_while_connection_ablated'] is True, (route, connection)\n"
    "    assert connection['restored_to_original_callback'] is True, (route, connection)\n"
    "    assert connection['restored_callback_object_id'] == connection['original_callback_object_id'], (route, connection)\n"
    "    assert connection['release_repress_after_restoration'] is True, (route, connection)\n"
    "    secondary = run['secondary_focus_j_refusal']\n"
    "    assert secondary['actual_j_refused_from_secondary_focus'] is True, (route, secondary)\n"
    "    assert secondary['primary_j_recovery_reused_same_window'] is True, (route, secondary)\n"
    "    assert secondary['open_calls_after_refusal'] == secondary['open_calls_before'], (route, secondary)\n"
    "    assert secondary['open_calls_after_primary_recovery'] == secondary['open_calls_before'] + 1, (route, secondary)\n"
    "    assert run['hud_journal_action']['mouse_action_count'] == 1, (route, run['hud_journal_action'])\n"
    "    assert run['ordinary_pan']['viewport_changed'] is True, (route, run['ordinary_pan'])\n"
    "    assert run['ordinary_pan']['direction'] == 'right', (route, run['ordinary_pan'])\n"
    "    context = run['inventory_context_refusal']\n")
sub("    key_events = [(event['action'], event['vk'], event['down_up_count'])\n"
    "                  for event in run['input_events']\n"
    "                  if event['kind'] == 'keyboard_sendinput']\n"
    "    assert key_events == [\n"
    "        ('j-before-inventory-preview-context', 0x4A, 2),\n"
    "        ('open-inventory-preview-live-context', 0x56, 2),\n"
    "        ('inventory-preview-context-j-refused', 0x4A, 2),\n"
    "        ('close-inventory-preview-live-context', 0x56, 2),\n"
    "        ('j-after-inventory-preview-context-restore', 0x4A, 2)], run\n"
    "    mouse_actions = [event['action'] for event in run['input_events']\n"
    "                     if event['kind'] == 'mouse_hud_click']\n"
    "    assert mouse_actions == [], run\n",
    "    key_events = [(event['action'], event['vk'], event['down_up_count'])\n"
    "                  for event in run['input_events']\n"
    "                  if event['kind'] == 'keyboard_sendinput']\n"
    "    assert key_events == [\n"
    "        ('active-dialogue-j-refused', 0x4A, 2),\n"
    "        ('journal-key-connection-ablation', 0x4A, 2),\n"
    "        ('j-after-key-connection-restoration', 0x4A, 2),\n"
    "        ('journal-secondary-focus-j-refused', 0x4A, 2),\n"
    "        ('j-after-secondary-focus-primary-recovery', 0x4A, 2),\n"
    "        ('open-inventory-preview-live-context', 0x56, 2),\n"
    "        ('inventory-preview-context-j-refused', 0x4A, 2),\n"
    "        ('close-inventory-preview-live-context', 0x56, 2),\n"
    "        ('j-after-inventory-preview-context-restore', 0x4A, 2),\n"
    "        ('ordinary-right-pan-after-hud-journal', 0x4C, 2)], run\n"
    "    mouse_actions = [event['action'] for event in run['input_events']\n"
    "                     if event['kind'] == 'mouse_hud_click']\n"
    "    assert mouse_actions == ['open-journal'], run\n"
    "    assert [row['action'] for row in run['journal_open_calls']] == [\n"
    "        'j-after-key-connection-restoration',\n"
    "        'j-after-secondary-focus-primary-recovery'], run['journal_open_calls']\n"
    "    assert run['keyboard_connection_ablation']['only_open_quest_journal_closure_replaced'] is True, run\n"
    "    assert run['keyboard_connection_ablation']['reused_exact_on_key_code_object'] is True, run\n"
    "    assert run['secondary_focus_j_refusal']['journal_opener_observer_restored'] is True, run\n")

sub("    'iteration': 1196,\n    'cycle': 'RE-C052 r2/G6',\n",
    "    'iteration': 1197,\n    'cycle': 'RE-C052 r3/G6',\n")
sub("    'attempt': 3,\n", "    'attempt': 1,\n")
sub("    'scope': ('PORT_ONLY real-Tk Journal consumer after the calculated '\n"
    "              '31B4 -> 52/3AAD -> 3B2F/3583 route; actual J positive control, '\n"
    "              'ordinary inventory-preview live-context refusal, and same-session '\n"
    "              'recovery at fitted scales 1/2; no dispatcher substitution or native '\n"
    "              'world execution.'),\n",
    "    'scope': ('PORT_ONLY real-Tk joined Journal consumer at fitted scales 1/2; '\n"
    "              'earned dated diary, actual active-dialogue and secondary-focus J '\n"
    "              'refusals, temporary keyboard-connection ablation with working HUD '\n"
    "              'mouse action, original callback restoration, preview-context refusal '\n"
    "              'and recovery, ordinary HUD action, viewport-only pan, retained '\n"
    "              'dialogue continuation and visible Quit; no native world execution.'),\n")
sub("    'prior_attempts': [{\n", "    'historical_failures': [{\n")
sub("    'base_harness': 'runs/iteration1196-c052-journal-context/attempt2_viewer_verify.py',\n",
    "    'base_harness': 'runs/iteration1196-c052-journal-context/attempt3_viewer_verify.py',\n")
sub("manifest_path = OUT / 'attempt3-manifest.json'\n",
    "manifest_path = OUT / 'manifest.json'\n")
sub("        'same_session_context_restore_and_j_reopen': True,\n"
    "        'both_scales': True,\n",
    "        'same_session_context_restore_and_j_reopen': True,\n"
    "        'active_dialogue_j_refusal_and_nonmutation': True,\n"
    "        'secondary_focus_j_refusal_and_primary_reuse': True,\n"
    "        'key_connection_ablation_mouse_independence_and_restore': True,\n"
    "        'actual_hud_journal_action': True,\n"
    "        'ordinary_right_pan_changes_only_viewport': True,\n"
    "        'game_clock_samples_separate_from_mutation_checks': True,\n"
    "        'both_scales': True,\n")
sub("    'harness_sha256': sha256(Path(__file__)),\n",
    "    'harness_sha256': sha256(Path(__file__)),\n"
    "    'prior_milestones': [\n"
    "        {'iteration': 1194,\n"
    "         'manifest': 'runs/iteration1194-c052-composed-journal/manifest.json',\n"
    "         'manifest_sha256': sha256(ROOT / 'runs' / 'iteration1194-c052-composed-journal' / 'manifest.json'),\n"
    "         'harness': 'runs/iteration1194-c052-composed-journal/viewer_verify.py',\n"
    "         'harness_sha256': sha256(ROOT / 'runs' / 'iteration1194-c052-composed-journal' / 'viewer_verify.py')},\n"
    "        {'iteration': 1195,\n"
    "         'manifest': 'runs/iteration1195-c052-journal-connection/manifest.json',\n"
    "         'manifest_sha256': sha256(ROOT / 'runs' / 'iteration1195-c052-journal-connection' / 'manifest.json'),\n"
    "         'harness': 'runs/iteration1195-c052-journal-connection/viewer_verify.py',\n"
    "         'harness_sha256': sha256(ROOT / 'runs' / 'iteration1195-c052-journal-connection' / 'viewer_verify.py')},\n"
    "        {'iteration': 1196,\n"
    "         'manifest': 'runs/iteration1196-c052-journal-context/attempt3-manifest.json',\n"
    "         'manifest_sha256': sha256(ROOT / 'runs' / 'iteration1196-c052-journal-context' / 'attempt3-manifest.json'),\n"
    "         'harness': 'runs/iteration1196-c052-journal-context/attempt3_viewer_verify.py',\n"
    "         'harness_sha256': sha256(BASE)},\n"
    "    ],\n")
sub("    'base_harness_sha256': sha256(BASE),\n",
    "    'base_harness_sha256': sha256(BASE),\n"
    "    'production_pins_match_iterations_1194_1195': True,\n")
sub("manifest_path = OUT / 'manifest.json'\n",
    "manifest_path = OUT / 'manifest.json'\n")
sub("'manifest': manifest_path.relative_to(ROOT).as_posix(),\n",
    "'manifest': manifest_path.relative_to(ROOT).as_posix(),\n")
sub("        connection_evidence['journal_during_ablation'] = journal_capture(\n"
    "            'journal-opened-by-hud-during-key-connection-ablation')\n",
    "        connection_evidence['journal_during_ablation'] = journal_capture(\n"
    "            'journal-opened-by-hud-during-key-connection-ablation')\n"
    "        connection_evidence['mouse_hud_click_count'] = sum(\n"
    "            1 for row in input_events if row['kind'] == 'mouse_hud_click')\n")
sub("        hud_evidence['before'] = snapshot('before-hud-journal-action')\n"
    "        click_hud_journal()\n",
    "        hud_evidence['before'] = snapshot('before-hud-journal-action')\n"
    "        hud_evidence['mouse_action_count_before'] = sum(\n"
    "            1 for row in input_events if row['kind'] == 'mouse_hud_click')\n"
    "        click_hud_journal()\n")
sub("        hud_evidence['mouse_action_count'] = sum(\n"
    "            1 for row in input_events if row['kind'] == 'mouse_hud_click')\n",
    "        hud_evidence['mouse_action_count'] = (\n"
    "            sum(1 for row in input_events if row['kind'] == 'mouse_hud_click')\n"
    "            - hud_evidence['mouse_action_count_before'])\n")
sub("        pan_evidence['game_clock_after'] = after['game_clock_public_words']\n",
    "        pan_evidence['game_clock_after'] = after['game_clock_public_words']\n"
    "        pan_evidence['game_clock_last_tick_before'] = before['game_clock_last_tick']\n"
    "        pan_evidence['game_clock_last_tick_after'] = after['game_clock_last_tick']\n"
    "        pan_evidence['game_clock_advanced_observed'] = (\n"
    "            before['game_clock_public_words'] != after['game_clock_public_words']\n"
    "            or before['game_clock_last_tick'] != after['game_clock_last_tick'])\n")
sub("    assert connection['mouse_hud_opened_while_connection_ablated'] is True, (route, connection)\n",
    "    assert connection['mouse_hud_opened_while_connection_ablated'] is True, (route, connection)\n"
    "    assert connection['mouse_hud_click_count'] == 1, (route, connection)\n"
    "    assert connection['journal_during_ablation']['text'] == expected_text, (route, connection)\n"
    "    assert connection['viewport_unchanged_after_refusal'] is True, (route, connection)\n")
sub("    assert mouse_actions == ['open-journal'], run\n",
    "    assert mouse_actions == ['open-journal', 'open-journal'], run\n")
sub("    context = run['inventory_context_refusal']\n"
    "    assert context['actual_j_opened_before_preview'] is True, (route, context)\n",
    "    context = run['inventory_context_refusal']\n"
    "    context_key_events = [row for row in run['key_event_observations']\n"
    "                          if row['action'] in (\n"
    "                              'inventory-preview-context-j-refused',\n"
    "                              'j-after-inventory-preview-context-restore')]\n"
    "    assert len(context_key_events) == 2, (route, context_key_events)\n"
    "    assert context_key_events[0]['result'] == 'break' and not context_key_events[0]['journal_visible'], (route, context_key_events)\n"
    "    assert context_key_events[1]['result'] == 'break' and context_key_events[1]['journal_visible'], (route, context_key_events)\n"
    "    assert all(row['focus_toplevel'] == 'primary-root' for row in context_key_events), (route, context_key_events)\n"
    "    assert context['actual_j_opened_before_preview'] is True, (route, context)\n")
sub("    'builder_sha256': sha256(OUT / 'build_harness_attempt3.py'),\n",
    "    'builder_sha256': sha256(OUT / 'build_harness.py'),\n")
sub("run_started_utc = datetime.now(timezone.utc).isoformat()\n\n"
    "restore_user32 = ctypes.WinDLL('user32', use_last_error=True)\n",
    "run_started_utc = datetime.now(timezone.utc).isoformat()\n\n"
    "run_guard = OUT / 'viewer-run-started.json'\n"
    "if run_guard.exists():\n"
    "    raise RuntimeError('refusing rerun; preserve the existing route artifacts')\n"
    "run_guard.write_text(json.dumps({\n"
    "    'iteration': 1197, 'cycle': 'RE-C052 r3/G6',\n"
    "    'started_utc': run_started_utc,\n"
    "    'harness': Path(__file__).resolve().relative_to(ROOT).as_posix(),\n"
    "}, ensure_ascii=False, indent=2), encoding='utf-8')\n\n"
    "restore_user32 = ctypes.WinDLL('user32', use_last_error=True)\n")
sub("        if state.get('quest_body') is not body or journal_text() != expected_text:\n"
    "            raise AssertionError('secondary-focus J changed earned Journal content')\n",
    "        if state.get('quest_body') is not body or journal_text() != expected_text:\n"
    "            raise AssertionError('secondary-focus J changed earned Journal content')\n"
    "        if before['viewport_offset'] != after['viewport_offset']:\n"
    "            raise AssertionError('secondary-focus J changed viewport offset')\n"
    "        secondary_focus_evidence['viewport_unchanged'] = True\n")
sub("        assert_fields_unchanged(hud_evidence['before'], hud_evidence['after'],\n"
    "                                hud_fields, 'HUD Journal action')\n",
    "        assert_fields_unchanged(hud_evidence['before'], hud_evidence['after'],\n"
    "                                hud_fields, 'HUD Journal action')\n"
    "        if (hud_evidence['before']['viewport_offset']\n"
    "                != hud_evidence['after']['viewport_offset']):\n"
    "            raise AssertionError('HUD Journal action changed viewport offset')\n"
    "        hud_evidence['viewport_unchanged'] = True\n")
sub("    assert secondary['primary_j_recovery_reused_same_window'] is True, (route, secondary)\n",
    "    assert secondary['primary_j_recovery_reused_same_window'] is True, (route, secondary)\n"
    "    assert secondary['viewport_unchanged'] is True, (route, secondary)\n")
sub("    assert run['hud_journal_action']['mouse_action_count'] == 1, (route, run['hud_journal_action'])\n",
    "    assert run['hud_journal_action']['mouse_action_count'] == 1, (route, run['hud_journal_action'])\n"
    "    assert run['hud_journal_action']['viewport_unchanged'] is True, (route, run['hud_journal_action'])\n")

compile(source, str(TARGET), 'exec')
TARGET.write_text(source, encoding='utf-8')
metadata = {
    'schema': 1,
    'iteration': 1197,
    'cycle': 'RE-C052 r3/G6',
    'base_harness': BASE.relative_to(ROOT).as_posix(),
    'base_harness_sha256': actual_base_hash,
    'generated_harness': TARGET.relative_to(ROOT).as_posix(),
    'generated_harness_sha256': sha256(TARGET),
    'production_source_hashes': current_pins,
    'prior_source_manifests': [path.relative_to(ROOT).as_posix()
                               for path in prior_source_manifests],
    'status': 'compiled; not yet executed',
}
(OUT / 'harness-build.json').write_text(
    json.dumps(metadata, ensure_ascii=False, indent=2), encoding='utf-8')
print(json.dumps(metadata, ensure_ascii=False, indent=2))
