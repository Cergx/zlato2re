"""Read GoldenLand's client message history without focus, input or a debugger."""
from __future__ import annotations

import argparse
from contextlib import contextmanager
import ctypes as C
import ctypes.wintypes as W
from dataclasses import dataclass
import json
import math
from pathlib import Path
import re
import struct
import time

from automation.goldenctl import _api, _modules, process_rows
from automation.host_paths import is_within, resolve_host_path

# Client.dll fbf213b4…, message writer 0x12098348. See evidence/product-iteration-840.json.
CLIENT_SHA256 = "fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16"
OWNER_RVA = 0x110D9C
VTABLE_RVA = 0x12DA78
RING_OFFSET, SLOT_SIZE, LINE_SIZE, CAPACITY = 0x10, 0x210, 0x108, 40
HEAD_OFFSET, COUNT_OFFSET = 0x54A0, 0x54B4
OBJECT_BYTES = COUNT_OFFSET + 4

MISS = re.compile(r"^(.+?) промахивается( и теряет ход)?[.!]?$", re.IGNORECASE)
DAMAGE = re.compile(r"^(.+?) наносит (.+?) (\d+) пункт(?:ов|а)? повреждений[.!]?$", re.IGNORECASE)
PARRY = re.compile(r"^(.+?) отражает атаку[.!]?$", re.IGNORECASE)
MAGIC = re.compile(r"^(.+?) применяет магию (.+)$", re.IGNORECASE)
DEATH = re.compile(r"^(.+?) умирает[.!]?$", re.IGNORECASE)


@dataclass(frozen=True)
class History:
    owner: int
    head: int
    rows: tuple[tuple[int, tuple[str, ...]], ...]


def _u32(data, offset=0):
    return struct.unpack_from("<I", data, offset)[0]


def _line(data, offset):
    length = _u32(data, offset)
    if length > LINE_SIZE - 5:
        raise ValueError(f"message length {length} exceeds the client record")
    start = offset + 4
    end = start + length
    if data[end] != 0 or b"\0" in data[start:end]:
        raise ValueError("message length and terminator disagree")
    return data[start:end].decode("cp1251")


def decode_history(blob, owner, client_base):
    if len(blob) != OBJECT_BYTES or _u32(blob) != client_base + VTABLE_RVA:
        raise ValueError("unexpected client message object")
    head, count = _u32(blob, HEAD_OFFSET), _u32(blob, COUNT_OFFSET)
    if count > CAPACITY or (count and head >= CAPACITY):
        raise ValueError(f"invalid client message ring head/count: {head}/{count}")
    rows = []
    for index in range(count):
        slot = (head - count + 1 + index) % CAPACITY
        offset = RING_OFFSET + slot * SLOT_SIZE
        lines = tuple(filter(None, (_line(blob, offset), _line(blob, offset + LINE_SIZE))))
        if not lines:
            raise ValueError(f"empty active message slot {slot}")
        rows.append((slot, lines))
    return History(owner, head if count else -1, tuple(rows))


def describe(row):
    slot, lines = row
    text = " ".join(" ".join(lines).split())
    entry = {"slot": slot, "text": text, "kind": "message"}
    if match := MISS.fullmatch(text):
        entry.update(kind="miss", attacker=match[1], target=None, lost_turn=bool(match[2]))
    elif match := DAMAGE.fullmatch(text):
        entry.update(kind="damage", attacker=match[1], target=match[2], amount=int(match[3]))
    elif match := PARRY.fullmatch(text):
        entry.update(kind="parry", attacker=None, defender=match[1])
    elif match := DEATH.fullmatch(text):
        entry.update(kind="death", actor=match[1])
    elif match := MAGIC.fullmatch(text):
        entry.update(kind="spell", caster=match[1], spell=match[2])
    return entry


def appended(before, after):
    """Keep repeated lines in different slots. Refuse a delta if overlap is lost."""
    if before == after:
        return ()
    if before.owner != after.owner or len(after.rows) < len(before.rows):
        raise ValueError("message history reset during watch")
    if not before.rows:
        return after.rows
    advance = (after.head - before.head) % CAPACITY
    overlap = len(after.rows) - advance
    if not 0 < overlap <= len(before.rows) or advance == 0 or before.rows[-overlap:] != after.rows[:overlap]:
        raise ValueError("message history overlap was lost during watch")
    return after.rows[overlap:]


@contextmanager
def game_reader(pid=None):
    executable = resolve_host_path("runtime_game_executable")
    if not is_within(executable, resolve_host_path("runtime_work")):
        raise ValueError("game executable is outside the disposable work directory")
    candidates = [row["pid"] for row in process_rows() if row["executable_path"]
                  and Path(row["executable_path"]).resolve() == executable
                  and (pid is None or row["pid"] == pid)]
    if len(candidates) != 1:
        raise RuntimeError(f"expected one identified disposable game process, found {len(candidates)}")
    pid = candidates[0]
    k = _api()
    k.ReadProcessMemory.argtypes = [W.HANDLE, C.c_void_p, C.c_void_p, C.c_size_t, C.POINTER(C.c_size_t)]
    k.ReadProcessMemory.restype = W.BOOL
    handle = k.OpenProcess(0x410, False, pid)  # QUERY_INFORMATION | VM_READ
    if not handle:
        raise C.WinError(C.get_last_error())
    try:
        name = C.create_unicode_buffer(32768)
        size = W.DWORD(len(name))
        if not k.QueryFullProcessImageNameW(handle, 0, name, C.byref(size)) or Path(name.value).resolve() != executable:
            raise RuntimeError("game process image changed")
        clients = [m for m in _modules(k, pid) if m["name"].casefold() == "client.dll"]
        if (len(clients) != 1 or Path(clients[0]["path"]).resolve() != executable.with_name("Client.dll").resolve()
                or clients[0].get("file_sha256") != CLIENT_SHA256):
            raise RuntimeError("unrecognized Client.dll build; refusing to decode message memory")
        client_base = int(clients[0]["base"], 16)

        def read(address, length):
            if not 0x10000 <= address <= 0xFFFFFFFF - length + 1:
                raise ValueError(f"invalid 32-bit read address {address:#x}")
            buffer, got = C.create_string_buffer(length), C.c_size_t()
            if not k.ReadProcessMemory(handle, address, buffer, length, C.byref(got)) or got.value != length:
                raise OSError(f"incomplete game read at {address:#x}: {got.value}/{length}")
            return buffer.raw

        yield pid, client_base, read
    finally:
        k.CloseHandle(handle)


def snapshot(read, client_base):
    pointer = client_base + OWNER_RVA
    last_error = None
    for _ in range(3):
        address = _u32(read(pointer, 4))
        if address == 0:
            raise RuntimeError("client message history is not initialized")
        try:
            before = decode_history(read(address, OBJECT_BYTES), address, client_base)
            after = decode_history(read(address, OBJECT_BYTES), address, client_base)
        except (OSError, ValueError) as exc:
            last_error = exc
            continue
        if before == after and _u32(read(pointer, 4)) == address:
            return after
    if last_error is not None:
        raise RuntimeError(f"client message history could not be decoded: {last_error}") from last_error
    raise RuntimeError("client message history changed during the read")


def read_log(*, pid=None, limit=15, watch=0.0):
    if not 1 <= limit <= CAPACITY or not math.isfinite(watch) or not 0 <= watch <= 20:
        raise ValueError("limit must be 1..40 and watch must be 0..20 seconds")
    with game_reader(pid) as (pid, base, read):
        previous = snapshot(read, base)
        result = {"status": "ok", "pid": pid, "source": "client_message_history"}
        if watch == 0:
            rows = previous.rows
        else:
            rows = []
            deadline = time.monotonic() + watch
            while (remaining := deadline - time.monotonic()) > 0:
                time.sleep(min(0.25, remaining))
                current = snapshot(read, base)
                try:
                    rows.extend(appended(previous, current))
                except ValueError as exc:
                    result.update(status="partial", reason=str(exc))
                    break
                previous = current
        result.update(history_size=len(previous.rows), observed=len(rows), truncated=len(rows) > limit,
                      watch_s=watch, messages=[describe(row) for row in rows[-limit:]])
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--pid", type=int)
    parser.add_argument("--limit", type=int, default=15)
    parser.add_argument("--watch", type=float, default=0.0, help="collect new messages for up to 20 seconds")
    args = parser.parse_args()
    try:
        result = read_log(pid=args.pid, limit=args.limit, watch=args.watch)
    except (OSError, RuntimeError, ValueError) as exc:
        result = {"status": "refused", "reason": str(exc)}
    print(json.dumps(result, ensure_ascii=True))
    return 0 if result["status"] == "ok" else 2


if __name__ == "__main__":
    raise SystemExit(main())
