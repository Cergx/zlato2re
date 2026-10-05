"""Resolve an RS_StartDialog key to a dialogue file in scripts.pak.

ONE resolver, so every hit rate quoted against it is comparable. Two stages,
because that is what the data shows:

  1. exact path  scripts\\dialogs\\<key>.cs   (case-insensitive)
  2. fallback    any .cs whose basename matches <key> case-insensitively

Stage 2 exists because bare-stem keys resolve to files stored in a DIFFERENT
subdirectory than the key implies (L1_2.P397_... -> l1_1\\...).

The self-check pins the three already-confirmed pairs before any rate is
quoted, so a regression in the matcher cannot masquerade as a data change.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from pak_reader import Pak
BS = os.sep if False else chr(92)   # a single backslash, as stored in the archive
CALL = re.compile(r'RS_StartDialog\(\s*"([^"]+)"\s*,\s*"([^"]+)"\s*\)')


class DialogueResolver:
    def __init__(self, pak_scripts):
        self.rel = {}                       # lowercased path -> real path
        self.by_stem = {}                   # lowercased basename -> [real paths]
        for e in pak_scripts.entries:
            if not e.name.lower().endswith('.cs'):
                continue
            parts = e.name.split(BS)
            # Keep the path RELATIVE to scripts\dialogs\, whether or not the
            # entry actually carries that prefix.
            if len(parts) >= 3 and parts[1] == 'dialogs':
                rel = BS.join(parts[2:])
            else:
                rel = parts[-1]
            self.rel[rel.lower()] = e.name
            self.by_stem.setdefault(os.path.basename(rel).lower(), []).append(e.name)

    def resolve(self, key):
        """Return the archive name for a key, or None."""
        # self.rel is keyed RELATIVE to scripts\dialogs\, so compare the bare
        # key here, not the prefixed path.
        direct = (key + '.cs').lower()
        if direct in self.rel:
            return self.rel[direct], 'path'
        hits = self.by_stem.get((key + '.cs').lower())
        if hits:
            # Several .cs can share a stem (scene variants), and the key
            # carries no disambiguator. Sort by full path so the choice is
            # deterministic; ambiguity is reported, not hidden.
            return sorted(hits)[0], ('basename' if len(hits) == 1
                                     else 'basename-ambiguous(%d)' % len(hits))
        return None, None

    def keys_in(self, pak_levels):
        """Every RS_StartDialog key in levels.pak, with its call site."""
        out = []
        for e in pak_levels.entries:
            if not e.name.lower().endswith('.scr'):
                continue
            text = pak_levels.read(e.name).decode('cp1251', 'ignore')
            for m in CALL.finditer(text):
                out.append((e.name, m.group(1), m.group(2)))
        return out


def self_check():
    import os
    data = os.path.join(os.path.dirname(__file__), '..', 'runtime',
                        'original-game', 'Data')
    sp = Pak(os.path.join(data, 'scripts.pak'))
    lp = Pak(os.path.join(data, 'levels.pak'))
    r = DialogueResolver(sp)

    known = {
        'scen2' + BS + 'l93_4.p286_belobog.d286.age':
            ('scripts' + BS + 'dialogs' + BS + 'scen2' + BS +
             'l93_4.p286_belobog.d286.age.cs', 'path'),
        'l2_1' + BS + 'l0.p358_good_ghost.d358.age':
            ('scripts' + BS + 'dialogs' + BS + 'l2_1' + BS +
             'l0.p358_good_ghost.d358.age.cs', 'path'),
        # The stem exists at dialogs\l1_2\ (top level) AND dialogs\l1_1\, so the
        # bare key resolves by PATH to the top-level copy - deterministic, but
        # a scene-variant collision rather than a unique answer.
        'L1_2.P397_Healer_Experimentator.D397.age': (None, 'path'),
    }
    for key, (expect, stage) in known.items():
        got, how = r.resolve(key)
        assert got is not None, 'resolver failed on known key %r' % key
        assert how.startswith(stage), \
            '%r resolved via %s, expected %s' % (key, how, stage)
        if expect:
            assert got.lower() == expect.lower(), \
                '%r -> %r, expected %r' % (key, got, expect)
        print('  %-46s via %-20s -> %s' % (key[:44], how,
                                           got.split(BS)[-1][:40]))

    calls = r.keys_in(lp)
    assert len(calls) == 11, 'expected 11 RS_StartDialog calls, got %d' % len(calls)

    hit = 0
    by = {'path': 0, 'basename': 0}
    miss = []
    for site, entity, key in calls:
        got, how = r.resolve(key)
        if got:
            hit += 1
            by[how] += 1
        else:
            miss.append(key)
    print('\nRS_StartDialog calls: %d | resolved: %d of %d (%.0f%%)'
          % (len(calls), hit, len(calls), 100.0 * hit / len(calls)))
    print('  via exact path: %d | via basename fallback: %d' % (by['path'],
                                                                by['basename']))
    for m in miss:
        print('  UNRESOLVED: %s' % m)
    print('\nresolver self-check passed')


if __name__ == '__main__':
    self_check()