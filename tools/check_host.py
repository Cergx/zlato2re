#!/usr/bin/env python3
"""Validate machine-local inputs, Ghidra, OMP sessions, and output boundaries."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from automation.host_paths import (
    ROOT,
    HostConfigError,
    assert_writable_target,
    immutable_input_roots,
    load_host_config,
    resolve_host_path,
)


def check() -> dict[str, str]:
    load_host_config()
    resolved = {"project_root": str(ROOT)}
    for key, path in immutable_input_roots().items():
        if not path.is_dir():
            raise HostConfigError(f"{key} must be an existing directory: {path}")
        resolved[key] = str(path)
    ghidra = resolve_host_path("ghidra_home", must_exist=True)
    headless = resolve_host_path("ghidra_headless", must_exist=True)
    if not ghidra.is_dir():
        raise HostConfigError(f"ghidra_home must be a directory: {ghidra}")
    if not headless.is_file():
        raise HostConfigError(f"Ghidra headless entry must be a file: {headless}")
    resolved["ghidra_home"] = str(ghidra)
    resolved["ghidra_headless"] = str(headless)
    sessions = ROOT / ".omp" / "sessions"
    if not sessions.is_dir():
        raise HostConfigError(f"Project-local OMP session directory is missing: {sessions}")
    resolved["omp_sessions"] = str(sessions)

    disposable = assert_writable_target(resolve_host_path("runtime_disposable"), label="runtime disposable root")
    work = assert_writable_target(resolve_host_path("runtime_work"), label="runtime work root")
    if not work.is_relative_to(disposable):
        raise HostConfigError(f"runtime work root must be inside disposable root: {work}")
    for key, source in immutable_input_roots().items():
        if source.is_relative_to(disposable) or disposable.is_relative_to(source):
            raise HostConfigError(f"Disposable output overlaps immutable input {key}: {source}")
    resolved["runtime_disposable"] = str(disposable)
    resolved["runtime_work"] = str(work)
    return resolved


def main() -> int:
    try:
        for key, value in check().items():
            print(f"{key}: {value}")
    except (HostConfigError, FileNotFoundError) as exc:
        print(f"host check failed: {exc}")
        return 1
    print("host check: OK")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
