"""Create/reset isolated GoldenLand and DXWnd copies within the project."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil

from automation.host_paths import (
    ROOT,
    assert_writable_target,
    project_relative,
    resolve_host_path,
)

BASE = resolve_host_path("runtime_base")
WORK = resolve_host_path("runtime_work")
GAME_SOURCE = resolve_host_path("authoritative_zlato2")
DXWND_SOURCE = resolve_host_path("authoritative_dxwnd")


def _runtime_dirs(destination=None):
    dest = resolve_host_path("runtime_disposable") if destination is None else destination
    dest = assert_writable_target(dest, label="runtime disposable root")
    return dest, dest / "base", dest / "work"


def digest(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def tree_hashes(root):
    result = {}
    for folder, dirs, files in os.walk(root, followlinks=False):
        for name in dirs + files:
            p = Path(folder) / name
            if getattr(p.lstat(), "st_file_attributes", 0) & 0x400:
                raise RuntimeError(f"unexpected reparse point: {p}")
        for name in files:
            p = Path(folder) / name
            result[p.relative_to(root).as_posix()] = digest(p)
    return result


def copy_verified(source, destination):
    shutil.copytree(source, destination)
    source_hashes = tree_hashes(source)
    if source_hashes != tree_hashes(destination):
        raise RuntimeError(f"copy hash mismatch: {source} -> {destination}")
    return source_hashes


def _remove_work_version_dll(game_root):
    target = assert_writable_target(game_root, label="disposable work/game")
    removed = []
    for folder, dirs, files in os.walk(target, followlinks=False):
        for name in dirs + files:
            path = Path(folder) / name
            attributes = getattr(path.lstat(), "st_file_attributes", 0)
            if path.is_symlink() or attributes & 0x400:
                raise RuntimeError(f"unexpected reparse point: {path}")
        for name in files:
            if name.casefold() == "version.dll":
                path = assert_writable_target(Path(folder) / name,
                                              label="disposable work/game version.dll")
                path.unlink()
                removed.append(path.relative_to(target).as_posix())
    return sorted(removed)


def _tree_bytes(root):
    total = 0
    for folder, dirs, files in os.walk(root, followlinks=False):
        for name in files:
            p = Path(folder) / name
            attributes = getattr(p.lstat(), "st_file_attributes", 0)
            if p.is_symlink() or attributes & 0x400:
                raise RuntimeError(f"unexpected reparse point: {p}")
            total += p.stat().st_size
    return total


def require_free_space(destination, required_bytes, reserve_bytes=256 * 1024 * 1024):
    """Fail before creating a full copy when the target volume cannot hold it.

    The caller passes the measured size of every tree it is about to write;
    the check adds a fixed reserve so a nearly-full volume cannot leave a
    half-prepared baseline. A refusal is a recorded blocker, not permission
    to create a partial copy.
    """
    destination = Path(destination)
    probe = destination if destination.exists() else destination.parent
    usage = shutil.disk_usage(probe)
    needed = int(required_bytes) + int(reserve_bytes)
    if usage.free < needed:
        raise RuntimeError(
            "insufficient free space for a full copy: free %d bytes, "
            "required %d bytes (copy %d + reserve %d); remove only "
            "explicitly accounted reproducible copies first, or record the "
            "blocker" % (usage.free, needed, required_bytes, reserve_bytes))
    return {"free": usage.free, "required": needed}



def _authoritative_resources(authoritative):
    source = (resolve_host_path("authoritative_zlato2", must_exist=True)
              if authoritative is None else Path(authoritative))
    # Saves, screenshots and bug reports are user data, never reproducible
    # game resources: a byte-identical copy of a save must still be kept.
    skipped_trees = {"saves", "screenshots", "bugreport"}
    resources = set()
    for folder, dirs, files in os.walk(source, followlinks=False):
        dirs[:] = [name for name in dirs if name.casefold() not in skipped_trees]
        for name in files:
            p = Path(folder) / name
            attributes = getattr(p.lstat(), "st_file_attributes", 0)
            if p.is_symlink() or attributes & 0x400:
                raise RuntimeError(f"unexpected reparse point: {p}")
            resources.add((name.casefold(), digest(p)))
    return resources


def _normalised(path):
    return Path(os.path.abspath(path)).as_posix().casefold()


def _accounted_index(accounted):
    """Explicit per-file accounting: path -> {check, finished, purpose}.

    A bare string is a check id and therefore does NOT confirm the check
    finished; only an explicit ``finished: True`` record does.
    """
    index = {}
    for key, record in (accounted or {}).items():
        if isinstance(record, str):
            record = {"check": record, "finished": False}
        index[_normalised(key)] = dict(record)
    return index


def prune_reproducible_game_files(root, authoritative=None, apply=False,
                                  tracked=(), accounted=None, active=()):
    """List or remove accounted, reproducible copies of authoritative game files.

    Every removal needs ALL of: an explicit ``accounted`` entry for the exact
    file with a non-empty ``check`` and ``finished is True``, a path inside
    project-writable ``root``, an authoritative basename with a byte-identical
    digest, ``st_nlink == 1`` and no Git tracking. A file whose purpose is
    unknown, whose check is unfinished, or that lies under an ``active`` root
    is kept and reported. Reparse points are never traversed; hardlinks and
    tracked files are reported. ``apply`` re-reads the digest immediately
    before unlinking. Reports, logs, screenshots, manifests, saves, unique
    fixtures and modified resources never match and are therefore preserved.
    Without accounting nothing is removed.
    """
    root = assert_writable_target(root, label="cleanup root")
    resolved = Path(os.path.abspath(root))
    for protected in (Path(os.path.abspath(BASE)), Path(os.path.abspath(WORK))):
        if resolved == protected or protected.is_relative_to(resolved):
            raise RuntimeError(
                "refusing cleanup of the required disposable runtime: %s" % root)
    resources = _authoritative_resources(authoritative)
    resource_names = {name for name, _digest in resources}
    tracked = {str(item).replace("\\", "/") for item in tracked}
    accounting = _accounted_index(accounted)
    active_roots = [Path(os.path.abspath(item)) for item in active]
    candidates = []
    skipped = []
    unaccounted = []
    for folder, dirs, files in os.walk(root, followlinks=False):
        kept_dirs = []
        for name in dirs:
            p = Path(folder) / name
            attributes = getattr(p.lstat(), "st_file_attributes", 0)
            if p.is_symlink() or attributes & 0x400:
                skipped.append({"path": p.as_posix(), "reason": "reparse-point"})
                continue
            kept_dirs.append(name)
        dirs[:] = kept_dirs
        for name in files:
            p = Path(folder) / name
            attributes = getattr(p.lstat(), "st_file_attributes", 0)
            if p.is_symlink() or attributes & 0x400:
                skipped.append({"path": p.as_posix(), "reason": "reparse-point"})
                continue
            relative = p.relative_to(ROOT).as_posix()
            if relative in tracked:
                skipped.append({"path": p.as_posix(), "reason": "git-tracked"})
                continue
            if p.stat().st_nlink > 1:
                skipped.append({"path": p.as_posix(), "reason": "hardlink"})
                continue
            if name.casefold() not in resource_names:
                continue
            try:
                if (name.casefold(), digest(p)) not in resources:
                    continue
            except OSError as error:
                skipped.append({"path": p.as_posix(), "reason": str(error)})
                continue
            item = {"path": p.as_posix(), "bytes": p.stat().st_size}
            record = accounting.get(_normalised(p))
            if record is None:
                unaccounted.append({**item, "reason": "unaccounted"})
                continue
            if not str(record.get("check") or "").strip():
                skipped.append({**item, "reason": "unknown-purpose"})
                continue
            if record.get("finished") is not True:
                skipped.append({**item, "reason": "check-not-finished",
                                "check": record.get("check")})
                continue
            if any(Path(os.path.abspath(p)).is_relative_to(base)
                   for base in active_roots):
                skipped.append({**item, "reason": "check-active",
                                "check": record.get("check")})
                continue
            item["check"] = record.get("check")
            candidates.append(item)
    removed = []
    if apply:
        for item in candidates:
            p = Path(item["path"])
            target = assert_writable_target(p, label="reproducible game file")
            if (p.name.casefold(), digest(target)) not in resources:
                skipped.append({"path": p.as_posix(), "reason": "hash-changed"})
                continue
            target.unlink()
            removed.append(item)
    return {"root": root.as_posix(), "candidates": candidates,
            "removed": removed, "skipped": skipped,
            "unaccounted": unaccounted,
            "candidate_bytes": sum(item["bytes"] for item in candidates),
            "removed_bytes": sum(item["bytes"] for item in removed)}


def private_profile(dxwnd, game):
    profile = dxwnd / "dxwnd.ini"
    lines = profile.read_text(encoding="mbcs").splitlines()
    values = {"exepath": str(game) + "\\", "path0": str(game / "GoldenLand.exe"),
              "startfolder0": str(game)}
    for key, value in values.items():
        indexes = [i for i, line in enumerate(lines) if line.startswith(key + "=")]
        if len(indexes) != 1:
            raise RuntimeError(f"expected one {key} in private DXWnd profile, found {len(indexes)}")
        lines[indexes[0]] = key + "=" + value
    profile.write_text("\r\n".join(lines) + "\r\n", encoding="mbcs", newline="")


def prepare(destination=None):
    dest, base, work = _runtime_dirs(destination)
    if dest.exists():
        raise FileExistsError(f"{dest} exists; reset it or choose another destination")
    game_source = resolve_host_path("authoritative_zlato2", must_exist=True)
    dxwnd_source = resolve_host_path("authoritative_dxwnd", must_exist=True)
    if not game_source.is_dir() or not dxwnd_source.is_dir():
        raise FileNotFoundError("configured game or DXWnd input is not a directory")
    # base + work copies, plus the DXWnd trees, before anything is written.
    require_free_space(
        dest, 2 * (_tree_bytes(game_source) + _tree_bytes(dxwnd_source)))
    try:
        base.mkdir(parents=True)
        game_hashes = copy_verified(game_source, base / "game")
        dxwnd_hashes = copy_verified(dxwnd_source, base / "dxwnd")
        work.mkdir(parents=True)
        shutil.copytree(base / "game", work / "game")
        excluded_work_game_files = _remove_work_version_dll(work / "game")
        shutil.copytree(base / "dxwnd", work / "dxwnd")
        private_profile(work / "dxwnd", work / "game")
        metadata = {
            "source_roots": {
                "game": project_relative(game_source),
                "dxwnd": project_relative(dxwnd_source),
            },
            "source_keys": {
                "game": "authoritative_zlato2",
                "dxwnd": "authoritative_dxwnd",
            },
            "source_files": {"game": game_hashes, "dxwnd": dxwnd_hashes},
            "game_original_hashes": game_hashes,
            "dxwnd_original_hashes": dxwnd_hashes,
            "work_game_exclusions": ["version.dll"],
            "removed_work_game_files": excluded_work_game_files,
            "work_profile_sha256": digest(work / "dxwnd/dxwnd.ini"),
            "profile": "work/dxwnd/dxwnd.ini targets work/game",
            "launch_tested": False,
        }
        (dest / "baseline.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    except BaseException:
        shutil.rmtree(dest, ignore_errors=True)
        raise
    print(json.dumps({
        "prepared": True,
        "game_files": len(game_hashes),
        "dxwnd_files": len(dxwnd_hashes),
        "source_roots": metadata["source_roots"],
        "external_writes": False,
        "launch_tested": False,
    }, indent=2))


def reset(destination=None):
    dest, base, work = _runtime_dirs(destination)
    from automation.goldenctl import inspect
    roots = {"GoldenLand.exe": work / "game", "dxwnd.exe": work / "dxwnd"}
    active = []
    for exe, root in roots.items():
        root = os.path.normcase(os.path.abspath(root))
        for proc in inspect(exe):
            path = os.path.normcase(os.path.abspath(proc.get("executable_path") or "."))
            try:
                if os.path.commonpath([root, path]) == root:
                    active.append(proc["pid"])
            except ValueError:
                pass
    if active:
        raise RuntimeError(f"refusing reset while owned runtime is running: {active}")
    baseline_path = dest / "baseline.json"
    if not baseline_path.is_file():
        raise FileNotFoundError(f"disposable baseline missing: {baseline_path}")
    baseline = json.loads(baseline_path.read_text(encoding="utf-8"))
    excluded_work_game_files = []
    for name in ("game", "dxwnd"):
        target = assert_writable_target(work / name, label=f"disposable work/{name}")
        shutil.rmtree(target)
        shutil.copytree(base / name, target)
        if name == "game":
            excluded_work_game_files = _remove_work_version_dll(target)
    private_profile(work / "dxwnd", work / "game")
    work_dxwnd = tree_hashes(work / "dxwnd")
    profile_ok = work_dxwnd.pop("dxwnd.ini", None) == baseline["work_profile_sha256"]
    expected_dxwnd = baseline["dxwnd_original_hashes"].copy()
    expected_dxwnd.pop("dxwnd.ini")
    expected_work_game = {
        relative: digest
        for relative, digest in baseline["game_original_hashes"].items()
        if Path(relative).name.casefold() != "version.dll"
    }
    if (tree_hashes(base / "game") != baseline["game_original_hashes"]
            or tree_hashes(base / "dxwnd") != baseline["dxwnd_original_hashes"]
            or tree_hashes(work / "game") != expected_work_game
            or not profile_ok or work_dxwnd != expected_dxwnd):
        raise RuntimeError("reset baseline verification failed")
    print(json.dumps({
        "reset": True,
        "baseline_hashes_match": True,
        "excluded_work_game_files": excluded_work_game_files,
        "work_root": project_relative(work),
        "external_writes": False,
    }, indent=2))


def main():
    p = argparse.ArgumentParser(prog="python -m automation.disposable")
    p.add_argument("action", choices=("prepare", "reset"))
    p.add_argument("--destination", help="project-local disposable root (default: runtime/disposable)")
    args = p.parse_args()
    (prepare if args.action == "prepare" else reset)(args.destination)


if __name__ == "__main__":
    main()
