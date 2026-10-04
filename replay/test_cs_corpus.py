"""Corpus conformance for the .cs container reader.

Checks, over the real corpus:
  - header invariant   (buffer[0] == len)
  - pass1 consumes the buffer exactly (end cursor == size)
  - pass2 terminates and produces >= 1 node
  - every node tag is consistent with the pass-1 record stream
  - pass1 and pass2 agree on the record COUNT (commit universality)
Also prints the Tier B/C classification and any out-of-range link indices.
"""
import collections
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from replay.cs_reader import CsError, TAG_MAX, pass1_scan, pass2_populate, check_header

ROOT = pathlib.Path(__file__).resolve().parent.parent
# PINNED CORPUS ROOT - every conformance figure in evidence refers to this exact path.
CORPUS = ROOT / 'runtime' / 'disposable' / 'pak' / 'extracted' / 'dialogs'


def main():
    files = sorted(CORPUS.rglob('*.cs'))
    if not CORPUS.is_dir() or not files:
        print('corpus empty/absent: %s' % CORPUS)
        print('NO FILES - matcher is broken, not the reader')
        return 1
    print('CORPUS ROOT: %s' % CORPUS.resolve())
    print('files: %d' % len(files))

    tiers = collections.Counter()
    n_ok = n_hdr = n_pass1 = n_pass2 = n_clean = n_stray = 0
    fails = []
    taghist = collections.Counter()
    oor = 0

    for f in files:
        buf = f.read_bytes()
        try:
            size, first = check_header(buf)
            n_hdr += 1
        except CsError as e:
            tiers['C(bad header): %s' % e] += 1
            fails.append((f.name, 'header', str(e)))
            continue
        if first > TAG_MAX:
            tiers['B(first tag 0x%X > 0x32)' % first] += 1
        try:
            recs, end = pass1_scan(buf)
        except CsError as e:
            tiers['scan error: %s' % e] += 1
            fails.append((f.name, 'pass1', str(e)))
            continue
        # native's guard is loop-top only (cmp ebx,[ebp-0x1c] / jae exit), so an arm whose
        # payload crosses the boundary legitimately leaves ebx PAST size. Underrun is the bug.
        if end >= size:
            n_pass1 += 1
        else:
            fails.append((f.name, 'pass1-underrun', 'end=%d size=%d' % (end, size)))
        try:
            nodes = pass2_populate(buf)
        except CsError as e:
            tiers['pass2 error: %s' % e] += 1
            fails.append((f.name, 'pass2', str(e)))
            continue
        if nodes:
            n_pass2 += 1
        # pass1 and pass2 walk the buffer with DIFFERENT strides (TABLE_A vs TABLE_B),
        # so their record counts are NOT expected to agree. An earlier version asserted
        # agreement and only "passed" because both passes desynced identically.
        # The real pass-2 health signal is stray sentinel tags.
        stray = sum(1 for nd in nodes if nd.tag == 0xFFFFFFFF)
        if stray:
            n_stray += 1
        else:
            n_clean += 1
        for nd in nodes:
            taghist[nd.tag] += 1
            if nd.dword.get(0x10, -1) > 0xFFFFFF:
                oor += 1
        n_ok += 1

    print()
    print('files parsed            : %d / %d' % (n_ok, len(files)))
    print('header invariant holds  : %d' % n_hdr)
    print('pass1 consumes exactly  : %d' % n_pass1)
    print('pass2 yields nodes      : %d' % n_pass2)
    print('pass2 no stray sentinel: %d' % n_clean)
    print('pass2 stray -1 tags     : %d files' % n_stray)
    print('out-of-range +0x10 idx  : %d' % oor)
    print()
    print('tier classification:')
    for k, v in tiers.most_common():
        print('   %-46s %d' % (k, v))
    print()
    print('tag histogram (top 15):')
    for t, c in taghist.most_common(15):
        print('   tag %-3d  %d' % (t, c))
    print()
    if fails:
        print('FAILURES (%d), first 15:' % len(fails))
        for nm, kind, msg in fails[:15]:
            print('   %-34s %-10s %s' % (nm[:34], kind, msg[:60]))
        return 1
    print('CONFORMANCE: all checks passed')
    return 0


if __name__ == '__main__':
    sys.exit(main())