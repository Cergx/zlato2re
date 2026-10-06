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
import struct

MAGIC = b'SDB '


def is_cyrillic(text):
    """Count Cyrillic letters in text."""
    return sum(1 for c in text if 'А' <= c <= 'я' or c in 'Ёё')


def walk_sdb(payload):
    """Walk every record, raising unless the cursor ends exactly at EOF.

    Returns [(key, text), ...]. The exact-end requirement is what turns the
    length field from a guess into a checked contract.
    """
    if not payload:
        return []                      # empty entry, not a layout failure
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
        out.append((key, payload[cur:cur + ln].decode('cp1251', 'replace')))
        cur += ln
    return out


def sdb_strings(payload):
    """Cyrillic-bearing record texts from one decompressed .sdb payload."""
    return [t for _k, t in walk_sdb(payload) if is_cyrillic(t) >= 3]


def is_sentence(s):
    """Length-and-letter heuristic separating prose-like records from labels.

    A GUESS, published so it can be re-run rather than trusted. Its thresholds
    produced the 16,470 and 9,101 figures above.
    """
    return len(s) >= 40 and is_cyrillic(s) >= 25

def level_strings(pak, level):
    """The level's OWN string table: [(ordinal, text), ...].

    MEASURED: the key field is a per-file ORDINAL, not a category - 313 of
    315 .sdb files carry keys exactly 0..n-1, and 0 files carry 1..n. So a
    record is addressable by position within its own file, and the natural
    container for a level is that level's .sdb.

    Concretely, the l93_4 table holds exactly four records:
    [0] Zamok Chernoboga - tronnyy zal  (the location name)
    [1] Sluga Chernoboga                (a servant)
    [2] Sluga Chernoboga                (a second servant)
    [3] Chernobog                       (Belobog himself)

    **These are the games own display names for that level** - which is what
    the slice dialogue panel is trying to show when it prints Veles, Kronor
    and Belobog out of the .cs scripts.

    *** THERE IS NO MEASURED RECORD-TO-PERSON BINDING. *** Of the 64 levels
    that have person scripts, only 2 have a matching record count and 62
    differ - usually by a wide margin (l10_2 has 40 records against 1 person,
    l11_1 has 53 against 2). **The table is not a per-person list.** The other
    183 levels are not counted here because one side is zero there, which
    carries no information about alignment. Record 0 is not a fixed slot either: only 41 of 247 contain the
    Name - Place dash form, and the content varies by level kind - a place for
    l10_1, a person for l100, a quest line for l101, and the generic
    Lokatsiya dlya odinochnoy igry placeholder for l105. **The table is a FLAT
    PER-LEVEL STRING POOL; this returns the pool, not a binding.**
    """
    back = chr(92)
    name = ('levels' + back + 'single' + back + level + back
            + level + '.sdb')
    if name not in pak.by_name:
        return []
    return walk_sdb(pak.read(name))
