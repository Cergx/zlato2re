"""BT_DIARY quest-graph edges, headless port.

Every stage reference sits behind the dword marker 0x14004f33 as a
(quest, stage) id pair. slot1 holds 182 pairs: 141 internal stage
refs (stage under its quest family) and 41 cross-family pairs
[INFERENCE: quest unlocks from tower/orden stages; count@3 = 42 ~
41 cross + the tower root]. Offsets are positional (observed); the
entry grammar around them stays open.
"""

import re
import struct

MARKER = 335564595  # 0x14004f33
MAX_STAGE = 555


def diary_edges(chunk: bytes) -> list[tuple[int, int]]:
    """Scan marker pairs; return (quest, stage) id edges in order."""
    chunk = bytes(chunk)
    found = []
    for index in range(len(chunk) // 4 - 2):
        if struct.unpack_from('<i', chunk, index * 4)[0] != MARKER:
            continue
        quest = struct.unpack_from('<i', chunk, (index + 1) * 4)[0]
        stage = struct.unpack_from('<i', chunk, (index + 2) * 4)[0]
        if 0 <= quest < MAX_STAGE and 0 <= stage < MAX_STAGE:
            found.append((quest, stage))
    return found


def _stem(tech: str) -> str:
    return re.sub(r'_\d+$', '', tech or '')


def family_stages(edges: list[tuple[int, int]],
                  tech_of: dict[int, str]) -> dict[str, list[int]]:
    """Group stage ids by quest-family stem (every edge lands once).

    Unknown quest ids raise KeyError (fail-closed, never an '' family).
    """
    grouped: dict[str, list[int]] = {}
    for quest, stage in edges:
        if quest not in tech_of:
            raise KeyError('quest id %d has no tech entry' % quest)
        grouped.setdefault(_stem(tech_of[quest]), []).append(stage)
    return grouped


def current_stages(edges: list[tuple[int, int]],
                   tech_of: dict[int, str]) -> dict[str, int]:
    """Current stage per quest family (max internal stage id).

    Internal edges only (quest/stage share the family stem); cross
    unlock edges excluded. Max id reads as latest ([INFERENCE]
    author order).
    """
    grouped: dict[str, list[int]] = {}
    for quest, stage in edges:
        if quest not in tech_of or stage not in tech_of:
            raise KeyError('edge (%d,%d) missing tech' % (quest, stage))
        if _stem(tech_of[quest]) != _stem(tech_of[stage]):
            continue
        grouped.setdefault(_stem(tech_of[quest]), []).append(stage)
    return {family: max(stages) for family, stages in grouped.items()}


def edge_context(chunk: bytes) -> list[str]:
    """Observed S/P/M/T labels for the 4 dwords after each marker pair.

    S = small int, P = pointer-like, M = -1 mark, T = 0x3000400
    trailer. Labels only (no field proven against native use yet).
    """
    chunk = bytes(chunk)
    count = len(chunk) // 4
    labels = []
    for index in range(count - 6):
        if struct.unpack_from('<i', chunk, index * 4)[0] != MARKER:
            continue
        quest = struct.unpack_from('<i', chunk, (index + 1) * 4)[0]
        stage = struct.unpack_from('<i', chunk, (index + 2) * 4)[0]
        if not (0 <= quest < MAX_STAGE and 0 <= stage < MAX_STAGE):
            continue
        word = []
        for offset in range(3, 7):
            value = struct.unpack_from('<i', chunk, (index + offset) * 4)[0]
            if value == -1:
                word.append('M')
            elif value == 50332672:
                word.append('T')
            elif value < 0 or value > 100000:
                word.append('P')
            else:
                word.append('S')
        labels.append(''.join(word))
    return labels
