"""Bounded differential: CTPAX-X csxtotga DecodeLine vs replay/csx.py.

Fixture authority: configured authoritative_zlato2/Data/*.pak (levels,
engineres, persons, wear, magic). .tmp/patched is a DERIVED extraction tree used only
as a selection index; every real fixture is byte-verified (sha256) against
its PAK payload before comparison, and both the compiled C and the
transcription decode the PAK bytes, never the .tmp copy.

Two C oracles, labelled honestly:
  compiled      -- tools/csx_ctpax_harness.c compiled with the installed
                   clang (copied DecodeLine, adapted types/min macro).
                   Header/prefill wrapper is a source transcription.
  transcribed   -- independent Python transcription of the same C semantics
                   (this file, c_decode()). Used for per-opcode first-
                   divergence attribution. Labelled TRANSCRIPTION unless it
                   matches `compiled` bit-for-bit on every fixture, in
                   which case the transcription is VERIFIED against the
                   compiled copy (still external reference, not native).

replay/csx.py is NEVER modified by this tool (read-only import).

Captured per fixture: dimensions, RGBA diff count, max per-channel delta,
diff bbox, and the first semantic divergence classified as one of:
  fill-fallback, alpha-export, header-zero-prefix, op105, op106, op107,
  op108, clamping, palette-oob, short-row, word-trunc-dims.

Usage:
  python3 tools/csx_ctpax_diff.py [--out runs/csx-ctpax-<utc>] [--fixtures N]

Results: <out>/report.json (machine) + <out>/report.md (human).
Fixtures are referenced by repo-relative path + sha256 (never copied).
"""

from __future__ import annotations

import argparse
import collections
import glob
import hashlib
import json
import os
import struct
import subprocess
import sys
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, REPO)
sys.path.insert(0, os.path.join(REPO, "replay"))
from automation.host_paths import resolve_host_path  # noqa: E402
from csx import decode as replay_decode, CsxError  # noqa: E402 (read-only use)

HARNESS_SRC = os.path.join(REPO, "tools", "csx_ctpax_harness.c")
EXE = os.path.join(REPO, ".tmp", "csxrun.exe")
CORPUS_GLOB = os.path.join(REPO, ".tmp", "patched", "**", "*.csx")
MAX_AREA = 1 << 20
MAX_FILE = 1 << 20
SEED = 20261007

OP_NAMES = {105: "op105", 106: "op106", 107: "op107", 108: "op108"}


# --------------------------------------------------------------------------
# Independent Python transcription of csxtotga.c semantics.
# Status: TRANSCRIPTION (verified per-fixture against the compiled copy).
def c_decode(data: bytes):
    """Return dict(w,h,fill_idx,zero_prefix,colors,pixels) or raise CReject."""
    if len(data) < 4:
        raise CReject("truncated-colors")
    (colors,) = struct.unpack_from("<I", data, 0)
    zero_prefix = False
    off = 4
    if colors == 0:  # "some strange files": re-read count
        zero_prefix = True
        if len(data) < 8:
            raise CReject("truncated-colors2")
        (colors,) = struct.unpack_from("<I", data, 4)
        off = 8
    if len(data) < off + 4:
        raise CReject("truncated-fill")
    (filler,) = struct.unpack_from("<I", data, off)
    pal_off = off + 4
    if len(data) < pal_off + 4 * colors:
        raise CReject("truncated-palette")
    palette = [struct.unpack_from("<I", data, pal_off + 4 * i)[0]
               for i in range(colors)]
    # Fill-index search, EXACT original C logic: `filler` starts as the raw
    # fill DWORD; the loop replaces it with the palette INDEX only on DWORD
    # match; `if (filler >= colors) filler = 0` then keeps an UNMATCHED raw
    # value when it is < colors (prefill byte = that value, NOT index 0).
    # (Parent correction 2026-10-07; earlier transcription wrongly forced
    # unmatched fills to index 0 in all cases.)
    fill_idx = filler  # raw DWORD until/unless the search below matches
    for i in range(colors):
        if palette[i] == filler:
            fill_idx = i
            break
    if fill_idx >= colors:
        fill_idx = 0
    dim_off = pal_off + 4 * colors
    if len(data) < dim_off + 8:
        raise CReject("truncated-dims")
    (wi,) = struct.unpack_from("<I", data, dim_off)
    (hi,) = struct.unpack_from("<I", data, dim_off + 4)
    w, h = wi & 0xFFFF, hi & 0xFFFF  # th.Width/Height are WORD
    word_trunc = (wi != w or hi != h)
    need = 4 * (h + 1)
    line_off = dim_off + 8
    # NOTE: the C code fread()s without checking; short files just leave
    # whatever malloc returned. We refuse instead and label it.
    if len(data) < line_off + need:
        raise CReject("truncated-offsets")
    offsets = list(struct.unpack_from("<%dI" % (h + 1), data, line_off))
    payload = data[line_off + need:]
    if offsets[h] > len(payload):
        raise CReject("payload-shorter-than-offsets")
    pixels = [fill_idx] * (w * h)  # memset(u, filler, sz)
    writers = [-1] * (w * h)       # opcode that wrote each pixel (-2 prefill)
    for y in range(h):
        p = offsets[y]
        end = offsets[y + 1]
        u = y * w
        rem = w
        s = end - p
        while rem > 0 and s > 0:
            if p >= len(payload):
                break
            x = payload[p]
            p += 1
            s -= 1
            if x == 0x6B:  # literal, needs 1 more byte (C reads unchecked)
                if s <= 0 or p >= len(payload):
                    break
                pixels[u] = payload[p]
                writers[u] = 107
                p += 1
                s -= 1
                u += 1
                rem -= 1
            elif x == 0x69:  # skip one (keeps prefill)
                writers[u] = 105
                u += 1
                rem -= 1
            elif x == 0x6A:  # run: memset(u, p[0], min(rem, p[1]))
                if s < 2 or p + 1 >= len(payload):
                    break
                run = payload[p + 1] if payload[p + 1] < rem else rem
                for i in range(run):
                    pixels[u + i] = payload[p]
                    writers[u + i] = 106
                s -= 2
                p += 2
                u += run
                rem -= run
            elif x == 0x6C:  # clear run: skip min(rem, *p)
                if s < 1 or p >= len(payload):
                    break
                run = payload[p] if payload[p] < rem else rem
                for i in range(run):
                    writers[u + i] = 108
                p += 1
                s -= 1
                u += run
                rem -= run
            else:  # raw index byte, stored unchecked
                pixels[u] = x
                writers[u] = x  # >108 means default-literal path
                u += 1
                rem -= 1
    return {"w": w, "h": h, "fill_idx": fill_idx, "fill_raw": filler,
            "zero_prefix": zero_prefix,
            "colors": colors, "pixels": pixels, "writers": writers,
            "word_trunc": word_trunc}


class CReject(Exception):
    pass

PAK_ROOT = str(resolve_host_path("pak_data_dir", must_exist=True))
PAK_FOR_TOP = {"levels": "levels.pak", "engineres": "engineres.pak",
               "persons": "persons.pak", "wear": "wear.pak",
               "magic": "magic.pak"}


def pak_payload(name: str):
    """Authoritative PAK payload for a repo-relative .tmp/patched path.
    Returns (pak_file, entry_name, blob). Codec rule (verified vs
    tools/extract_pak.py + zlib): u32 codec, u32 size; codec 1 = zlib stream
    at b+8 of compressed size, codec 0 = stored bytes at b+4."""
    import zlib
    rel = name.replace("/", "\\")
    top = rel.split("\\")[0]
    pak = PAK_FOR_TOP.get(top)
    if pak is None:
        raise CReject("no authoritative PAK mapped for %s" % top)
    with open(os.path.join(PAK_ROOT, pak), "rb") as f:
        raw = f.read()
    if raw[:4] != b"PAK ":
        raise CReject("bad PAK magic in %s" % pak)
    (count,) = struct.unpack_from("<I", raw, 8)
    off = 12
    for _ in range(count):
        (nl,) = struct.unpack_from("<I", raw, off)
        off += 4
        ename = raw[off:off + nl].decode("cp1251")
        off += nl
        (a, b) = struct.unpack_from("<II", raw, off)
        off += 8
        if ename == rel:
            (codec,) = struct.unpack_from("<I", raw, b)
            (f2,) = struct.unpack_from("<I", raw, b + 4)
            if codec == 1:
                return pak, ename, zlib.decompress(raw[b + 8:b + 8 + f2])
            if codec == 0:
                return pak, ename, raw[b + 4:b + 4 + a]
            raise CReject("unknown codec %d in %s" % (codec, pak))
    raise CReject("entry %s not found in %s" % (rel, pak))


# --------------------------------------------------------------------------
def sha256(path: str) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ensure_exe(out_dir: str) -> str:
    exe = os.path.join(out_dir, "csxrun.exe")
    if os.path.exists(exe) and \
            os.path.getmtime(exe) >= os.path.getmtime(HARNESS_SRC):
        return exe
    for cc in ("clang", "cc", "gcc"):
        try:
            r = subprocess.run([cc, "-O2", "-o", exe, HARNESS_SRC],
                               capture_output=True, text=True, timeout=300)
        except (OSError, subprocess.TimeoutExpired):
            continue
        if r.returncode == 0 and os.path.exists(exe):
            return exe
    raise RuntimeError("no working C compiler (tried clang/cc/gcc)")


def run_compiled(exe: str, path: str, data: bytes):
    """Run the compiled harness on file bytes; return (header, index_bytes).
    The harness reads a path, so `data` is staged to a scratch copy beside
    the exe (run-local, never reference)."""
    import tempfile
    with tempfile.NamedTemporaryFile(suffix=".csx", dir=os.path.dirname(exe),
                                     delete=False) as t:
        t.write(data)
        tmp = t.name
    try:
        r = subprocess.run([exe, tmp], capture_output=True, timeout=120)
    finally:
        try:
            os.unlink(tmp)
        except OSError:
            pass
    if r.returncode != 0:
        raise CReject("harness-rc-%d: %s" % (r.returncode,
                                             r.stderr.decode()[:200]))
    if len(r.stdout) < 20:
        raise CReject("harness-short-stdout")
    w, h, fill_idx, zp, colors = struct.unpack_from("<5i", r.stdout, 0)
    buf = r.stdout[20:]
    if len(buf) != w * h:
        raise CReject("harness-size-mismatch %d != %dx%d"
                      % (len(buf), w, h))
    return {"w": w, "h": h, "fill_idx": fill_idx, "zero_prefix": bool(zp),
            "colors": colors}, buf




def classify_first(c, rep_pixels, pal_rgba, fill_rgba_c, fill_rgba_r,
                   reference_opaque=False):
    """First pixel divergence; optionally model the actual alpha-less TGA."""
    n = c["w"] * c["h"]
    diffs = []
    first = None
    maxd = 0
    minx = miny = 10 ** 9
    maxx = maxy = -1
    for i in range(n):
        cp = c["pixels"][i]
        # C pixel bytes >= len(palette) (unmatched raw fill, raw literal byte)
        # have no palette entry: render through the C fill colour itself.
        rgb_c = pal_rgba[cp] if 0 <= cp < len(pal_rgba) else fill_rgba_c
        if reference_opaque:
            rgb_c = rgb_c[:3] + (255,)
        rp = rep_pixels[i]
        rgb_r = pal_rgba[rp] if rp >= 0 else fill_rgba_r
        if rgb_c != rgb_r:
            if first is None:
                first = (i, rgb_c, rgb_r)
            diffs.append(i)
            for k in range(4):
                d = abs(rgb_c[k] - rgb_r[k])
                if d > maxd:
                    maxd = d
            x, y = i % c["w"], i // c["w"]
            minx = min(minx, x)
            maxx = max(maxx, x)
            miny = min(miny, y)
            maxy = max(maxy, y)
    if first is None:
        return {"ndiff": 0, "max_delta": 0, "bbox": None, "first": None}
    i, rgb_c, rgb_r = first
    wop = c["writers"][i]
    if reference_opaque and first[1][:3] == first[2][:3]:
        cls = "alpha-export"
    elif wop in (-1, 105, 108):
        # Untouched by any explicit write (initial prefill, 0x69 skip, 0x6C
        # clear-run): pure prefill disagreement = fill fallback (C prefills
        # with palette[fill_idx], replay with the fill DWORD colour).
        cls = "fill-fallback"
    elif wop == 106:
        cls = "op106"
    elif wop == 107:
        cls = "op107"
    else:
        cls = "default-literal"
    return {"ndiff": len(diffs), "max_delta": maxd,
            "bbox": [minx, miny, maxx, maxy],
            "first": {"index": i, "x": i % c["w"], "y": i // c["w"],
                      "writer": wop, "class": cls,
                      "c_rgba": list(rgb_c), "replay_rgba": list(rgb_r)}}


# --------------------------------------------------------------------------
def select_fixtures(limit: int):
    """Deterministic stratified pick over the real corpus (headers + bounded
    decodes only). Strata: masks/ordinary x small/large, transparency,
    small/mid palette, prev-pixel disagreement, op108-heavy."""
    files = sorted(glob.glob(CORPUS_GLOB, recursive=True))
    cands = []  # (path, ismask, area, colors, size)
    for f in files:
        try:
            size = os.path.getsize(f)
        except OSError:
            continue
        if size > MAX_FILE or size < 12:
            continue
        try:
            with open(f, "rb") as fh:
                head = fh.read(4 + 4 + 4 * 256 + 8)
        except OSError:
            continue
        (c0,) = struct.unpack_from("<i", head, 0)
        if c0 == 0:
            if len(head) < 8:
                continue
            (c0,) = struct.unpack_from("<i", head, 4)
            doff = 8
        else:
            doff = 4
        if c0 <= 0 or c0 > 256 or len(head) < doff + 4 + 4 * c0 + 8:
            continue
        w, h = struct.unpack_from("<ii", head, doff + 4 + 4 * c0)
        if w <= 0 or h <= 0 or w * h > MAX_AREA:
            continue
        cands.append((f, "/masks/" in f.replace("\\", "/"),
                      w * h, c0, size, w, h))
    by = collections.defaultdict(list)
    for c in cands:
        by["mask" if c[1] else "ord"].append(c)
    for k in by:
        by[k].sort(key=lambda c: c[2])

    # Bounded decode pass for behavioural strata (fill fraction, disagreement,
    # op108 presence). Deterministic: sorted order, fixed seed subsample.
    import random
    rng = random.Random(SEED)
    pool = by["mask"][:400] + by["mask"][-200:] + by["ord"][:400] + \
        by["ord"][-200:]
    scored = []
    for (f, ism, area, cc, size, w, h) in pool:
        try:
            d = open(f, "rb").read()
            a = replay_decode(d, False)
        except (OSError, CsxError):
            continue
        try:
            b = replay_decode(d, True)
            disagrees = (a.pixels != b.pixels)
        except CsxError:
            disagrees = False
        fillfrac = sum(1 for p in a.pixels if p < 0) / max(1, len(a.pixels))
        # opcode census from offset table
        (cnt,) = struct.unpack_from("<i", d, 0)
        doff = 4 if cnt != 0 else 8
        if cnt == 0:
            (cnt,) = struct.unpack_from("<i", d, 4)
        noff = doff + 4 + 4 * cnt + 8
        no = h + 1
        offs = struct.unpack_from("<%di" % no, d, noff)
        pay = d[noff + 4 * no:]
        ops = collections.Counter()
        for y in range(h):
            for bi in range(offs[y], offs[y + 1]):
                if bi < len(pay):
                    ops[pay[bi]] += 1
        scored.append({"path": f, "mask": ism, "area": area, "colors": cc,
                       "size": size, "w": w, "h": h, "fillfrac": fillfrac,
                       "disagrees": disagrees, "has108": ops.get(108, 0) > 0,
                       "has107": 107 in ops})

    pick = []
    seen = set()

    def take(items, n, stratum):
        for s in items:
            if s["path"] not in seen:
                seen.add(s["path"])
                pick.append(s)
                if len([p for p in pick if p.get("stratum") == stratum]) >= n:
                    break

    def tag(items, name):
        for s in items:
            s["stratum"] = name
        return items

    masks = [s for s in scored if s["mask"]]
    ords = [s for s in scored if not s["mask"]]
    take(tag(sorted(masks, key=lambda s: s["area"])[:50], "small-mask"),
         3, "small-mask")
    take(tag(sorted(masks, key=lambda s: -s["area"])[:50], "large-mask"),
         3, "large-mask")
    take(tag(sorted(ords, key=lambda s: s["area"])[:50], "small-ordinary"),
         3, "small-ordinary")
    take(tag(sorted(ords, key=lambda s: -s["area"])[:50], "large-ordinary"),
         3, "large-ordinary")
    take(tag(sorted(scored, key=lambda s: -s["fillfrac"])[:50],
                   "transparent"), 3, "transparent")
    take(tag([s for s in scored if s["colors"] <= 9], "small-palette"),
         3, "small-palette")
    take(tag([s for s in scored if 100 <= s["colors"] <= 220],
             "mid-palette"), 3, "mid-palette")
    take(tag([s for s in scored if s["disagrees"]], "prev-pixel-disagree"),
         4, "prev-pixel-disagree")
    take(tag([s for s in scored if s["has107"]][:10], "op107-present"),
         2, "op107-present")
    # fill-fallback + zero-prefix need a header re-read; rare/absent
    extra = {"zero-prefix": [], "fill-fallback": []}
    for f in files:
        if len(extra["zero-prefix"]) >= 2 \
                and len(extra["fill-fallback"]) >= 2:
            break
        try:
            d = open(f, "rb").read()
        except OSError:
            continue
        if len(d) < 8:
            continue
        (c0,) = struct.unpack_from("<i", d, 0)
        if c0 == 0 and len(extra["zero-prefix"]) < 2:
            extra["zero-prefix"].append(f)
        doff = 4
        cc = c0
        if c0 == 0:
            (cc,) = struct.unpack_from("<i", d, 4)
            doff = 8
        if cc <= 0 or cc > 256 or len(d) < doff + 4 + 4 * cc + 8:
            continue
        fill = d[doff:doff + 4]
        pals = {d[doff + 4 + 4 * i:doff + 8 + 4 * i] for i in range(cc)}
        w, h = struct.unpack_from("<ii", d, doff + 4 + 4 * cc)
        if w <= 0 or h <= 0 or w * h > MAX_AREA or len(d) > MAX_FILE:
            continue
        if bytes(fill) not in [bytes(p) for p in pals] and \
                len(extra["fill-fallback"]) < 2 and f not in seen:
            extra["fill-fallback"].append(f)
    for name, flist in extra.items():
        for f in flist:
            if f not in seen:
                seen.add(f)
                d = open(f, "rb").read()
                (cc,) = struct.unpack_from("<i", d, 0)
                doff = 4
                if cc == 0:
                    (cc,) = struct.unpack_from("<i", d, 4)
                    doff = 8
                w, h = struct.unpack_from("<ii", d, doff + 4 + 4 * cc)
                pick.append({"path": f, "mask": "/masks/" in f,
                             "area": w * h, "colors": cc,
                             "size": os.path.getsize(f), "w": w, "h": h,
                             "fillfrac": -1.0, "disagrees": False,
                             "has108": False, "has107": False,
                             "stratum": name})
    if limit > 0:
        # keep stratum balance: round-robin by stratum
        groups = collections.OrderedDict()
        for s in pick:
            groups.setdefault(s["stratum"], []).append(s)
        pick = []
        i = 0
        while len(pick) < limit and any(len(v) > i for v in groups.values()):
            for v in groups.values():
                if len(v) > i and len(pick) < limit:
                    pick.append(v[i])
            i += 1
    return pick


def synthetic_raw_fill_control(out_dir: str):
    """Discriminating control for the unmatched-fill rule: colors=2, fill
    DWORD=1 (no palette DWORD match, but 1 < colors). Original C prefills
    byte 1; the naive transcription (fill_idx=0 always) prefills byte 0.
    Written into the run dir (project-local synthetic, not corpus)."""
    pal0, pal1 = 0x111111AA, 0x222222BB
    blob = struct.pack("<I", 2) + struct.pack("<I", 1)
    blob += struct.pack("<II", pal0, pal1)
    blob += struct.pack("<ii", 2, 1) + struct.pack("<ii", 0, 2)
    blob += bytes([0x69, 0x69])
    path = os.path.join(out_dir, "synthetic_rawfill1.csx")
    with open(path, "wb") as f:
        f.write(blob)
    return {"path": path, "mask": False, "area": 2, "colors": 2,
            "size": len(blob), "w": 2, "h": 1, "fillfrac": 1.0,
            "disagrees": False, "has108": False, "has107": False,
            "stratum": "synthetic-rawfill-unmatched-low"}



# --------------------------------------------------------------------------
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="")
    ap.add_argument("--fixtures", type=int, default=28)
    ap.add_argument("--no-compile", action="store_true",
                    help="skip compiled oracle, transcription only")
    args = ap.parse_args()

    ts = time.strftime("%Y%m%dT%H%M%SZ", time.gmtime())
    out = os.path.realpath(args.out or os.path.join(
        REPO, "runs", "csx-ctpax-%s" % ts))
    repo = os.path.realpath(REPO)
    reference = os.path.realpath(os.path.join(REPO, "reference"))
    if os.path.commonpath([repo, out]) != repo or \
            os.path.commonpath([reference, out]) == reference:
        ap.error("--out must stay inside the project and outside reference/")
    os.makedirs(out, exist_ok=True)

    exe = None if args.no_compile else ensure_exe(out)
    fixtures = select_fixtures(args.fixtures)
    fixtures.append(synthetic_raw_fill_control(out))

    results = []
    transcription_ok = 0
    for s in fixtures:
        rel = os.path.relpath(s["path"], REPO).replace("\\", "/")
        rec = {"file": rel, "sha256": sha256(s["path"]),
               "stratum": s["stratum"], "w": s["w"], "h": s["h"],
               "colors": s["colors"], "size": s["size"],
               "fillfrac_replay": s["fillfrac"],
               "prev_pixel_disagrees": s["disagrees"]}
        d = open(s["path"], "rb").read()
        # --- lineage: byte-verify against the authoritative PAK entry.
        # .tmp/patched is a derived extraction tree, NOT the authority;
        # every real fixture states its PAK lineage explicitly.
        blob = None  # authoritative PAK bytes; None for synthetic controls
        if s["stratum"].startswith("synthetic-"):
            rec["lineage"] = "synthetic control in run dir (not corpus)"
        else:
            try:
                pak, ename, blob = pak_payload(
                    os.path.relpath(s["path"], os.path.join(REPO, ".tmp",
                                                           "patched")))
                ok = hashlib.sha256(blob).hexdigest() == rec["sha256"]
                rec["lineage"] = "%s:%s byte-match=%s" % (pak, ename, ok)
                if not ok:
                    rec["c_status"] = ("lineage-mismatch: .tmp/patched "
                                       "bytes != PAK payload; fixture "
                                       "excluded from differential")
                    results.append(rec)
                    continue
            except CReject as e:
                rec["lineage"] = "UNVERIFIED: %s" % e
                rec["c_status"] = ("lineage-unverified; fixture excluded "
                                   "from differential")
                results.append(rec)
                continue
        # --- C side: transcription + (optionally) compiled copy
        try:
            c = c_decode(d)
        except CReject as e:
            rec["c_status"] = "reject: %s" % e
            results.append(rec)
            continue
        if s["stratum"] == "synthetic-rawfill-unmatched-low":
            assert c["fill_idx"] == 1 and c["pixels"] == [1, 1], \
                "unmatched low fill must retain its raw palette index"
        rec["c_fill_idx"] = c["fill_idx"]
        rec["c_fill_raw"] = c["fill_raw"]
        rec["c_zero_prefix"] = c["zero_prefix"]
        rec["c_word_trunc"] = c["word_trunc"]
        if exe is not None:
            try:
                # Compiled C runs on the AUTHORITATIVE PAK bytes (or the
                # synthetic control bytes), never on the .tmp/patched copy,
                # so mutual agreement cannot launder a patched-tree edit.
                cbytes = (d if s["stratum"].startswith("synthetic-")
                          else blob)
                hdr, buf = run_compiled(exe, s["path"], cbytes)
                match = (hdr["w"] == c["w"] and hdr["h"] == c["h"]
                         and hdr["fill_idx"] == c["fill_idx"]
                         and hdr["colors"] == c["colors"]
                         and bytes(buf) == bytes(c["pixels"]))
                rec["compiled_match"] = match
                rec["compiled_header"] = hdr
                rec["compiled_input"] = ("synthetic control bytes"
                                         if s["stratum"].startswith(
                                             "synthetic-")
                                         else "authoritative PAK bytes")
                transcription_ok += bool(match)
            except CReject as e:
                rec["compiled_match"] = False
                rec["compiled_note"] = str(e)
        # --- replay side (TS default, the port's native-candidate reading)
        try:
            r = replay_decode(d, False)
        except CsxError as e:
            rec["replay_status"] = "CsxError: %s" % e
            # first-divergence class from the rejection itself
            msg = str(e)
            if "palette count" in msg:
                rec["first_divergence_class"] = "header-zero-prefix"
            elif "zero-length run" in msg:
                rec["first_divergence_class"] = "clamping"
            elif "literal" in msg and ">=" in msg:
                rec["first_divergence_class"] = "palette-oob"
            elif "run colour" in msg or "literal %d" % 0 in msg:
                rec["first_divergence_class"] = "palette-oob"
            elif "decoded" in msg:
                rec["first_divergence_class"] = "short-row"
            elif "offset" in msg or "monotonic" in msg:
                rec["first_divergence_class"] = "header-offsets"
            else:
                rec["first_divergence_class"] = "replay-reject:" + msg[:60]
            results.append(rec)
            continue
        rec["dims_match"] = (r.width == c["w"] and r.height == c["h"])
        # RGBA tables under the shared-lineage 255-a convention (normalization,
        # NOT alpha proof: real .tga output is opaque, see report §alpha).
        # Raw C fill needs the fill DWORD's own bytes (B,G,R,A), not a palette
        # row, when fill_idx is an unmatched raw value >= len(palette).
        pal_rgba = [(p[2], p[1], p[0], 255 - p[3]) for p in r.palette]
        fill_rgba_r = (r.fill[2], r.fill[1], r.fill[0], 255 - r.fill[3])
        fb, fg, fr, fa = struct.unpack("<4B", struct.pack("<I", c["fill_raw"]))
        fill_rgba_c_raw = (fr, fg, fb, 255 - fa)
        if c["fill_idx"] < len(pal_rgba):
            p = r.palette[c["fill_idx"]]
            fill_rgba_c = (p[2], p[1], p[0], 255 - p[3])
        else:
            fill_rgba_c = fill_rgba_c_raw
        div = classify_first(c, r.pixels, pal_rgba, fill_rgba_c, fill_rgba_r)
        rec.update({"ndiff": div["ndiff"], "max_delta": div["max_delta"],
                    "bbox": div["bbox"], "first": div["first"]})
        rec["tga_export_rgba"] = classify_first(
            c, r.pixels, pal_rgba, fill_rgba_c, fill_rgba_r,
            reference_opaque=True)
        rec["first_divergence_class"] = \
            div["first"]["class"] if div["first"] else "none-identical"
        # C# variant (prev-pixel) for context only
        try:
            b = replay_decode(d, True)
            rec["cs_variant_differs_from_ts"] = (b.pixels != r.pixels)
        except CsxError as e:
            rec["cs_variant_differs_from_ts"] = "CsxError: %s" % e
        results.append(rec)

    summary = {
        "tool": "tools/csx_ctpax_diff.py",
        "harness": "tools/csx_ctpax_harness.c",
        "reference": "reference/external/gltools/csxtotga.c "
                     "(CTPAX-X Team 2014; EXTERNAL reference only, "
                     "never executed, never modified)",
        "compiled_oracle": None if exe is None else os.path.relpath(
            exe, REPO).replace("\\", "/"),
        "transcription_status": "TRANSCRIPTION-INTO-HARNESS; "
            "bit-verified vs compiled copy on %d/%d decoded fixtures"
            % (transcription_ok,
               sum(1 for r in results if "c_fill_idx" in r)),
        "n_fixtures": len(results),
        "identical": sum(1 for r in results
                         if r.get("first_divergence_class")
                         == "none-identical"),
        "tga_export_identical": sum(
            r.get("tga_export_rgba", {}).get("ndiff") == 0 for r in results),
        "by_class": dict(collections.Counter(
            r.get("first_divergence_class", "no-c-decode")
            for r in results)),
        "strata": dict(collections.Counter(r["stratum"] for r in results)),
    }
    with open(os.path.join(out, "report.json"), "w") as f:
        json.dump({"summary": summary, "fixtures": results}, f, indent=1)
    lines = ["# CSX CTPAX-X differential", "",
             "Reference: `reference/external/gltools/csxtotga.c` "
             "(CTPAX-X Team 2014) -- EXTERNAL AGREEMENT ONLY, never native "
             "proof. Prebuilt `csxtotga.exe` never executed; DecodeLine "
             "copied/adapted loop compiled from `tools/csx_ctpax_harness.c`.",
             "",
             "Transcription: %s" % summary["transcription_status"], "",
             "Fixtures: %d, identical RGBA: %d" % (summary["n_fixtures"],
                                                   summary["identical"]),
             "By first-divergence class: %s" % summary["by_class"],
             "Strata: %s" % summary["strata"], "",
             "## Alpha export (static reading, no execution)",
             "csxtotga's TGA writer emits `fwrite(&palette[i], 3, 1)` -- the ",
             "stored 4th byte is DROPPED on export, so its real .tga output is ",
             "OPAQUE (no alpha channel). replay/csx.py instead NORMALIZES to ",
             "RGBA with the shared-lineage `255 - stored` inversion -- that ",
             "is a normalization using the current alpha convention, NOT an ",
             "independent alpha proof. The per-fixture ndiff/max_delta above ",
             "compare INDEX buffers rendered to RGBA under that convention.",
             "Each fixture's `tga_export_rgba` also measures the actual opaque",
             "TGA-export-vs-port RGBA difference, including alpha.",
             "",
             "## Fixtures (first divergence)", ""]
    for r in results:
        f = r.get("first") or {}
        lines.append(
            "- [%s] `%s` %dx%d colors=%d ndiff=%s maxd=%s class=%s%s" % (
                r["stratum"], r["file"], r["w"], r["h"], r["colors"],
                r.get("ndiff", "-"), r.get("max_delta", "-"),
                r.get("first_divergence_class", "?"),
                (" @(%d,%d) writer=%s C=%s replay=%s"
                 % (f.get("x"), f.get("y"), f.get("writer"),
                    f.get("c_rgba"), f.get("replay_rgba")) if f else "")))
    with open(os.path.join(out, "report.md"), "w") as f:
        f.write("\n".join(lines) + "\n")
    print("fixtures: %d  identical: %d  classes: %s"
          % (summary["n_fixtures"], summary["identical"],
             summary["by_class"]))
    print("transcription bit-match: %s" % summary["transcription_status"])
    print("wrote %s" % out)
    decoded = [r for r in results if "c_fill_idx" in r]
    return 0 if decoded and (exe is None or all(
        r.get("compiled_match") is True for r in decoded)) else 1


if __name__ == "__main__":
    sys.exit(main())
