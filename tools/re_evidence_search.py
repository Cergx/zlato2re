"""One-query reuse of recorded RE results: search evidence/ locally.

Why this exists: before a new investigation the same facts have to be found
again across thousands of evidence documents - by filename memory, by grep on
raw JSON (no field paths, no statuses, half the matches lost to Cyrillic or to
a different address spelling). One command here answers "what do we already
know about X, where, and does anything contradict it".

Usage:
    python tools/re_evidence_search.py Илон
    python tools/re_evidence_search.py 0x1401b504
    python tools/re_evidence_search.py +0x5a8 --context 120
    python tools/re_evidence_search.py run35 --files

Matching (documented, deliberately literal):
  * text is compared after Unicode NFKC + casefold, so Cyrillic matches
    regardless of case and composed/decomposed spelling;
  * an address token (0x1401b504, 1401B504, FUN_1401b504, sub_1401b504,
    1401b504..1401b583) is reduced to its bare lowercase hex digits, so every
    spelling of the same address matches the same documents;
  * several tokens are ANDed inside one JSON leaf (or one object key);
  * no transliteration: a query in one script does not match the other script
    (query both, e.g. ``Ilon Илон``, if the corpus mixes them).

Output: files in sorted order, hits in document order, each hit with its exact
JSON field path and the short status values of its parent object.  A file that
carries both a positive and a withdrawn/negative status for the query is marked
- the tool never decides which one wins.

Speed (measured 2026-12-16 on this corpus): reading and parsing all evidence
JSONs takes ~0.7 s, so there is no cache to build, commit or invalidate.
"""
import argparse
import json
import re
import sys
import time
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / 'evidence'

STATUS_KEYS = (
    'status', 'state', 'kind', 'claim_kind', 'verdict', 'confidence',
    'disposition', 'reviewer_disposition', 'proof_status', 'outcome',
    'supersedes', 'superseded_by', 'correction', 'result',
)
NEGATIVE = ('reject', 'refut', 'withdraw', 'supersed', 'retract', 'wrong',
            'incorrect', 'опроверг', 'отозван', 'устарел', 'поправк',
            'исправлен', 'неверн', 'ошибочн', 'отмен')
POSITIVE = ('proven', 'supported', 'inferred', 'open', 'confirmed',
            'observed', 'подтвержд', 'доказан', 'наблюд')
_ADDR = re.compile(r'(?<![0-9a-f])(?:0x)?([0-9a-f]{6,16})(?![0-9a-f])')


def norm(text):
    return unicodedata.normalize('NFKC', str(text)).casefold()


def address_digits(token):
    """Bare lowercase hex digits of an address spelling, else None."""
    t = norm(token).strip()
    t = re.sub(r'^(?:fun|sub|func|function|loc|thunk)[_:\s]*', '', t)
    t = t.split('..')[0].split('-')[0].strip()
    m = _ADDR.fullmatch(t)
    return m.group(1) if m else None


def tokens_of(query):
    """('addr', digits) for a function address, ('offset', digits) for 0xNNN,
    ('text', normalized) otherwise."""
    out = []
    for raw in query.split():
        digits = address_digits(raw)
        if digits:
            out.append(('addr', digits))
            continue
        t = norm(raw).strip('+')
        m = re.fullmatch(r'0x([0-9a-f]{1,5})', t)
        out.append(('offset', m.group(1)) if m else ('text', norm(raw)))
    return out


def make_tests(toks):
    tests = []
    for kind, tok in toks:
        if kind == 'addr':
            tests.append(lambda h, tok=tok: tok in h)
        elif kind == 'offset':
            rx = re.compile(r'(?<![0-9a-f])' + tok + r'(?![0-9a-f])')
            tests.append(lambda h, rx=rx: rx.search(h) is not None)
        else:
            tests.append(lambda h, tok=tok: tok in h)
    return tests


def leaf_matches(value, tests, any_mode=False):
    if isinstance(value, bool):
        hay = [norm(value)]
    elif isinstance(value, int):
        hay = [norm(value), norm(hex(value))]
    elif isinstance(value, float):
        hay = [norm(value)]
    elif isinstance(value, str):
        hay = [norm(value)]
    else:
        return False
    results = [any(t(h) for h in hay) for t in tests]
    return any(results) if any_mode else all(results)


def status_tags(parent):
    tags = []
    if not isinstance(parent, dict):
        return tags
    for key in STATUS_KEYS:
        v = parent.get(key)
        if isinstance(v, str) and 0 < len(v) <= 120:
            tags.append('%s=%s' % (key, v[:100]))
        elif isinstance(v, bool):
            tags.append('%s=%s' % (key, str(v).lower()))
    return tags


def polarity(tags, text):
    blob = norm(' '.join(tags) + ' ' + text)
    neg = any(w in blob for w in NEGATIVE)
    pos = any(w in blob for w in POSITIVE)
    return neg, pos


def snippet(value, ctx):
    if isinstance(value, str):
        text = value
    else:
        text = json.dumps(value, ensure_ascii=False)
    text = ' '.join(text.split())
    if ctx is None:
        return text if len(text) <= 110 else text[:107] + '...'
    if ctx < 0 or len(text) <= 2 * ctx:
        return text
    return text[:2 * ctx] + '...'


def render_path(parts):
    out = ''
    for p in parts:
        if isinstance(p, int):
            out += '[%d]' % p
        else:
            out += ('.' if out else '') + p
    return out


def sibling_context(parent, own_key, ctx):
    """Other short scalar fields of the same object: the correction often
    sits next to the observation without naming the query."""
    out = []
    if ctx is None or not isinstance(parent, dict):
        return out
    for k, v in parent.items():
        if k == own_key:
            continue
        if isinstance(v, list) and 0 < len(v) <= 3 and all(isinstance(x, str) for x in v):
            v = '[%s]' % '; '.join(v)
        if not isinstance(v, str) or len(v) > 400:
            continue
        out.append('%s: %s' % (k, ' '.join(v.split())[:ctx]))
        if len(out) >= 5:
            break
    return out


def walk(node, parts, tests, hits, limit, parent=None, any_mode=False, ctx=None):
    if limit and len(hits) >= limit:
        return
    if isinstance(node, dict):
        for key, val in node.items():
            if leaf_matches(key, tests, any_mode):
                hits.append({'path': render_path(parts + [key]), 'key': True,
                             'value': val, 'tags': status_tags(val) if isinstance(val, dict) else [],
                             'siblings': sibling_context(node, key, ctx)})
                if limit and len(hits) >= limit:
                    return
            walk(val, parts + [key], tests, hits, limit, node, any_mode, ctx)
    elif isinstance(node, list):
        for i, val in enumerate(node):
            walk(val, parts + [i], tests, hits, limit, parent, any_mode, ctx)
    elif leaf_matches(node, tests, any_mode):
        own = parts[-1] if parts else None
        hits.append({'path': render_path(parts), 'key': False, 'value': node,
                     'tags': status_tags(parent),
                     'siblings': sibling_context(parent, own, ctx)})


def search_file(path, tests, limit, any_mode=False, ctx=None):
    data = json.loads(path.read_text(encoding='utf-8'))
    hits = []
    walk(data, [], tests, hits, limit, None, any_mode, ctx)
    return hits


def main(argv=None):
    ap = argparse.ArgumentParser(description='Search evidence/ for one query; '
                                 'see the module docstring for matching rules.',
                                 epilog='example: python tools/re_evidence_search.py +0x5a8 --context 120')
    ap.add_argument('query', nargs='+')
    ap.add_argument('--context', type=int, default=None, metavar='N',
                    help='show N chars around each match (-1 = whole value)')
    ap.add_argument('--limit', type=int, default=0, metavar='N',
                    help='max hits per file (0 = all)')
    ap.add_argument('--files', action='store_true', help='list matching files only')
    ap.add_argument('--any', action='store_true',
                    help='OR the tokens instead of ANDing them (script variants)')
    ap.add_argument('--json', action='store_true', help='machine-readable output')
    ap.add_argument('--evidence', default=str(EVIDENCE), help='evidence directory')
    args = ap.parse_args(argv)

    toks = tokens_of(' '.join(args.query))
    tests = make_tests(toks)
    files = sorted(Path(args.evidence).rglob('*.json'))
    t0 = time.perf_counter()
    results, errors = [], []
    for f in files:
        try:
            hits = search_file(f, tests, args.limit, args.any, args.context)
        except Exception as exc:  # keep going: one broken file must not hide the rest
            errors.append({'file': f.name, 'error': repr(exc)})
            continue
        if hits:
            results.append((f, hits))
    elapsed = time.perf_counter() - t0

    if args.json:
        print(json.dumps({
            'query': ' '.join(args.query), 'tokens': toks, 'elapsed_s': round(elapsed, 3),
            'files': [{'file': str(f.relative_to(ROOT)) if f.is_relative_to(ROOT) else str(f),
                       'hits': [{'path': h['path'], 'key': h['key'],
                                 'value': snippet(h['value'], args.context),
                                 'status': h['tags']} for h in hs]}
                      for f, hs in results],
            'errors': errors}, ensure_ascii=False, indent=1))
        return 0

    total = sum(len(hs) for _, hs in results)
    print('%d hit(s) in %d file(s) for %r  (%.2f s, no cache)'
          % (total, len(results), ' '.join(args.query), elapsed))
    for f, hs in results:
        rel = str(f.relative_to(ROOT)) if f.is_relative_to(ROOT) else str(f)
        print(rel)
        if args.files:
            continue
        neg = pos = False
        for h in hs:
            n, p = polarity(h['tags'], h['value'] if isinstance(h['value'], str) else '')
            neg, pos = neg or n, pos or p
        if neg and pos:
            print('  !! this document carries both a positive and a withdrawn/'
                  'negative record for the query - read both, the tool does not decide')
        for h in hs:
            tag = ('  [' + ', '.join(h['tags']) + ']') if h['tags'] else ''
            keymark = ' (object key)' if h['key'] else ''
            print('  %s = %s%s%s' % (h['path'], snippet(h['value'], args.context), keymark, tag))
            for sib in h.get('siblings') or ():
                print('      near: ' + sib)
    for e in errors:
        print('ERROR %s: %s' % (e['file'], e['error']), file=sys.stderr)
    return 0


if __name__ == '__main__':
    sys.exit(main())
