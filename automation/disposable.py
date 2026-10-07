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
GAME_SOURCE = resolve_host_path("authoritative_zlato22")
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
    game_source = resolve_host_path("authoritative_zlato22", must_exist=True)
    dxwnd_source = resolve_host_path("authoritative_dxwnd", must_exist=True)
    if not game_source.is_dir() or not dxwnd_source.is_dir():
        raise FileNotFoundError("configured game or DXWnd input is not a directory")
    try:
        base.mkdir(parents=True)
        game_hashes = copy_verified(game_source, base / "game")
        dxwnd_hashes = copy_verified(dxwnd_source, base / "dxwnd")
        work.mkdir(parents=True)
        shutil.copytree(base / "game", work / "game")
        shutil.copytree(base / "dxwnd", work / "dxwnd")
        private_profile(work / "dxwnd", work / "game")
        metadata = {
            "source_roots": {
                "game": project_relative(game_source),
                "dxwnd": project_relative(dxwnd_source),
            },
            "source_keys": {
                "game": "authoritative_zlato22",
                "dxwnd": "authoritative_dxwnd",
            },
            "source_files": {"game": game_hashes, "dxwnd": dxwnd_hashes},
            "game_original_hashes": game_hashes,
            "dxwnd_original_hashes": dxwnd_hashes,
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
    for name in ("game", "dxwnd"):
        target = assert_writable_target(work / name, label=f"disposable work/{name}")
        shutil.rmtree(target)
        shutil.copytree(base / name, target)
    private_profile(work / "dxwnd", work / "game")
    work_dxwnd = tree_hashes(work / "dxwnd")
    profile_ok = work_dxwnd.pop("dxwnd.ini", None) == baseline["work_profile_sha256"]
    expected_dxwnd = baseline["dxwnd_original_hashes"].copy()
    expected_dxwnd.pop("dxwnd.ini")
    if (tree_hashes(base / "game") != baseline["game_original_hashes"]
            or tree_hashes(base / "dxwnd") != baseline["dxwnd_original_hashes"]
            or tree_hashes(work / "game") != baseline["game_original_hashes"]
            or not profile_ok or work_dxwnd != expected_dxwnd):
        raise RuntimeError("reset baseline verification failed")
    print(json.dumps({
        "reset": True,
        "baseline_hashes_match": True,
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
