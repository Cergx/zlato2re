"""Readable text out of GoldenLand .sdb containers - the localization corpus.

MEASURED, complete population: every .sdb entry in every pak yields 34,341
Cyrillic-bearing tokens once control bytes are used as separators. Those split
into roughly 14,283 short label-like strings - names and roles - and 16,470
sentence-like strings, of which 9,101 are DISTINCT.

That second number matters: the .sdb corpus holds real in-game prose, not only
labels. An earlier claim in this project that .sdb was the localization
database and NOT dialogue text was falsified by its own sample output, which
had already printed a complete sentence from l10_1.sdb about a well.

Strings are length-prefixed and separated by control bytes, so this is a
split-based reader rather than a parsed record structure: it recovers readable
text but does not claim record boundaries or field semantics.
"""
import re

_SEP = re.compile(r'[\x00-\x1f]+')


def is_cyrillic(text):
    """Count Cyrillic letters in text."""
    return sum(1 for c in text if 'А' <= c <= 'я' or c in 'Ёё')


def sdb_strings(payload):
    """Readable Cyrillic strings from one decompressed .sdb payload."""
    out = []
    for raw in _SEP.split(payload.decode('cp1251', 'replace')):
        raw = raw.strip()
        if raw and is_cyrillic(raw) >= 3:
            out.append(raw)
    return out


def is_sentence(s):
    """A long, letter-dense Cyrillic string - prose rather than a label.

    Published alongside the counts it produced, so the split can be re-run
    rather than taken on trust.
    """
    return len(s) >= 40 and is_cyrillic(s) >= 25