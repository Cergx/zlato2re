"""Write an evidence JSON and PROVE it landed.

Three times this session a script printed success, the validator passed and the commit
landed while the evidence file was unchanged. `print('ok')` proves the script ran, not
that the file changed. Use this instead of a bare write.

    from evput import put
    put(path, mutator_fn)      # mutates a dict, writes, re-reads, asserts a key
"""
import json
import pathlib


def put(path, mutate, must_have):
    """mutate(dict) -> None. Writes, re-reads from disk, asserts must_have is present."""
    p = pathlib.Path(path)
    before = set(json.loads(p.read_text(encoding='utf-8')))
    d = json.loads(p.read_text(encoding='utf-8'))
    mutate(d)
    p.write_text(json.dumps(d, ensure_ascii=False, indent=2), encoding='utf-8')
    check = json.loads(p.read_text(encoding='utf-8'))   # RE-READ, not in-memory
    missing = [m for m in must_have if not _has(check, m)]
    if missing:
        raise SystemExit(f'WRITE DID NOT LAND: {p} missing {missing}')
    added = set(check) - before
    print(f'landed: {p} (+{sorted(added) if added else "nested"})')


def _has(node, path):
    cur = node
    for part in path.split('/'):
        if not isinstance(cur, dict) or part not in cur:
            return False
        cur = cur[part]
    return True
