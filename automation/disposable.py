"""Create/reset isolated GoldenLand and DXWnd copies within the project."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
BASE = ROOT / "runtime/disposable/base"
WORK = ROOT / "runtime/disposable/work"
GAME_SOURCE = Path(r"E:\Games\zlato22")
DXWND_SOURCE = Path(r"E:\Games\dxwnd")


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


def prepare():
    dest = ROOT / "runtime/disposable"
    if dest.exists():
        raise FileExistsError("runtime/disposable exists; reset it or move it manually")
    if not GAME_SOURCE.is_dir() or not DXWND_SOURCE.is_dir():
        raise FileNotFoundError("source game or DXWnd runtime missing")
    try:
        (BASE / "game").parent.mkdir(parents=True)
        game_hashes = copy_verified(GAME_SOURCE, BASE / "game")
        dxwnd_hashes = copy_verified(DXWND_SOURCE, BASE / "dxwnd")
        WORK.mkdir(parents=True)
        shutil.copytree(BASE / "game", WORK / "game")
        shutil.copytree(BASE / "dxwnd", WORK / "dxwnd")
        private_profile(WORK / "dxwnd", WORK / "game")
        metadata = {"source_roots": {"game": str(GAME_SOURCE), "dxwnd": str(DXWND_SOURCE)},
                    "source_files": {"game": game_hashes, "dxwnd": dxwnd_hashes},
                    "game_original_hashes": game_hashes, "dxwnd_original_hashes": dxwnd_hashes,
                    "work_profile_sha256": digest(WORK / "dxwnd/dxwnd.ini"),
                    "profile": "work/dxwnd/dxwnd.ini targets work/game", "launch_tested": False}
        (dest / "baseline.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")
    except BaseException:
        shutil.rmtree(dest, ignore_errors=True)
        raise
    print(json.dumps({"prepared": True, "game_files": len(game_hashes), "dxwnd_files": len(dxwnd_hashes),
                      "external_writes": False, "launch_tested": False}, indent=2))


def reset():
    from automation.goldenctl import inspect
    roots = {"GoldenLand.exe": WORK / "game", "dxwnd.exe": WORK / "dxwnd"}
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
    baseline = json.loads((ROOT / "runtime/disposable/baseline.json").read_text(encoding="utf-8"))
    for name in ("game", "dxwnd"):
        shutil.rmtree(WORK / name)
        shutil.copytree(BASE / name, WORK / name)
    private_profile(WORK / "dxwnd", WORK / "game")
    work_dxwnd = tree_hashes(WORK / "dxwnd")
    profile_ok = work_dxwnd.pop("dxwnd.ini", None) == baseline["work_profile_sha256"]
    expected_dxwnd = baseline["dxwnd_original_hashes"].copy()
    expected_dxwnd.pop("dxwnd.ini")
    if (tree_hashes(BASE / "game") != baseline["game_original_hashes"]
            or tree_hashes(BASE / "dxwnd") != baseline["dxwnd_original_hashes"]
            or tree_hashes(WORK / "game") != baseline["game_original_hashes"]
            or not profile_ok or work_dxwnd != expected_dxwnd):
        raise RuntimeError("reset baseline verification failed")
    print(json.dumps({"reset": True, "baseline_hashes_match": True, "external_writes": False}, indent=2))


def main():
    p = argparse.ArgumentParser(prog="python -m automation.disposable")
    p.add_argument("action", choices=("prepare", "reset"))
    action = p.parse_args().action
    prepare() if action == "prepare" else reset()


if __name__ == "__main__":
    main()
