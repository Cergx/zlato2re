"""Diary 22-block meta words (w6-14): proven runtime UI state, skipped.

Analysis of slot1's 126 dated 22-blocks (runs/diary-internals):
w1/w2 carry group/stage (the portable join); w6-14 hold a mix of
code pointers (e.g. w7 = 0x14048441/0x14048491 land in Server.dll
.text), heap pointers (58M/148M range) and small ints/enums. The
66 distinct (w9-14) tuples correlate with NEITHER datedness, graph
role (all stages are edge destinations), quest family, nor date:
they are serialized journal-UI object graphs (vtable + fields),
meaningless across runs (heap ASLR). The port MUST skip w6-14.
"""
from __future__ import annotations


def meta_is_runtime(words) -> bool:
    """True when a 22-block's w6-14 look like runtime object state.

    ``words`` is the block's 22-word tuple. Heuristic, pinned by
    tests: at least one of w6/w7/w8 holds a value in a pointer
    range (image 0x14000000+ or heap 32M+), or the dateless
    (pending) form is all-zero.
    """
    if len(words) != 22:
        raise ValueError('need a 22-word block, got %d' % len(words))
    meta = words[6:15]
    if all(v == 0 for v in meta):
        return True
    for value in meta:
        if value >= 0x14000000 or value >= 32_000_000:
            return True
    return False
