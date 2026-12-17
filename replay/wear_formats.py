"""Bounded readers for wear.pak's HAD / IAD / SEQ descriptors (offline).

These are the hero's worn-appearance descriptors loaded by
GoldenLand.exe sub_4239c0 (CPersonDataContainer::InitContainer, see
runs/wear-formats-20261218/). Every rule below was checked against all
shipped members (7 HAD, 314 IAD, 345 SEQ) and consumption is asserted to
be EXACT - a walk that ends early or runs past the end raises.

Container layouts
-----------------
HAD:  b'HAD ' | u32 records_end | u32 action bitmask | records ... | trailer
      records start at 12 and end at records_end;
      trailer at records_end: u32 count + count*8 bytes, and
      records_end + 4 + count*8 == len.
      The bitmask's set bits are exactly the action tags of the records.
IAD:  b'IAD ' | records ... (start 4, end == len)

Record: u32 action tag | u32 size | size-4 body bytes
        The size counts the size field itself, so the next record starts at
        offset + 4 + size. Same idiom as the .pad record walk
        (replay/scene_render.py pad_record), but a different file: nothing
        here is shared with PAD beyond that framing.

Record bodies (all records of the corpus consume exactly, no exception)
-----------------------------------------------------------------------
HAD body: header 11 dwords | table | header 7 dwords | table
          each header's LAST dword is its table's byte size.
IAD body: header 6 dwords | table | header 5 dwords | table

SEQ:  u8 columns | rows*columns bytes, rows = (len-1)/columns exact.
      The EXE reads it as: first byte = bytes per row entry (12 in every
      shipped file), then one entry per direction row, copied to a
      64-byte-stride table; a zero first byte makes it ignore the file.
      Byte VALUES are opaque (0..4 in the corpus) - no meaning is claimed.

No field MEANING beyond the structural facts above is asserted here; see
evidence/wear-formats-20261218.json for the confidence of each claim.
"""
import struct

MAGIC_HAD = b'HAD '
MAGIC_IAD = b'IAD '

HAD_HEADER = 12          # 4 magic + 2 dwords + records start
HAD_FIRST_HEADER = 11
HAD_SECOND_HEADER = 7
IAD_FIRST_HEADER = 6
IAD_SECOND_HEADER = 5
MAX_RECORDS = 4096       # bound: the largest shipped file holds 10


class WearFormatError(ValueError):
    """A wear descriptor does not follow the observed container layout."""


class Record(object):
    """One tagged record: its file offset, action tag and body words."""
    __slots__ = ('offset', 'tag', 'size', 'words')

    def __init__(self, offset, tag, size, words):
        self.offset = offset
        self.tag = tag
        self.size = size
        self.words = words

    def __eq__(self, other):
        return (isinstance(other, Record) and self.offset == other.offset
                and self.tag == other.tag and self.size == other.size
                and self.words == other.words)

    def __repr__(self):
        return 'Record(offset=%d, tag=%#x, size=%d, words=%d)' % (
            self.offset, self.tag, self.size, len(self.words))


class HadFile(object):
    """A parsed HAD: action bitmask, records and the trailing entry table."""
    __slots__ = ('mask', 'records', 'trailer')

    def __init__(self, mask, records, trailer):
        self.mask = mask
        self.records = records
        self.trailer = trailer

    def __repr__(self):
        return 'HadFile(mask=%#x, records=%r, trailer=%r)' % (
            self.mask, self.records, self.trailer)


class SeqFile(object):
    """A parsed SEQ: columns byte and the rows x columns matrix."""
    __slots__ = ('columns', 'matrix')

    def __init__(self, columns, matrix):
        self.columns = columns
        self.matrix = matrix

    @property
    def rows(self):
        return len(self.matrix)

    def __repr__(self):
        return 'SeqFile(columns=%d, rows=%d)' % (self.columns, self.rows)


def _words(raw, start, count):
    if start + count * 4 > len(raw):
        raise WearFormatError('truncated dwords at %d + %d' % (start, count))
    return struct.unpack_from('<%dI' % count, raw, start)


def _walk(raw, start, end):
    records = []
    offset = start
    while offset < end:
        if len(records) >= MAX_RECORDS:
            raise WearFormatError('more than %d records' % MAX_RECORDS)
        if offset + 8 > end:
            raise WearFormatError('record header past end at %d' % offset)
        tag, size = struct.unpack_from('<2I', raw, offset)
        if size < 4 or offset + 4 + size > end:
            raise WearFormatError(
                'record %#x at %d has size %d (end %d)'
                % (tag, offset, size, end))
        body = raw[offset + 8:offset + 4 + size]
        if len(body) % 4:
            raise WearFormatError('record body not dword aligned')
        records.append(Record(offset, tag,
                              size, struct.unpack('<%dI' % (len(body) // 4),
                                                  body)))
        offset += 4 + size
    if offset != end:
        raise WearFormatError('record walk ends at %d, expected %d'
                              % (offset, end))
    return records


def parse_had(raw):
    """Parse a HAD member. Raises WearFormatError when it does not consume."""
    if raw[:4] != MAGIC_HAD:
        raise WearFormatError('bad HAD magic %r' % raw[:4])
    if len(raw) < HAD_HEADER:
        raise WearFormatError('short HAD header')
    records_end, mask = struct.unpack_from('<2I', raw, 4)
    if records_end > len(raw):
        raise WearFormatError('records_end %d past len %d'
                              % (records_end, len(raw)))
    records = _walk(raw, HAD_HEADER, records_end)
    tags = 0
    for record in records:
        if tags & record.tag:
            raise WearFormatError('duplicate action tag %#x' % record.tag)
        tags |= record.tag
    trailer_start = records_end
    if trailer_start + 4 > len(raw):
        raise WearFormatError('missing trailer count')
    count = struct.unpack_from('<I', raw, trailer_start)[0]
    if trailer_start + 4 + count * 8 != len(raw):
        raise WearFormatError(
            'trailer of %d entries does not end the file (%d != %d)'
            % (count, trailer_start + 4 + count * 8, len(raw)))
    trailer = _words(raw, trailer_start + 4, count * 2)
    return HadFile(mask, records, trailer)


def parse_iad(raw):
    """Parse an IAD member. Raises WearFormatError when it does not consume."""
    if raw[:4] != MAGIC_IAD:
        raise WearFormatError('bad IAD magic %r' % raw[:4])
    return _walk(raw, 4, len(raw))


def parse_seq(raw):
    """Parse a SEQ member: u8 columns then rows*columns bytes, exact."""
    if not raw:
        raise WearFormatError('empty SEQ')
    columns = raw[0]
    if columns == 0:
        raise WearFormatError('SEQ declares zero columns')
    if (len(raw) - 1) % columns:
        raise WearFormatError('%d bytes do not split into %d columns'
                              % (len(raw) - 1, columns))
    rows = (len(raw) - 1) // columns
    matrix = tuple(tuple(raw[1 + r * columns:1 + (r + 1) * columns])
                   for r in range(rows))
    return SeqFile(columns, matrix)


def record_blocks(words, first_header, second_header):
    """Split a record body into its two (header, table) blocks.

    Each header's last dword is its table's byte size. Returns a tuple of
    (header dwords, table entries) pairs, each table entry a tuple of the
    2 dwords the shipped files use. Raises when the blocks do not consume
    the body exactly.
    """
    blocks = []
    offset = 0
    for header_len in (first_header, second_header):
        if offset + header_len > len(words):
            raise WearFormatError('truncated block header')
        header = words[offset:offset + header_len]
        table_bytes = header[-1]
        if table_bytes % 8:
            raise WearFormatError('table size %d is not 8-byte entries'
                                  % table_bytes)
        entries = table_bytes // 8
        table_start = offset + header_len
        if table_start + entries * 2 > len(words):
            raise WearFormatError('table runs past the record body')
        table = tuple((words[table_start + 2 * i],
                       words[table_start + 2 * i + 1])
                      for i in range(entries))
        blocks.append((header, table))
        offset = table_start + entries * 2
    if offset != len(words):
        raise WearFormatError('blocks end at %d of %d dwords'
                              % (offset, len(words)))
    return tuple(blocks)


def had_blocks(record):
    """The two blocks of a HAD record."""
    return record_blocks(record.words, HAD_FIRST_HEADER, HAD_SECOND_HEADER)


def iad_blocks(record):
    """The two blocks of an IAD record."""
    return record_blocks(record.words, IAD_FIRST_HEADER, IAD_SECOND_HEADER)


def rect_words(entry):
    """One per-cell table entry as (x1, y1, x2, y2) unsigned u16 quadruple."""
    low, high = entry
    return (low & 0xffff, low >> 16, high & 0xffff, high >> 16)


def signed_rect(entry):
    """The same entry read as four int16.

    Most entries are rects inside the frame; the empty-cell entries are
    degenerate points with negative coordinates equal to (-x, -y) of the
    record header.
    """
    return tuple(v - 0x10000 if v > 0x7fff else v for v in rect_words(entry))
