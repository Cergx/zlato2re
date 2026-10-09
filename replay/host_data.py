"""Resolve immutable game archives for replay tools and local smoke runs."""
import os
import sys

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from automation.host_paths import resolve_host_path


def pak_data_dir():
    return os.fspath(resolve_host_path('pak_data_dir', must_exist=True))
