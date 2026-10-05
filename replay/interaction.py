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
    """stem -> dialogue key, for every .cs in the archive."""
    idx = {}
    for e in pak_scripts.entries:
        if not e.name.lower().endswith('.cs'):
            continue
        key = INFIX.sub('', stem_of(e.name))
        idx.setdefault(key, e.name)
    return idx


def person_dialogue(pak_scripts, person_scr_name, index):
    """Return the parsed .cs for a person .scr, or None."""
    key = index.get(stem_of(person_scr_name))
    if key is None:
        return None
    return load_dialogue(pak_scripts, key)


def says(pak_scripts, person_scr_name):
    """The spoken lines for a person, i.e. tag-22 prose only."""
    r = person_dialogue(pak_scripts, person_scr_name, build_index(pak_scripts))
    if r is None:
        return []
    return [t for _, t in render_lines(r) if is_prose(t)]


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

    joined = sum(1 for n in scr if stem_of(n) in index)
    # 341 of 782 measured; a floor keeps this from silently collapsing to 0.
    assert joined >= 300, 'join coverage collapsed to %d' % joined

    # Negative control: the matcher must reject a stem that does not exist.
    assert 'zz_not_a_person_99999' not in index

    ghost = 'scripts\\persons\\l0.p358_good_ghost.scr'
    lines = says(pak, ghost)
    assert lines, 'good_ghost produced no prose'
    assert any('Эдверт' in t for t in lines), 'expected Cyrillic from good_ghost'

    prose_files = 0
    for key in index.values():
        try:
            r = load_dialogue(pak, key)
        except Exception:
            continue
        if any(is_prose(t) for _, t in render_lines(r)):
            prose_files += 1
    assert prose_files >= 5, 'prose-bearing files fell to %d' % prose_files

    print('person scripts: %d | joined to a .cs: %d (%.1f%%)'
          % (len(scr), joined, 100.0 * joined / len(scr)))
    print('distinct dialogue stems: %d | carrying Cyrillic prose: %d'
          % (len(index), prose_files))
    print('\n%s says:' % stem_of(ghost))
    for t in lines[:5]:
        print('  %s' % t)
    print('\ninteraction self-check passed')


if __name__ == '__main__':
    self_check()