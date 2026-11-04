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
    if not isinstance(owner, dict):
        # A well-formed JSON array/string/number is not an owner record; it used
        # to raise AttributeError from `.get` instead of refusing by name.
        state['owner_error'] = ('owner record is not a JSON object (%s)'
                                % type(owner).__name__)
        return state
    state['owner'] = owner.get('session_id')
    state['owner_status'] = owner.get('status')
    state['owner_environment'] = owner.get('environment')
    return state


def require_control_ready(state, environment=None, session=None):
    """Raise `ControlRefused` unless the records permit input.

    `environment` and `session`, when supplied, pin WHICH owner is acceptable:
    a run that expects the OMP environment or a specific session refuses when
    the record names another one, instead of accepting any active owner.
    """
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
    if environment is not None and state.get('owner_environment') != environment:
        raise ControlRefused(
            'owner environment is %r, expected %r: refusing input'
            % (state.get('owner_environment'), environment))
    if session is not None and state.get('owner') != session:
        raise ControlRefused('owner session is %r, expected %r: refusing input'
                             % (state.get('owner'), session))
    return True
