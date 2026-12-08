"""Quest XP awards census (RS_AddExp 0x04000005), headless port.

Scans the 555 dialogue graphs for the AddExp call shape (tag48 with
one tag24 f64 argument; 334/334 uniform, zero exceptions). Returns
member -> sorted amount list. Distribution: 500 x55, 50 x39, 100 x28,
250 x23, ... 40 x9 (incl. the l1_3 weapon grant). Amounts feed the
xp_level thresholds (T(n) = 50*n*(n-1)).
"""
from __future__ import annotations

import os

from automation.host_paths import resolve_host_path
from replay.cs_reader import read_cs
from replay.pak_reader import Pak

ADD_EXP = float(0x04000005)


def load_xp_awards() -> dict[str, list[float]]:
    """Census AddExp amounts per dialogue graph member."""
    base = os.fspath(resolve_host_path('authoritative_zlato2')) + '\\Data'
    pak = Pak(os.path.join(base, 'scripts.pak'))
    members = [name for name in pak.by_name
               if name.startswith('scripts\\dialogs\\')
               and name.endswith('.cs')]
    awards: dict[str, list[float]] = {}
    for member in members:
        nodes = read_cs(pak.read(member))['nodes']
        amounts = []
        for node in nodes:
            if getattr(node, 'tag', None) != 48:
                continue
            if getattr(node, 'f64', None) != ADD_EXP:
                continue
            args = getattr(node, 'dwords', None) or []
            if len(args) != 1:
                raise ValueError('AddExp arity drift in %s' % member)
            arg = nodes[args[0]]
            if getattr(arg, 'tag', None) != 24:
                raise ValueError('AddExp arg drift in %s' % member)
            amounts.append(getattr(arg, 'f64'))
        if amounts:
            awards[member] = sorted(amounts)
    return awards
