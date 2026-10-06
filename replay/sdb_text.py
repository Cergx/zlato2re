"""Readable text out of GoldenLand .sdb containers - HEURISTIC EXTRACTOR.

*** THIS IS NOT A DECODER. *** The .sdb record structure has NOT been
recovered. This module splits decompressed payloads on control bytes and
filters the fragments, so it recovers readable strings while claiming NO
record boundaries and NO field semantics. is_sentence() is a length-and-
letter-count heuristic in exactly the shape of the older is_prose() - better
numbers, same kind of guess. Do not read its output as a decoded format.

EACH PUBLISHED NUMBER DESCRIBES A DIFFERENT POPULATION, and they are not
interchangeable:

  315      .sdb entries decoded across every pak (entries, not strings)
  34,341   Cyrillic-bearing fragments after splitting on control bytes
           (3+ Cyrillic letters; a fragment may be a truncated field, and
           splitting can both drop content and glue adjacent fields together)
  ~14,283  label-like fragments, 30 characters or fewer
  16,470   sentence-like fragments, 40+ chars and 25+ Cyrillic letters
  9,101    DISTINCT sentence-like strings, deduplicated

An earlier figure of 6,686 came from a DIFFERENT and LOSSY filter which kept
only short label-like lines, so it undercounts and must not be compared with
the numbers above.

What is solid, from the complete population: .sdb contains real in-game prose
as well as names - text about wells, tables, barrels, stairs and blankets - so
the earlier claim that .sdb was a name database and NOT a dialogue source was
wrong. What is NOT established: how any given string is keyed to a person or
a trigger, which is what would make the text reachable rather than merely
present.
"""
import re

_SEP = re.compile(r'[\x00-\x1f]+')


def is_cyrillic(text):
    """Count Cyrillic letters in text."""
    return sum(1 for c in text if 'А' <= c <= 'я' or c in 'Ёё')


def sdb_strings(payload):
    """Readable Cyrillic fragments from one decompressed .sdb payload."""
    out = []
    for raw in _SEP.split(payload.decode('cp1251', 'replace')):
        raw = raw.strip()
        if raw and is_cyrillic(raw) >= 3:
            out.append(raw)
    return out


def is_sentence(s):
    """Length-and-letter heuristic separating prose-like fragments from labels.

    A GUESS, published so it can be re-run rather than trusted. Its thresholds
    produced the 16,470 and 9,101 figures above; changing them changes those
    numbers and nothing else about the data.
    """
    return len(s) >= 40 and is_cyrillic(s) >= 25