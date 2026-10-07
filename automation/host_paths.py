"""Resolve machine-local paths without treating immutable inputs as outputs."""
from __future__ import annotations

import argparse
import json
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG_ENV = "ZLATO2RE_HOST_CONFIG"
INPUT_KEYS = (
    "authoritative_zlato2",
    "authoritative_zlato22",
    "authoritative_dxwnd",
    "legacy_zlato2",
)
CONFIG_KEYS = ("project_root", *INPUT_KEYS, "ghidra_home")
DERIVED_KEYS = {
    "runtime_disposable",
    "runtime_base",
    "runtime_work",
    "runtime_game_work",
    "runtime_dxwnd_work",
    "runtime_game_executable",
    "runtime_dxwnd_executable",
    "ghidra_headless",
    "pak_data_dir",
}


class HostConfigError(ValueError):
    """Host configuration is missing or violates project path boundaries."""


def _normalize(value: str | Path, base: Path = ROOT) -> Path:
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = base / path
    return path.resolve(strict=False)


def _config_path(override: str | Path | None = None) -> Path:
    value = override or os.environ.get(CONFIG_ENV) or ROOT / "local" / "host.json"
    return _normalize(value)


def load_host_config(path: str | Path | None = None) -> dict[str, str]:
    config_path = _config_path(path)
    if not config_path.is_file():
        raise HostConfigError(
            f"Host config not found: {config_path}; copy config/host.example.json to local/host.json"
        )
    try:
        data = json.loads(config_path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        raise HostConfigError(f"Cannot read host config {config_path}: {exc}") from exc
    if not isinstance(data, dict):
        raise HostConfigError(f"Host config must be a JSON object: {config_path}")
    for key in CONFIG_KEYS:
        value = data.get(key)
        if not isinstance(value, str) or not value.strip():
            raise HostConfigError(f"Host config key {key!r} must be a non-empty string: {config_path}")
    configured_root = _normalize(data["project_root"])
    if configured_root != ROOT:
        raise HostConfigError(
            f"project_root resolves to {configured_root}, but this checkout is {ROOT}"
        )
    return data


def resolve_host_path(
    key: str, *, override: str | Path | None = None, must_exist: bool = False
) -> Path:
    if key not in CONFIG_KEYS and key not in DERIVED_KEYS:
        raise HostConfigError(f"Unknown host path key {key!r}")
    config = load_host_config()
    if key == "project_root":
        path = ROOT
    elif key in DERIVED_KEYS:
        derived = {
            "runtime_disposable": ROOT / "runtime" / "disposable",
            "runtime_base": ROOT / "runtime" / "disposable" / "base",
            "runtime_work": ROOT / "runtime" / "disposable" / "work",
            "runtime_game_work": ROOT / "runtime" / "disposable" / "work" / "game",
            "runtime_dxwnd_work": ROOT / "runtime" / "disposable" / "work" / "dxwnd",
            "runtime_game_executable": ROOT / "runtime" / "disposable" / "work" / "game" / "GoldenLand.exe",
            "runtime_dxwnd_executable": ROOT / "runtime" / "disposable" / "work" / "dxwnd" / "dxwnd.exe",
            "ghidra_headless": resolve_host_path("ghidra_home") / "support" / "analyzeHeadless.bat",
            "pak_data_dir": resolve_host_path("authoritative_zlato22") / "Data",
        }
        path = _normalize(override) if override is not None else derived[key].resolve(strict=False)
    else:
        value = override
        if value is None:
            value = os.environ.get(f"ZLATO2RE_{key.upper()}") or config[key]
        path = _normalize(value)
    if must_exist and not path.exists():
        raise FileNotFoundError(f"Configured {key} does not exist: {path}")
    return path


def immutable_input_roots() -> dict[str, Path]:
    return {key: resolve_host_path(key) for key in INPUT_KEYS}


def is_within(path: str | Path, root: str | Path) -> bool:
    candidate, parent = _normalize(path), _normalize(root)
    return candidate == parent or parent in candidate.parents


def paths_overlap(left: str | Path, right: str | Path) -> bool:
    return is_within(left, right) or is_within(right, left)


def assert_writable_target(path: str | Path, *, label: str = "write target") -> Path:
    target = _normalize(path)
    if not is_within(target, ROOT):
        raise HostConfigError(f"{label} must stay inside project root {ROOT}: {target}")
    for key, source in immutable_input_roots().items():
        if paths_overlap(target, source):
            raise HostConfigError(f"{label} overlaps immutable input {key}: {source}")
    return target


def project_relative(path: str | Path) -> str:
    resolved = _normalize(path)
    try:
        return resolved.relative_to(ROOT).as_posix()
    except ValueError:
        return str(resolved)


def _main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--get", choices=sorted(CONFIG_KEYS + tuple(DERIVED_KEYS)))
    parser.add_argument("--check-writable", metavar="PATH")
    args = parser.parse_args()
    try:
        if args.get:
            print(resolve_host_path(args.get))
        elif args.check_writable:
            print(assert_writable_target(args.check_writable))
        else:
            parser.error("choose --get KEY or --check-writable PATH")
    except (HostConfigError, FileNotFoundError) as exc:
        parser.exit(2, f"host path error: {exc}\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(_main())
