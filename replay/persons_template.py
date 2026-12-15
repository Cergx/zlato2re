"""Persons template scripts (scripts/persons/*.scr), headless port.

Native FUN_1401d99c reads scripts/persons/%s.scr: res_name (quoted),
numeric keys radius_see/radius_hear/level/strength/constitution/
dexterity/perception/intelligence/wisdom/luck/reputation/
experience_value/reputation_delta, and brace blocks regeneration,
weapon, skills, magic, trade_panel (FUN_14006544 seek + FUN_14006778
'{' + FUN_1400664c token loop until '}').

Block token semantics bound from the decompile:
- weapon: entries (name, lo, hi); a 'level_offset' token sets the
  cumulative offset added to subsequent lo/hi; an entry is kept
  when lo+offset <= actor_level <= hi+offset (and name < 0x20
  chars). Resolved windows are stored absolute here.
- skills: (name, value) pairs; native resolves names against the
  skill registry and throws on unknown — resolution stays caller
  territory (raw pairs kept).
- magic: (name, int, int) raw triples (native filters by spell
  record flags into two lists; kept raw).
- regeneration / trade_panel: flat token lists verbatim.

Comments (// to end of line) are stripped before tokenizing.
Missing optional keys parse as None; blocks as empty tuples.
"""
from __future__ import annotations

import re

_SCALAR_INT_KEYS = (
    'radius_see', 'radius_hear', 'level', 'strength', 'constitution',
    'dexterity', 'perception', 'intelligence', 'wisdom', 'luck',
    'reputation', 'experience_value', 'reputation_delta',
)


def _strip_comments(text: str) -> str:
    out = []
    for line in text.splitlines():
        cut = line.find('//')
        out.append(line if cut < 0 else line[:cut])
    return '\n'.join(out)


def _block_tokens(text: str, key: str) -> tuple:
    # Native: seek the key token (FUN_14006544), then scan to the
    # opening brace (FUN_14006778) — scripts write 'key : key:' and
    # put '{' on a following line.
    m = re.search(r'(?m)^%s\s*:' % re.escape(key), text)
    if not m:
        return ()
    brace = text.find('{', m.end())
    if brace < 0:
        return ()
    depth, i = 1, brace + 1
    start = i
    while i < len(text) and depth:
        if text[i] == '{':
            depth += 1
        elif text[i] == '}':
            depth -= 1
            if depth == 0:
                break
        i += 1
    return tuple(text[start:i].split())


def _parse_weapon(tokens):
    entries = []
    offset = 0
    it = iter(tokens)
    for tok in it:
        if tok == 'level_offset':
            try:
                offset = int(next(it))
            except (StopIteration, ValueError):
                break
            continue
        try:
            lo = int(next(it))
            hi = int(next(it))
        except (StopIteration, ValueError):
            break
        # Native length guard reads < 0x104 in effect (260-char
        # token buffer); the 38-char NPC_ names pass it.
        if len(tok) < 0x104:
            entries.append((tok, lo + offset, hi + offset))
    return tuple(entries)


def _parse_pairs(tokens):
    pairs = []
    it = iter(tokens)
    for name in it:
        try:
            value = int(next(it))
        except (StopIteration, ValueError):
            break
        pairs.append((name, value))
    return tuple(pairs)


def _parse_triples(tokens):
    triples = []
    it = iter(tokens)
    for name in it:
        try:
            a = int(next(it))
            b = int(next(it))
        except (StopIteration, ValueError):
            break
        triples.append((name, a, b))
    return tuple(triples)


def parse_persons_template(text: str) -> dict:
    """Parse one persons .scr text (cp1251-decoded by the caller)."""
    clean = _strip_comments(text)
    out = {}
    m = re.search(r'res_name\s*:\s*"([^"]*)"', clean)
    out['res_name'] = m.group(1) if m else None
    for key in _SCALAR_INT_KEYS:
        m = re.search(r'(?m)^%s\s*:\s*(-?\d+)' % key, clean)
        out[key] = int(m.group(1)) if m else None
    out['regeneration'] = _block_tokens(clean, 'regeneration')
    out['skills'] = _parse_pairs(_block_tokens(clean, 'skills'))
    out['magic'] = _parse_triples(_block_tokens(clean, 'magic'))
    out['weapon'] = _parse_weapon(_block_tokens(clean, 'weapon'))
    out['trade_panel'] = _block_tokens(clean, 'trade_panel')
    return out


def weapon_for_level(entries, level: int) -> tuple:
    """Level-window filter (FUN_1401d99c): lo <= level <= hi kept."""
    return tuple(e for e in entries if e[1] <= level <= e[2])


def load_person_template(pak, member: str) -> dict:
    """Parse a persons template from a scripts Pak member (cp1251)."""
    return parse_persons_template(
        pak.read(member).decode('cp1251', errors='replace'))
