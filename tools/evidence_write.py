"""Verified evidence writer.

The stray-paren `write_text` typo cost three commits this session, and the
helper printed "recorded" on two runs that wrote NOTHING. This module removes
both failure modes:

  * `put()` does the json.dumps + write on separate lines
  * every write is READ BACK and the key asserted present before returning
  * a failed write raises instead of reporting success
"""
import json
import pathlib

DEFAULT = 'evidence/client-dialogue-cs-20261004.json'


def _walk(node, path):
    """Return the container dict for a dotted path, creating nothing."""
    cur = node
    for part in path.split('.'):
        if not isinstance(cur, dict):
            raise TypeError('path segment %r is %s, not dict' % (part, type(cur).__name__))
        if part not in cur:
            raise KeyError('missing key %r at %r' % (part, path))
        cur = cur[part]
    return cur


def put(key_path, value, path=DEFAULT):
    """Set key_path to value, write, then read back and assert it landed."""
    p = pathlib.Path(path)
    doc = json.loads(p.read_text(encoding='utf-8'))
    parent_path, _, leaf = key_path.rpartition('.')
    parent = _walk(doc, parent_path) if parent_path else doc
    parent[leaf] = value

    payload = json.dumps(doc, ensure_ascii=False, indent=2)
    p.write_text(payload, encoding='utf-8')

    check = json.loads(p.read_text(encoding='utf-8'))
    got = _walk(check, key_path) if '.' in key_path else check[key_path]
    if got != value:
        raise AssertionError('write did not persist at %r' % key_path)
    return True


def get(key_path, path=DEFAULT):
    """Read a dotted key path, or raise if absent."""
    doc = json.loads(pathlib.Path(path).read_text(encoding='utf-8'))
    return _walk(doc, key_path) if '.' in key_path else doc[key_path]


def has(key_path, path=DEFAULT):
    try:
        get(key_path, path)
        return True
    except (KeyError, TypeError):
        return False