"""Read-only summaries for saves in the configured authoritative game tree."""
from pathlib import Path
import re
from typing import NamedTuple

from automation.host_paths import resolve_host_path
from save_reader import SavError, load

_SLOT_RE = re.compile(r"slot([0-9]+)\.sav\Z", re.IGNORECASE)


class SaveSlot(NamedTuple):
    number: int
    file_name: str
    world_tag: str
    level_record_names: tuple[str, ...]


def configured_save_slots():
    """Read numeric slot*.sav files; expose only verified tags and record names."""
    save_dir = resolve_host_path(
        'authoritative_zlato2', must_exist=True) / 'Saves'
    if not save_dir.is_dir():
        raise FileNotFoundError('configured Saves directory is missing')

    paths = []
    for path in save_dir.iterdir():
        match = _SLOT_RE.fullmatch(path.name)
        if match and path.is_file():
            paths.append((int(match.group(1)), path))

    summaries = []
    for number, path in sorted(paths, key=lambda item: (item[0], item[1].name)):
        (world_tag, _world), records = load(path.read_bytes())
        if world_tag != b'BT_SCRN':
            raise SavError('%s has unexpected world tag %r'
                           % (path.name, world_tag))
        names = []
        for record_name, _value, payload in records:
            if payload[:8] != b'BT_PNAME':
                raise SavError('%s record %r is not BT_PNAME'
                               % (path.name, record_name))
            names.append(record_name)
        summaries.append(SaveSlot(
            number, path.name, world_tag.decode('ascii'), tuple(names)))
    return tuple(summaries)
