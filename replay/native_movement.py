"""Read-only native movement contract from recorded open-world runs.

Each behavior below was observed natively in slot1 (RL_5) and is pinned
to the run manifest that proves it. This module presents the recorded
values only; it simulates no movement.
"""
import json
from pathlib import Path
from typing import NamedTuple


class MovementObservation(NamedTuple):
    run_id: str
    manifest: str
    behavior: str
    detail: str


OBSERVATIONS = (
    MovementObservation(
        'iteration671-slot1move',
        'runs/iteration671-slot1move/runtime-observation.json',
        'click-to-move displaces the party and pans the camera',
        'one ground click at client (512,300): full-frame diff 22.99/22.65; '
        'trio left the spawn cluster; palm framing shifted'),
    MovementObservation(
        'iteration672-redirect',
        'runs/iteration672-redirect/runtime-observation.json',
        'repeated clicks displace again',
        'click 2 SE after click 1 NW: party spread north, camera fixed; '
        'click-to-point direction mapping unresolved in that run'),
    MovementObservation(
        'iteration673-selectmove',
        'runs/iteration673-selectmove/runtime-observation.json',
        'member click shows a stats tooltip',
        'click at (650,420): tooltip "Segh, health 80/80, energy 50/50" '
        'with displacement 22.99; far-west click (250,500) ignored (3.05)'),
    MovementObservation(
        'iteration674-stepwest',
        'runs/iteration674-stepwest/runtime-observation.json',
        'clicks issued while walking are swallowed',
        'party reached west-center on click 1; steps 2-3 no-ops (3.18/3.48); '
        'prior off-mesh hypothesis withdrawn'),
    MovementObservation(
        'iteration675-settled',
        'runs/iteration675-settled/runtime-observation.json',
        'click-to-direction maps correctly; full-frame bars under-count',
        'east click shifted the party ~150px east at diff 4.28 (below the '
        '5.0 bar); ambient floor ~1.5 confounds settling'),
    MovementObservation(
        'iteration677-scout',
        'runs/iteration677-scout/runtime-observation.json',
        'camera fixed on short walks, follows on long walks',
        'north march reframed the terrain (canopy at top); no hostiles '
        'in any compass frame'),
)


def load_manifest(run_root, manifest_rel):
    """Load a recorded run manifest, raising a clear error when absent."""
    path = Path(run_root) / manifest_rel
    return json.loads(path.read_text(encoding='utf-8'))


def behavior_ids():
    """Short behavior labels for the recorded observations."""
    return tuple(obs.behavior for obs in OBSERVATIONS)
