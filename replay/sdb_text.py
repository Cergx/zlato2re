"""Reader for GoldenLand .sdb containers - RECOVERED RECORD STRUCTURE.

*** HEURISTIC EXTRACTOR, NOT A NATIVE-PROVEN DECODER. *** The layout below was
recovered by inspection, not by decoding native code, so it is PROVEN_STATIC by
measurement rather than by disassembly. It walks three independent files
exactly to their end, which is strong evidence, but a Tier B container with a
different header would still need handling.

LAYOUT: after the four ASCII magic bytes SDB , the body is a run of records:

    [u32 key][u32 byte_length][byte_length bytes of cp1251 text]

Established from three files that agree byte for byte:
  levels\\multiplayer\\l10_1\\l10_1.sdb  key=2   len=12 -> Znakhar Uggi
  levels\\single\\l11_1\\l11_1.sdb      key=3   len=12
  sdb\\perks\\perks_lit.sdb             key=80  len=7

The test that makes this more than a guess is walk_sdb(): it walks a file and
raises unless the cursor lands exactly on the end of the payload. A wrong
length field desynchronises immediately, so agreement across every record of
every file walked is the evidence.

Each published number names a DIFFERENT population and they are not
interchangeable:
  315      .sdb entries across every pak (entries, not strings)
  34,341   Cyrillic-bearing fragments under the OLD split-on-control-bytes
           reader, which is kept only for comparison and is lossy
  ~14,283  label-like fragments, 30 characters or fewer (old reader)
  16,470   sentence-like fragments, 40+ chars and 25+ Cyrillic letters
  9,101    DISTINCT sentence-like strings
An earlier figure of 6,686 came from a further lossy filter that kept only
short label lines, so it undercounts and must not be compared with the others.
"""
import hashlib
import os
import struct


def _content_key(payload, xor_key):
    return (len(payload), hashlib.sha256(payload).digest()[:16], xor_key)


_WALK_CACHE = {}
_WALK_AUTO_CACHE = {}

MAGIC = b'SDB '


def is_cyrillic(text):
    """Count Cyrillic letters in text."""
    return sum(1 for c in text if 'А' <= c <= 'я' or c in 'Ёё')


#: Text of most payloads that ship without the SDB magic is stored XORed with
#: this key. Measured on Data/sdb.pak (45 members): the 27 members that carry
#: the magic are all plaintext; of the 18 magic-less members, 16 need 0xAA and
#: 2 (cities_tech, body_parts_tech - ASCII technical names) are plaintext. So
#: the magic does NOT decide the key on its own: it marks a plaintext member,
#: while a magic-less member may be either. The record structure is identical
#: either way, so only the text bytes are transformed, and walk_sdb_auto picks
#: the key from the content.
XOR_KEY = 0xAA


_XOR_TABLE = bytes(b ^ XOR_KEY for b in range(256))


def _decode_text(raw, xor_key):
    if xor_key == XOR_KEY:
        raw = raw.translate(_XOR_TABLE)
    elif xor_key:
        raw = bytes(b ^ xor_key for b in raw)
    return raw.decode('cp1251', 'replace')


def _readability(text):
    """Fraction of characters that look like real text, used only to pick a key.

    Published as a heuristic so it can be re-run rather than trusted; it never
    decides structure, only which of two candidate decodings to keep.
    """
    if not text:
        return 0.0
    good = sum(1 for c in text
               if 'А' <= c <= 'я' or c in 'Ёё' or c.isascii() and (c.isalnum() or c in ' .,;:!?-_/\\%()+'))
    return good / len(text)


def walk_sdb(payload, xor_key=0):
    """Walk every record, raising unless the cursor ends exactly at EOF.

    Returns [(key, text), ...]. The exact-end requirement is what turns the
    length field from a guess into a checked contract. `xor_key` transforms
    only the text bytes; see XOR_KEY for which payloads need it.
    """
    if not payload:
        return []                      # empty entry, not a layout failure
    cache_key = _content_key(payload, xor_key)
    cached = _WALK_CACHE.get(cache_key)
    if cached is not None:
        return list(cached)
    # The magic is OPTIONAL DECORATION, not a tier marker. Measured over the
    # whole corpus: 290 files carry SDB  and walk to EOF with zero desyncs,
    # and 25 files have no magic and ALSO walk to EOF with zero desyncs from
    # offset 0 with the same stride, yielding 6,281 further records. So both
    # classes are one format, not two.
    cur = 4 if payload[:4] == MAGIC else 0
    if cur == 4 and len(payload) < 4:
        raise ValueError('magic but no body')
    out, n = [], len(payload)
    while cur < n:
        if cur + 8 > n:
            raise ValueError('truncated header at %d of %d' % (cur, n))
        key, ln = struct.unpack_from('<II', payload, cur)
        cur += 8
        if cur + ln > n:
            raise ValueError('string at %d claims %d bytes, only %d left'
                             % (cur, ln, n - cur))
        out.append((key, _decode_text(payload[cur:cur + ln], xor_key)))
        cur += ln
    _WALK_CACHE[cache_key] = out
    return list(out)


def walk_sdb_auto(payload):
    """Walk a payload, choosing between plain and XOR-0xAA text by readability.

    Returns ([(key, text), ...], xor_key_used). Both candidates must walk to
    exact EOF; when only one does, that one is returned. When both do, the
    higher _readability score wins, so a wrong key cannot silently pass.
    """
    auto_key = _content_key(payload, -1)
    cached = _WALK_AUTO_CACHE.get(auto_key)
    if cached is not None:
        return list(cached[0]), cached[1]
    candidates = []
    for key in (0, XOR_KEY):
        try:
            records = walk_sdb(payload, key)
        except ValueError:
            continue
        text = ''.join(t for _, t in records)
        candidates.append((_readability(text), key, records))
    if not candidates:
        raise ValueError('payload walks to EOF under neither key')
    candidates.sort(key=lambda item: item[0], reverse=True)
    result = (candidates[0][2], candidates[0][1])
    auto_key = _content_key(payload, -1)
    _WALK_AUTO_CACHE[auto_key] = result
    return list(result[0]), result[1]


_PHRASE_CACHE = {}


def phrase_by_key(payload, key):
    """Text of one SDB record by integer key, or None.

    Thin lookup over walk_sdb, so the exact-closure walk remains the proof.
    No selection/link semantics claimed: which key the game shows for a
    given dialogue state is resolved by the consumer, not here.

    The walked dict is memoized per payload object (strong reference
    kept, so id() cannot be recycled): corpus checks resolve
    thousands of keys against one payload, and re-walking the whole
    member per key is quadratic. Payloads are immutable bytes.
    """
    entry = _PHRASE_CACHE.get(id(payload))
    if entry is None or entry[0] is not payload:
        if len(_PHRASE_CACHE) >= 4:
            _PHRASE_CACHE.clear()
        phrases = {}
        for k, text in walk_sdb(payload):
            phrases.setdefault(k, text)
        entry = (payload, phrases)
        _PHRASE_CACHE[id(payload)] = entry
    return entry[1].get(key)


def is_sentence(s):
    """Length-and-letter heuristic separating prose-like records from labels.

    A GUESS, published so it can be re-run rather than trusted. Its thresholds
    produced the 16,470 and 9,101 figures above.
    """
    return len(s) >= 40 and is_cyrillic(s) >= 25

_LEVEL_STRINGS_CACHE = {}


def level_strings(pak, level, mode='single', sef_name=None):
    """The level's OWN string table: [(ordinal, text), ...].

    *** MODE MATTERS, AND PREVIOUSLY GETTING IT WRONG WAS A REAL BUG. *** A
    level ships one .sef and one .sdb per mode, and the multiplayer tables are
    much larger - rl_40 is 2 records in single against 17 in multiplayer, rl_8
    is 4 against 13, l10_2 is 40 against 53. A reader that silently prefers
    single makes every multiplayer .sef look out-of-range; that single
    mistake produced 55 apparently broken bindings across 7 levels, which were
    then explained away as a trimmed table.

    **The robust rule is to resolve the .sdb as a SIBLING of the .sef** -
    same directory, same mode - so the two can never drift apart. Pass sef_name
    when you have one. mode remains for callers that only know the level name,
    and it no longer guesses.
    """
    back = chr(92)
    if sef_name:
        directory = sef_name.rsplit(back, 1)[0]
        name = directory + back + os.path.basename(sef_name)[:-4] + '.sdb'
    else:
        name = ('levels' + back + mode + back + level + back
                + level + '.sdb')
    from dialogue_entry import _pak_cache_key
    cache_key = (_pak_cache_key(pak), name)
    entry = _LEVEL_STRINGS_CACHE.get(cache_key)
    if entry is not None:
        return list(entry[1])
    if name not in pak.by_name:
        return []
    result = walk_sdb(pak.read(name))
    if len(_LEVEL_STRINGS_CACHE) >= 16:
        _LEVEL_STRINGS_CACHE.clear()
    _LEVEL_STRINGS_CACHE[cache_key] = (pak, result)
    return list(result)


