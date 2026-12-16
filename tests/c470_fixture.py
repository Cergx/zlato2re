"""Deterministic retained-fixture guards for checkpoint test artifacts.

Two retained checkpoints under runs/ are produced by Tk producer
tests (which delete before re-saving clean-slate checks):

- runs/iteration2616-c470/closed-save.journey (schema32; producer:
  tests/c469_resume_child.py via test_c470_resume)
- runs/iteration2605-c463/earned.journey (schema28; producer:
  tests/test_c463_l33_persistence.py)

Consumers must never depend on producer ordering, suite leftovers,
or desktop idleness. The canonical bytes are checked in under
tests/fixtures/ with recorded sha256; ensure_* validates the runs/
copy semantically (codec/schema) and, only when it is missing or
invalid, installs the fixture bytes and re-validates the hash.
Regeneration through the Tk producer happens only in the producer
tests themselves, never in consumer setup.
"""
import hashlib
import json
import os
import re
import shutil
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for path in (ROOT, os.path.join(ROOT, 'replay')):
    if path not in sys.path:
        sys.path.insert(0, path)

import placed_checkpoint

FIXTURES = os.path.join(ROOT, 'tests', 'fixtures')

ITER_DIR = os.path.join(ROOT, 'runs', 'iteration2616-c470')
SAVED = os.path.join(ITER_DIR, 'closed-save.journey')
CLOSED_FIXTURE = os.path.join(FIXTURES, 'closed-save.journey')
CLOSED_SHA256 = '4bf98d2a0fee040448ac691cf8759ee7abc42aa1cdea5560684c5260762f46cc'

EARNED = os.path.join(ROOT, 'runs', 'iteration2605-c463',
                      'earned.journey')
EARNED_FIXTURE = os.path.join(FIXTURES, 'earned-c463.journey')
EARNED_SHA256 = ('7f9a88ec26e7fc14644dab7ab29c0e35c2422109b7b9655e'
                 '9bd4da4dc061cb6e')


def operator_idle_s() -> float:
    """Seconds since last physical input (the Tk-child idle gate)."""
    import ctypes
    from automation.input_gate import last_input_tick
    return ((int(ctypes.WinDLL('kernel32').GetTickCount())
             - int(last_input_tick())) & 0xFFFFFFFF) / 1000.0


def idle_bypassed() -> bool:
    """Explicit operator opt-in for attended real-Tk test runs.

    The idle gate itself is unchanged for live/real work: Tk child
    tests refuse under recent physical input unless the operator
    deliberately sets ZLATO2RE_TK_IDLE_BYPASS=1 for the test run.
    """
    return os.environ.get('ZLATO2RE_TK_IDLE_BYPASS') == '1'


def skip_unless_operator_away(case) -> None:
    """Skip a Tk-child producer test while the operator is active.

    Mirrors tests/test_tk_journey_panel.py: the child hard-refuses
    under the same gate, so an attended run without the explicit
    bypass env must skip, not fail. Unattended runs (idle >= 120 s)
    and explicit-bypass runs execute the producer for real.
    """
    if idle_bypassed():
        return
    idle = operator_idle_s()
    if idle < 120.0:
        case.skipTest('operator-away idle gate refused: idle %.1fs'
                      % idle)


def skip_if_child_skipped(case, output: str) -> None:
    """Propagate a child unittest module's skips to this wrapper.

    A gated child that skipped (operator gate) exits 0 with
    ``OK (skipped=N)``; accepting that as acceptance would record a
    green manifest for checks that never ran. Skip instead.
    """
    match = re.search(r'skipped=(\d+)', output)
    if match and int(match.group(1)) > 0:
        case.skipTest('child test skipped (%s): operator gate or '
                      'environment precondition not met' % match.group(0))


def _sha256(path: str) -> str:
    with open(path, 'rb') as stream:
        return hashlib.sha256(stream.read()).hexdigest()


def _closed_valid() -> bool:
    try:
        with open(SAVED, 'rb') as stream:
            payload = stream.read()
    except OSError:
        return False
    try:
        block = placed_checkpoint.read_p344_closed_identity(payload)
    except Exception:
        return False
    return (block is not None
            and block['identity']['target'] == [110, 85]
            and block['entry_point']['name'] == 'L3_2_e_L3_1'
            and block['walker'] == {'x': 1254, 'y': 823, 'step': 12})


def _install(fixture: str, sha256: str, dest: str) -> None:
    if _sha256(fixture) != sha256:
        raise AssertionError('fixture bytes drifted from recorded '
                             'sha256: %s' % fixture)
    os.makedirs(os.path.dirname(dest), exist_ok=True)
    tmp = dest + '.fixture-tmp'
    shutil.copyfile(fixture, tmp)
    os.replace(tmp, dest)
    if _sha256(dest) != sha256:
        raise AssertionError('installed fixture hash mismatch: %s'
                             % dest)


def ensure_closed_save() -> str:
    """Return the retained schema32 checkpoint, installing the
    checked-in fixture bytes only when the runs/ copy is missing
    or fails codec validation."""
    if not _closed_valid():
        _install(CLOSED_FIXTURE, CLOSED_SHA256, SAVED)
        if not _closed_valid():
            raise AssertionError('closed-save fixture failed codec '
                                 'validation after install')
    return SAVED


def _earned_valid() -> bool:
    # Semantic validation through the real codec (not just the
    # schema field): document shape via _l33_p333_document plus the
    # exact profile/committed/walker/identity the c463 consumers
    # assert after resume.
    try:
        with open(EARNED, 'rb') as stream:
            payload = stream.read()
        doc = placed_checkpoint._l33_p333_document(payload)
    except Exception:
        return False
    if doc is None:
        return False
    identity = doc.get('identity') or {}
    entry = identity.get('entry_point') or {}
    _w = doc.get('walker') or {}
    return (doc.get('schema') == placed_checkpoint.L33_P333_SCHEMA
            and doc.get('profile') == placed_checkpoint.L33_P333_PROFILE
            and doc.get('committed')
            == placed_checkpoint.L33_P333_COMMITTED
            and _w.get('step') == 12
            and placed_checkpoint._walker_in_goal(
                (_w.get('x', -1), _w.get('y', -1)), 'l3_3', [173, 152],
                ((placed_checkpoint.L33_P333_WALKER['x'],
                  placed_checkpoint.L33_P333_WALKER['y']), (2010, 1318)))
            and doc.get('boundary') == 'closed'
            and identity.get('level') == 'l3_3'
            and identity.get('target') == [173, 152]
            and entry.get('name') == 'L3_3_e_L3_1')


def ensure_earned_save() -> str:
    """Return the retained schema28 earned checkpoint, installing
    the checked-in fixture bytes only when missing/invalid."""
    if not _earned_valid():
        _install(EARNED_FIXTURE, EARNED_SHA256, EARNED)
        if not _earned_valid():
            raise AssertionError('earned fixture failed validation '
                                 'after install')
    return EARNED
