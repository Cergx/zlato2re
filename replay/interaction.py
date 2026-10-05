"""Join a person script to its dialogue, and render what that person says.

This is the interaction trigger for the vertical slice, built WITHOUT decoding
BLK_DOOR: the join is by filename stem, measured at 341 of 782 person scripts.

Pipeline:
    scripts/persons/<stem>.scr   -> <stem>
    scripts/dialogs/**/<stem>.d<n>.age.cs -> <stem>   (.d<n>.age infix dropped)
    cs_reader -> nodes -> tag 22 = spoken text (CP1251)

Stdlib only.
"""
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from dialogue_render import is_prose, load_dialogue, render_lines
from pak_reader import Pak

INFIX = re.compile(r'\.d\d+\.age$')


def stem_of(name):
    """'scripts\\persons\\l0.p358_good_ghost.scr' -> 'l0.p358_good_ghost'.

    splitext, not n[:-4]: the .cs extension is 5 characters (.age).
    """
    return os.path.splitext(name)[0].split('\\')[-1].lower()


def build_index(pak_scripts):
    """stem -> list of dialogue keys, for every .cs in the archive.

    A list, not a single value: 64 stems exist in more than one directory
    (555 .cs files, 481 distinct stems), so keeping only the first silently
    dropped real dialogue - l89_3.p15_zazabornaya_bandit1 appears under both
    scripts\\dialogs\\l89 and scripts\\dialogs\\l1_1.
    """
    idx = {}
    for e in pak_scripts.entries:
        if not e.name.lower().endswith('.cs'):
            continue
        idx.setdefault(INFIX.sub('', stem_of(e.name)), []).append(e.name)
    return idx


def person_dialogues(pak_scripts, person_scr_name, index):
    """Every parsed .cs for a person .scr - a stem may span directories."""
    return [load_dialogue(pak_scripts, k)
            for k in index.get(stem_of(person_scr_name), [])]


def says(pak_scripts, person_scr_name):
    """The spoken lines for a person, i.e. tag-22 prose only."""
    out = []
    for r in person_dialogues(pak_scripts, person_scr_name,
                              build_index(pak_scripts)):
        out.extend(t for _, t in render_lines(r) if is_prose(t))
    return out


def self_check():
    base = os.path.join(os.path.dirname(__file__), '..', 'runtime',
                        'original-game', 'Data')
    pak = Pak(os.path.join(base, 'scripts.pak'))

    scr = [e.name for e in pak.entries
           if e.name.lower().endswith('.scr')
           and e.name.startswith('scripts\\persons\\')]
    assert len(scr) == 782, 'expected 782 person scripts, got %d' % len(scr)

    index = build_index(pak)
    assert len(index) > 0, 'empty dialogue index'

    scr_stems = {stem_of(n) for n in scr}
    joined = sum(1 for n in scr if stem_of(n) in index)
    # 341 of 782 measured; a floor keeps this from silently collapsing to 0.
    assert joined >= 300, 'join coverage collapsed to %d' % joined

    # Negative control: the matcher must reject a stem that does not exist.
    assert 'zz_not_a_person_99999' not in index

    ghost = 'scripts\\persons\\l0.p358_good_ghost.scr'
    lines = says(pak, ghost)
    assert lines, 'good_ghost produced no prose'
    assert any('Эдверт' in t for t in lines), 'expected Cyrillic from good_ghost'

    # Count every .cs, not one per stem: 555 files behind 481 stems, and the
    # duplicate stems are real dialogue in different directories.
    prose_files = 0
    for keys in index.values():
        for key in keys:
            try:
                r = load_dialogue(pak, key)
            except Exception:
                continue
            if any(is_prose(t) for _, t in render_lines(r)):
                prose_files += 1
    assert prose_files == 8, 'prose-bearing files fell to %d' % prose_files

    prose_stems = [s for s, ks in index.items()
                   if any(is_prose(t)
                          for k in ks
                          for _, t in render_lines(load_dialogue(pak, k)))]
    assert len(prose_stems) == 7, 'prose stems: %d' % len(prose_stems)
    linked = [s for s in prose_stems if s in scr_stems]
    assert len(linked) == 6, 'prose stems linked to a person: %d' % len(linked)

    print('person scripts: %d | joined to a .cs: %d (%.1f%%)'
          % (len(scr), joined, 100.0 * joined / len(scr)))
    print('.cs files indexed: %d across %d stems (%d stems are duplicated)'
          % (sum(len(v) for v in index.values()), len(index),
             sum(1 for v in index.values() if len(v) > 1)))
    print('Cyrillic prose: %d files / %d stems; %d of %d stems join a person'
          % (prose_files, len(prose_stems), len(linked), len(prose_stems)))
    print('\n%s says:' % stem_of(ghost))
    for t in lines[:5]:
        print('  %s' % t)
    print('\ninteraction self-check passed')


if __name__ == '__main__':
    self_check()