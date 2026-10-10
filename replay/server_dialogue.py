"""Read-only inspector for the proven Server dialogue reply-gate state.

Presents RECORDED runtime snapshots (staged plain-memory reads from the
637-643 run manifests), never a simulation. The gate logic mirrors the
statically decoded D_Answer body at Server.dll 0x1403FC9C, evaluated
against recorded counter values only.
"""
import json
from pathlib import Path
from typing import NamedTuple

# Proven static addresses (iterations 639-641, section-mapped + Capstone).
D_ANSWER_SITE = 0x1403FC9C
ENQUEUE_CALLEE = 0x14043CF8
DIALOG_OBJECT_GLOBAL = 0x14088DE8
QUEUE_HEAD_OFFSET = 0x2CC
COUNTER_BASE = 0x14089744
ARG_SLOT_BASE = 0x14089740
ANSWER_SLOT_BASE = 0x14089748
ENTRY_STRIDE_DWORDS = 2

# Writer sites for the counter array (iteration 641 census).
COUNTER_WRITES_TWO = (0x14039074,)
COUNTER_WRITES_THREE = (0x14039218, 0x14039258)


class ArrayWindow(NamedTuple):
    tag: str
    utc: str
    dialog_object: str | None
    queue_head: str | None
    counter_window: tuple[str, ...]
    zero_slots: tuple[int, ...]


class GateEvaluation(NamedTuple):
    entry_slot: int
    counter_value: str
    would_enqueue: bool
    reason: str


def load_staged_windows(manifest_path):
    """Load recorded counter-array windows from a run manifest."""
    manifest = json.loads(Path(manifest_path).read_text(encoding='utf-8'))
    windows = []
    for snap in manifest.get('server_state_snapshots', []):
        if 'counter_window' not in snap:
            continue
        windows.append(ArrayWindow(
            tag=snap.get('tag', ''),
            utc=snap.get('utc', ''),
            dialog_object=snap.get('dialog_object'),
            queue_head=snap.get('queue_head'),
            counter_window=tuple(snap['counter_window']),
            zero_slots=tuple(snap.get('zero_slots', ())),
        ))
    return tuple(windows)


def evaluate_gate(window, entry_slot=0):
    """Evaluate the D_Answer zero-gate against a RECORDED counter value.

    Mirrors the decoded body: eax=[counter slot]; if eax==0 the enqueue
    path (push [arg slot]; call ENQUEUE_CALLEE) is taken, else skipped.
    """
    value = window.counter_window[entry_slot]
    enqueues = int(value, 16) == 0
    return GateEvaluation(
        entry_slot=entry_slot,
        counter_value=value,
        would_enqueue=enqueues,
        reason=('slot reads 0: D_Answer would push [0x14089740] and call 0x14043CF8'
                if enqueues else
                f'slot reads {value}: D_Answer skips the enqueue by design'),
    )


def active_slots_steady(windows):
    """True when every even (state) slot is identical across all stages."""
    if not windows:
        return False
    first = windows[0].counter_window
    return all(w.counter_window == first for w in windows[1:])
