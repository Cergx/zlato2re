"""The project's control-state boundary: STOP, owner and environment.

The C150 reviews kept finding the same shape of defect — safety checks written
inside one run's harness and never reusable, so the next harness grew a slightly
different copy. This module is the single reader and the single refuser for the
operator's control records, next to `automation/input_gate` for the window check.

Rules (fail closed):

* a `STOP` marker refuses, always;
* an owner record that is missing or unreadable refuses, because an unknown
  owner is not the same as no owner;
* an owner record whose `status` is not `active` refuses;
* a readable, active owner admits.
"""
from __future__ import annotations

import json
from pathlib import Path

CONTROL_DIR = Path('runs') / 'opencode-control'
ACTIVE = 'active'


class ControlRefused(RuntimeError):
    """The operator's control records do not permit input."""


def control_dir(root=None):
    root = Path(root) if root is not None else Path(__file__).resolve().parents[1]
    return root / CONTROL_DIR


def read_control_state(root=None):
    """The control records as a plain dict; never raises for a missing file."""
    base = control_dir(root)
    stop = base / 'STOP'
    owner_path = base / 'owner.json'
    state = {'root': str(base), 'stop_marker': stop.exists(),
             'owner_file': str(owner_path), 'owner_file_present': owner_path.exists(),
             'owner': None, 'owner_status': None, 'owner_environment': None,
             'owner_error': None}
    if not owner_path.exists():
        return state
    try:
        owner = json.loads(owner_path.read_text(encoding='utf-8'))
    except Exception as exc:                       # noqa: BLE001
        state['owner_error'] = str(exc)
        return state
    state['owner'] = owner.get('session_id')
    state['owner_status'] = owner.get('status')
    state['owner_environment'] = owner.get('environment')
    return state


def require_control_ready(state):
    """Raise `ControlRefused` unless the records permit input."""
    if state.get('stop_marker'):
        raise ControlRefused('STOP marker present: no input is permitted')
    if not state.get('owner_file_present'):
        raise ControlRefused('owner record is missing: refusing input')
    if state.get('owner_error'):
        raise ControlRefused('owner record is unreadable (%s): refusing input'
                             % state['owner_error'])
    if state.get('owner_status') != ACTIVE:
        raise ControlRefused('owner status is %r, expected %r: refusing input'
                             % (state.get('owner_status'), ACTIVE))
    return True
