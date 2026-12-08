"""Offline-only, consumer-specific focus/readiness observer for retained Kotar reply work.

This tool never binds an operating-system API, starts a game, captures a screen,
or sends input. Its injected API is a controlled fixture interface used to check
whether a proposed target-only preflight would preserve evidence and fail closed.
A PASS is control-model evidence only; it is not a live focus result.

Run from the repository root:
    python tools/kotar_reply_focus_preflight.py --offline-controls
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
import tempfile
import time
import sys
from pathlib import Path
from typing import Any, Callable

PROJECT_CANDIDATE = Path(__file__).resolve().parents[1]
if str(PROJECT_CANDIDATE) not in sys.path:
    sys.path.insert(0, str(PROJECT_CANDIDATE))

from automation.host_paths import assert_writable_target, resolve_host_path

ROOT = resolve_host_path("project_root", must_exist=True).resolve()
RUN_DIR = ROOT / "runs" / "iteration955-kotar-observer"
OUTPUT = RUN_DIR / "offline-controls.json"
MAX_ATTEMPTS = 10
EXPECTED_CLIENT_SHA256 = "fbf213b4b820e767a529556d0f7e4d29ee2202e7e39c3e49043f49d55dab5c16"
SOURCE_HASHES = {
    "runs/iteration954-kotar-selected-reply/run_selected_reply_attempt4.py": "5b26036b98a727fa1385a3016594b799bc4c6149a0910954059c96bdd3d3524c",
    "runs/iteration953-kotar-selected-reply/run_selected_reply_attempt3.py": "6510a4a81586c86c344a35e7b3868599a0eb79f5cb1d51fbe95316acff31a480",
    "runs/iteration953-kotar-selected-reply/run_selected_reply.py": "91b6f979ced7ffd18740293d7fc721b74d062b144bd35d85d307a9f2896dc51e",
    "runs/iteration951-kotar-admission/run_admission.py": "992ebce92dc90b99ae4bfee7f1c6c32dcc6079c9faa6ff93a2ac2b627c210dab",
    "runs/iteration949-kotar-identity/observe_identity.py": "125819653955957a3359a9c3a092834e941682048d3b1c94622a14fdf443c1c5",
    "runs/iteration948-kotar-repeat/observe_repeat.py": "e1d5ffd9fb1597dd6e8c650db2bf99d39c565982f293b8ededa5096b95512586",
    "runs/iteration947-kotar-reentry/observe_reentry.py": "b40609011e0de37a2a4a92971d3d149f363d4ed0e82f90ea740586455fe05a38",
    "runs/iteration885-kotar-owner-bracket/observe.py": "f1a22ecaf17e3b99b6d2dba1bb2bbae35f385d50266e3ff56ed7273fb8ac16e6",
    "runs/iteration934-initial-inputs/observe.py": "1ac2ff88c87cd2d0cac916c32e13ff2e4b58afe5b2bbb234a7bca8f450bf93d1",
    # Re-pinned 2026-11-02 (RE-C115 Iteration1515): the C100-C109 cycles added
    # the TALK/F5/SAMPLE1-8 steps to this runner, so the C008-era pin was stale
    # and the guard failed on an unchanged-but-already-committed file. The guard
    # still detects any further change to the file.
    # Re-pinned 2026-11-06: BURST@x:y*15 is now the only accepted dialogue-scroll
    # count (exactly 15 clicks at 3 Hz, one hover, no cursor reset). Prior pins
    # 6634063e... and e4ac0569... are intentionally superseded. The guard still
    # fails on any further source change.
    "tools/_native_menu_input.py": "9ba509fd1ac06606ffde64d21a0499d1328e19f1a13e24b6b8b309e41e7ee8a1",
    # Re-pinned 2026-10-26 to the current user-approved game input runner.
    # Keep exact source-chain validation; this is not live runtime evidence.
    # Re-pinned 2026-10-21 (Iteration1049): the C008 baseline hash was left
    # behind when commit 8bcc2b6 changed automation/lifecycle.py, so this
    # guard failed on an unchanged-but-already-committed file. The pin still
    # detects any further change to the file.
    # Re-pinned 2026-11-02 (RE-C115 Iteration1515): the committed file hashes to
    # dbf4180b after commit 8bcc2b66/0d681824, so the Iteration1049 value was stale
    # again and the guard failed on an unchanged-but-already-committed file.
    "automation/lifecycle.py": "dbf4180bfd7ad74b83331fb32e111ac2339bc68755086a78e5c4a28e7f061eb7",
    "runs/iteration954-kotar-selected-reply/reply_gate.py": "522bde6bf21c66cab02caf968ef42330ecd605385b7de0402909de33595d8ca8",
}


def _path_key(value: Any) -> str:
    return str(value).replace("/", "\\").rstrip("\\").casefold()


def source_provenance() -> dict[str, Any]:
    """Hash-check the immutable source chain before running offline controls."""
    checked = []
    for relative, expected in SOURCE_HASHES.items():
        path = ROOT / relative
        actual = hashlib.sha256(path.read_bytes()).hexdigest()
        if actual != expected:
            raise RuntimeError(f"pinned source changed: {relative}; expected {expected}, got {actual}")
        checked.append({"path": relative, "sha256": actual})
    return {
        "classification": "SOURCE_PROVENANCE_ONLY_NOT_A_LIVE_OBSERVATION",
        "effective_consumer_chain": [
            "Iteration954 attempt4 applies the reply gate to the pinned Iteration953 attempt3 source",
            "Iteration953 attempt3 adapts the Iteration953 selected-reply runner",
            "Iteration953 selected-reply runner transforms the pinned Iteration951 admission runner",
            "Iteration951 derives from Iteration949 identity observer",
            "Iteration949 derives from Iteration948 repeat adapter, which derives from Iteration947",
            "Iteration947 executes the preserved Iteration885 owner-bracket observer and Iteration934 named-state helper",
            "Iteration885 binds menu.focus to iteration885_focus_target (lines 873-905); this overrides automation.lifecycle.focus",
            "tools/_native_menu_input.py requires foreground before screenshot/content capture; C006 stopped before either",
        ],
        "focus_binding": {
            "policy_source": "runs/iteration885-kotar-owner-bracket/observe.py:873-905",
            "operations": ["ShowWindow(target, SW_RESTORE)", "AttachThreadInput(current,target,TRUE)",
                           "BringWindowToTop(target)", "SetForegroundWindow(target)",
                           "verify GetForegroundWindow()==target"],
            "budget": 10,
            "attachment_scope": "validated target game input thread only",
            "not_a_new_or_proven_fix": True,
        },
        "c006_actual_observation": {
            "evidence": "evidence/product-iteration-954.json",
            "status": "FAILED_BEFORE_READY_OR_INPUT",
            "error": "could not focus the GX-Class window",
            "ready_screenshot": False,
            "input_count": 0,
            "cause": "UNKNOWN; no per-focus diagnostics were recorded",
        },
        "files": checked,
    }


def _identity_errors(observation: dict[str, Any], expected: dict[str, Any],
                     pinned_hwnd: str | None) -> list[str]:
    errors: list[str] = []
    target = observation.get("target") or {}
    module = target.get("client_module") or {}
    window = observation.get("window") or {}
    geometry = window.get("client_geometry") or {}
    if target.get("pid") != expected["pid"]:
        errors.append("target_pid_mismatch")
    if _path_key(target.get("image_path")) != _path_key(expected["image_path"]):
        errors.append("target_image_path_mismatch")
    ancestors = target.get("ancestor_pids")
    if not isinstance(ancestors, list) or expected["launcher_pid"] not in ancestors:
        errors.append("target_launcher_ancestry_unverified")
    if _path_key(module.get("path")) != _path_key(expected["client_module_path"]):
        errors.append("client_module_path_mismatch")
    if module.get("sha256") != expected["client_module_sha256"]:
        errors.append("client_module_hash_mismatch")
    if not isinstance(module.get("base"), int) or module["base"] <= 0:
        errors.append("client_module_base_unavailable")
    elif expected.get("client_module_base") is not None and module["base"] != expected["client_module_base"]:
        errors.append("client_module_base_changed")
    if observation.get("matching_window_count") != 1:
        errors.append("gx_class_window_not_unique")
    if window.get("is_window") is not True:
        errors.append("target_hwnd_not_live")
    hwnd = window.get("hwnd")
    if not isinstance(hwnd, str) or hwnd in ("", "0", "0x0"):
        errors.append("target_hwnd_invalid")
    if pinned_hwnd is not None and window.get("hwnd") != pinned_hwnd:
        errors.append("target_hwnd_changed")
    if window.get("pid") != expected["pid"]:
        errors.append("target_hwnd_owner_pid_mismatch")
    if window.get("class") != expected["window_class"]:
        errors.append("target_window_class_mismatch")
    if window.get("visible") is not True:
        errors.append("target_window_not_visible")
    if window.get("minimized") is not False:
        errors.append("target_window_minimized_or_unknown")
    if not isinstance(geometry.get("width"), int) or geometry["width"] <= 0:
        errors.append("client_geometry_width_invalid")
    if not isinstance(geometry.get("height"), int) or geometry["height"] <= 0:
        errors.append("client_geometry_height_invalid")
    origin = geometry.get("origin")
    if not (isinstance(origin, list) and len(origin) == 2
            and all(isinstance(v, int) for v in origin)):
        errors.append("client_geometry_origin_invalid")
    if not isinstance(window.get("thread_id"), int) or window["thread_id"] <= 0:
        errors.append("target_thread_id_unavailable")
    elif expected.get("target_thread_id") is not None and window["thread_id"] != expected["target_thread_id"]:
        errors.append("target_thread_id_changed")
    if not isinstance(observation.get("current_thread_id"), int) or observation["current_thread_id"] <= 0:
        errors.append("observer_thread_id_unavailable")
    elif expected.get("current_thread_id") is not None and observation["current_thread_id"] != expected["current_thread_id"]:
        errors.append("observer_thread_id_changed")
    if not isinstance(observation.get("readiness"), dict):
        errors.append("readiness_observation_missing")
    return errors


def _foreground_is_target(observation: dict[str, Any], hwnd: str, pid: int) -> bool:
    foreground = observation.get("foreground") or {}
    return foreground.get("hwnd") == hwnd and foreground.get("pid") == pid


def _record_api(api: Any, record: dict[str, Any], name: str, *args: Any) -> dict[str, Any]:
    try:
        result = api.invoke(name, *args)
    except Exception as exc:
        event = {"api": name, "arguments": list(args), "return": "EXCEPTION",
                 "exception": f"{type(exc).__name__}: {exc}",
                 "error_scope": "exception; no API return/GetLastError value"}
        record["api_calls"].append(event)
        raise
    if not isinstance(result, dict) or "return" not in result:
        event = {"api": name, "arguments": list(args), "return": "INVALID_FIXTURE_RESULT",
                 "error_scope": "offline fixture contract violation"}
        record["api_calls"].append(event)
        raise TypeError(f"fixture API {name} must return a mapping containing 'return'")
    event: dict[str, Any] = {"api": name, "arguments": list(args), "return": result["return"]}
    if name in ("attach_thread_input", "detach_thread_input") and result["return"] is False:
        event["error_scope"] = "GetLastError_documented_for_AttachThreadInput_failure"
        event["last_error"] = result.get("last_error", "UNKNOWN")
    elif name == "show_window":
        event["return_semantics"] = "previous_visibility; FALSE is not an API failure"
        event["error_scope"] = "not_applicable"
    else:
        event["error_scope"] = "not_documented; GetLastError not sampled"
    record["api_calls"].append(event)
    return event


def _observe(api: Any, record: dict[str, Any], label: str) -> dict[str, Any]:
    observation = api.observe()
    if not isinstance(observation, dict):
        raise TypeError("fixture API observe() must return an object")
    record["observations"].append({"stage": label, "sample": observation})
    return observation


def run_preflight(expected: dict[str, Any], api: Any,
                  persist: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
    """Run the target-only focus/readiness model against an injected offline API.

    `api` is an offline controlled fixture in this repository. No real API adapter
    is supplied or supported here. The function has no input API and never marks
    a screenshot/content gate as passed.
    """
    expected = dict(expected)
    started = time.monotonic()
    record: dict[str, Any] = {
        "schema": "kotar-reply-focus-preflight-v1",
        "classification": "OFFLINE_CONTROL_EXECUTION_NOT_NATIVE_EVIDENCE",
        "source_consumer": "C006 retained selected-reply route, focus prerequisite only",
        "attempt_budget": MAX_ATTEMPTS,
        "attempts": [],
        "observations": [],
        "api_calls": [],
        "input_sent": False,
        "screenshot_captured": False,
        "content_readiness_proven": False,
    }
    attached = False
    attach_thread: tuple[int, int] | None = None
    cleanup_resolved = True
    primary_exception: str | None = None
    terminal = "PREFLIGHT_INCOMPLETE"
    final_observation: dict[str, Any] | None = None
    pinned_hwnd: str | None = None

    try:
        observation = _observe(api, record, "initial")
        errors = _identity_errors(observation, expected, None)
        record["initial_identity_errors"] = errors
        record["readiness_semantics"] = {
            "sample": observation.get("readiness"),
            "content_ready": "UNKNOWN_NOT_SAMPLED_BEFORE_FOCUS",
            "focus_does_not_imply_content_readiness": True,
        }
        if errors:
            terminal = "REJECTED_INITIAL_TARGET_OR_WINDOW"
            final_observation = observation
        else:
            pinned_hwnd = observation["window"]["hwnd"]
            expected["target_thread_id"] = observation["window"]["thread_id"]
            expected["current_thread_id"] = observation["current_thread_id"]
            expected["client_module_base"] = observation["target"]["client_module"]["base"]
            if _foreground_is_target(observation, pinned_hwnd, expected["pid"]):
                terminal = "FOCUS_CONFIRMED_ALREADY_OWNED"
                final_observation = observation
            else:
                for index in range(1, MAX_ATTEMPTS + 1):
                    attempt: dict[str, Any] = {"index": index, "target_hwnd": pinned_hwnd}
                    record["attempts"].append(attempt)
                    errors = _identity_errors(observation, expected, pinned_hwnd)
                    attempt["identity_errors_before"] = errors
                    if errors:
                        terminal = "REJECTED_TARGET_CHANGED_DURING_ACQUISITION"
                        final_observation = observation
                        break

                    show = _record_api(api, record, "show_window", pinned_hwnd, 9)
                    attempt["show_window"] = show
                    after_show = _observe(api, record, f"attempt-{index}-after-show")
                    show_errors = _identity_errors(after_show, expected, pinned_hwnd)
                    attempt["identity_errors_after_show"] = show_errors
                    if show_errors:
                        terminal = "REJECTED_TARGET_CHANGED_AFTER_SHOW"
                        final_observation = after_show
                        break

                    current_thread = after_show["current_thread_id"]
                    target_thread = after_show["window"]["thread_id"]
                    attach_thread = (current_thread, target_thread)
                    attach = _record_api(api, record, "attach_thread_input",
                                         current_thread, target_thread, True)
                    attempt["attach_thread_input"] = attach
                    if attach["return"] is not True:
                        terminal = "REJECTED_TARGET_THREAD_ATTACHMENT_FAILED"
                        final_observation = after_show
                        break
                    attached = True
                    api_success = True
                    try:
                        top = _record_api(api, record, "bring_window_to_top", pinned_hwnd)
                        attempt["bring_window_to_top"] = top
                        set_foreground = _record_api(api, record, "set_foreground_window", pinned_hwnd)
                        attempt["set_foreground_window"] = set_foreground
                        attempt["required_api_success"] = (
                            top["return"] is True and set_foreground["return"] is True)
                        api_success = attempt["required_api_success"]
                        after_focus = _observe(api, record, f"attempt-{index}-after-focus-apis")
                        attempt["identity_errors_after_focus"] = _identity_errors(
                            after_focus, expected, pinned_hwnd)
                    finally:
                        detach = _record_api(api, record, "detach_thread_input",
                                             current_thread, target_thread, False)
                        attempt["detach_thread_input"] = detach
                        attempt["attachment_cleanup_resolved"] = detach["return"] is True
                        attached = False
                        cleanup_resolved = cleanup_resolved and attempt["attachment_cleanup_resolved"]

                    final_observation = _observe(api, record, f"attempt-{index}-after-detach")
                    attempt["identity_errors_after_detach"] = _identity_errors(
                        final_observation, expected, pinned_hwnd)
                    record["terminal_observation_stage"] = f"attempt-{index}-after-detach"
                    attempt["foreground_after_detach"] = final_observation.get("foreground")
                    if not attempt["attachment_cleanup_resolved"]:
                        terminal = "REJECTED_ATTACHMENT_CLEANUP_FAILED"
                        break
                    if attempt["identity_errors_after_detach"]:
                        terminal = "REJECTED_TARGET_CHANGED_AFTER_FOCUS"
                        break
                    if attempt["identity_errors_after_focus"]:
                        attempt["identity_error_recovered_after_detach"] = not attempt["identity_errors_after_detach"]
                        record["terminal_observation_stage"] = f"attempt-{index}-after-focus-apis"
                        final_observation = after_focus
                        terminal = "REJECTED_TARGET_CHANGED_AFTER_FOCUS"
                        break
                    focused = _foreground_is_target(final_observation, pinned_hwnd, expected["pid"])
                    attempt["foreground_confirmed"] = focused
                    if focused and api_success:
                        terminal = "FOCUS_CONFIRMED_AFTER_TARGET_ONLY_ACQUISITION"
                        break
                    if focused and not api_success:
                        terminal = "REJECTED_REQUIRED_API_FAILURE_DESPITE_FOREGROUND_EQUALITY"
                        break
                    if index < MAX_ATTEMPTS:
                        api.wait(0.15)
                        attempt["settle_wait_seconds"] = 0.15
                    observation = final_observation
                else:
                    terminal = "REJECTED_FOCUS_NOT_CONFIRMED_WITHIN_BUDGET"
    except Exception as exc:
        primary_exception = f"{type(exc).__name__}: {exc}"
        terminal = "REJECTED_OBSERVER_API_EXCEPTION"
    finally:
        if attached and attach_thread is not None:
            try:
                cleanup = _record_api(api, record, "detach_thread_input", *attach_thread, False)
                cleanup_resolved = cleanup["return"] is True
                record["exception_cleanup"] = cleanup
            except Exception as exc:
                cleanup_resolved = False
                record["exception_cleanup"] = {"status": "EXCEPTION", "error": f"{type(exc).__name__}: {exc}"}
        record["terminal_status"] = terminal
        record["primary_exception"] = primary_exception
        record["attachment_cleanup_resolved"] = cleanup_resolved
        record["final_observation"] = final_observation
        focus_confirmed = terminal in (
            "FOCUS_CONFIRMED_ALREADY_OWNED",
            "FOCUS_CONFIRMED_AFTER_TARGET_ONLY_ACQUISITION",
        )
        record["terminal_predicate"] = {
            "focus_confirmed_for_expected_hwnd_and_pid": focus_confirmed,
            "target_identity_and_window_checks_passed": bool(final_observation is not None
                and not _identity_errors(final_observation, expected, pinned_hwnd)),
            "attachment_cleanup_resolved": cleanup_resolved,
            "capture_may_continue_to_separate_content_gate": focus_confirmed and cleanup_resolved,
            "content_readiness_proven": False,
            "input_allowed_by_this_offline_tool": False,
            "input_sent": False,
        }
        record["timing"] = {"clock": "time.monotonic", "started_s": started,
                            "finished_s": time.monotonic(),
                            "elapsed_s": time.monotonic() - started}
        persist(record)  # Durable record before a caller interprets/rejects failure.
    return record


class FixtureApi:
    """Deterministic API responses; intentionally has no OS or input backend."""
    def __init__(self, observations: list[dict[str, Any]], outcomes: list[dict[str, Any]] | None = None):
        self.observations = observations
        self.outcomes = outcomes or []
        self.observe_index = 0
        self.attempt_index = 0
        self.calls: list[tuple[str, tuple[Any, ...]]] = []
        self.waits: list[float] = []

    def observe(self) -> dict[str, Any]:
        self.calls.append(("observe", ()))
        index = min(self.observe_index, len(self.observations) - 1)
        self.observe_index += 1
        return self.observations[index]

    def invoke(self, name: str, *args: Any) -> dict[str, Any]:
        self.calls.append((name, args))
        if name == "attach_thread_input":
            self.attempt_index += 1
        outcome = self._outcome()
        value = outcome.get(name, {"return": True})
        if isinstance(value, BaseException):
            raise value
        return value

    def _outcome(self) -> dict[str, Any]:
        index = max(0, self.attempt_index - 1)
        return self.outcomes[min(index, len(self.outcomes) - 1)] if self.outcomes else {}

    def wait(self, seconds: float) -> None:
        self.calls.append(("wait", (seconds,)))
        self.waits.append(seconds)


def _observation(expected: dict[str, Any], foreground_hwnd: str = "0x999",
                 foreground_pid: int = 777, **changes: Any) -> dict[str, Any]:
    base = {
        "target": {
            "pid": expected["pid"], "image_path": expected["image_path"],
            "ancestor_pids": [expected["launcher_pid"]],
            "client_module": {"path": expected["client_module_path"],
                              "sha256": expected["client_module_sha256"], "base": 0x12100000},
        },
        "matching_window_count": 1,
        "window": {"is_window": True, "hwnd": "0xA1234", "pid": expected["pid"],
                   "class": expected["window_class"], "visible": True, "minimized": False,
                   "thread_id": 901, "client_geometry": {"width": 1024, "height": 768,
                                                               "origin": [100, 50]}},
        "current_thread_id": 902,
        "foreground": {"hwnd": foreground_hwnd, "pid": foreground_pid},
        "readiness": {"content_sample": "NOT_SAMPLED_BEFORE_FOCUS",
                       "screenshot": "NOT_CAPTURED_BY_OFFLINE_CONTROL"},
    }
    for key, value in changes.items():
        base[key] = value
    return base


def _fixture_expected() -> dict[str, Any]:
    work = resolve_host_path("runtime_work", must_exist=True).resolve()
    return {
        "pid": 9001, "launcher_pid": 9000,
        "image_path": str(work / "game" / "GoldenLand.exe"),
        "client_module_path": str(work / "game" / "Client.dll"),
        "client_module_sha256": EXPECTED_CLIENT_SHA256,
        "window_class": "GX-Class",
    }


def _load_saved_reply_controls() -> dict[str, Any]:
    path = ROOT / "runs" / "iteration954-kotar-selected-reply" / "reply_gate.py"
    spec = importlib.util.spec_from_file_location("iteration954_reply_gate_offline", path)
    if spec is None or spec.loader is None:
        raise RuntimeError("cannot load preserved Iteration954 exact-row gate controls")
    module = importlib.util.module_from_spec(spec)
    old_dont_write_bytecode = sys.dont_write_bytecode
    sys.dont_write_bytecode = True
    try:
        spec.loader.exec_module(module)
    finally:
        sys.dont_write_bytecode = old_dont_write_bytecode
    previous_tempdir = tempfile.tempdir
    tempfile.tempdir = str(assert_writable_target(ROOT))
    try:
        return module.run_saved_controls()
    finally:
        tempfile.tempdir = previous_tempdir


def run_offline_controls(durable_sink: Callable[[dict[str, Any]], None] | None = None, *,
                         iteration: int = 955, cycle_id: str = "RE-C007") -> dict[str, Any]:
    provenance = source_provenance()
    expected = _fixture_expected()
    output_records: list[dict[str, Any]] = []
    results: list[dict[str, Any]] = []

    def exercise(label: str, observations: list[dict[str, Any]],
                 outcomes: list[dict[str, Any]] | None = None,
                 mutate_expected: Callable[[dict[str, Any]], None] | None = None) -> tuple[dict[str, Any], FixtureApi]:
        local_expected = dict(expected)
        if mutate_expected:
            mutate_expected(local_expected)
        api = FixtureApi(observations, outcomes)

        def persist(item: dict[str, Any]) -> None:
            output_records.append(item)
            if durable_sink is not None:
                durable_sink({"classification": "IN_PROGRESS_OFFLINE_CONTROLS",
                              "provenance": provenance, "records": output_records})

        record = run_preflight(local_expected, api, persist)
        results.append({"control": label, "terminal_status": record["terminal_status"],
                        "attempt_count": len(record["attempts"]),
                        "input_sent": record["input_sent"],
                        "capture_may_continue": record["terminal_predicate"]["capture_may_continue_to_separate_content_gate"],
                        "api_call_names": [name for name, _ in api.calls if name not in ("observe", "wait")]})
        return record, api

    record, api = exercise("already-focused", [_observation(expected, "0xA1234", 9001)])
    assert record["terminal_status"] == "FOCUS_CONFIRMED_ALREADY_OWNED"
    assert [name for name, _ in api.calls] == ["observe"]

    not_focused = _observation(expected)
    acquired = _observation(expected, "0xA1234", 9001)
    record, api = exercise("bounded-acquisition-success", [not_focused] * 5 + [acquired] * 2, [
        {"attach_thread_input": {"return": True}, "bring_window_to_top": {"return": True},
         "set_foreground_window": {"return": True}, "detach_thread_input": {"return": True}},
        {"attach_thread_input": {"return": True}, "bring_window_to_top": {"return": True},
         "set_foreground_window": {"return": True}, "detach_thread_input": {"return": True}},
    ])
    assert record["terminal_status"] == "FOCUS_CONFIRMED_AFTER_TARGET_ONLY_ACQUISITION"
    assert record["attempts"][1]["foreground_confirmed"] is True
    assert len([c for c in api.calls if c[0] == "attach_thread_input"]) == 2

    record, api = exercise("budget-exhaustion", [_observation(expected)] * (1 + 3 * MAX_ATTEMPTS),
                           [{"attach_thread_input": {"return": True}, "bring_window_to_top": {"return": True},
                             "set_foreground_window": {"return": False}, "detach_thread_input": {"return": True}}])
    assert record["terminal_status"] == "REJECTED_FOCUS_NOT_CONFIRMED_WITHIN_BUDGET"
    assert len(record["attempts"]) == MAX_ATTEMPTS
    assert all(a["attachment_cleanup_resolved"] for a in record["attempts"])

    invalid_cases: list[tuple[str, Callable[[dict[str, Any]], None]]] = [
        ("wrong-pid", lambda o: o["target"].update(pid=19001)),
        ("wrong-image-path", lambda o: o["target"].update(image_path=str(ROOT / "other.exe"))),
        ("wrong-ancestry", lambda o: o["target"].update(ancestor_pids=[8888])),
        ("wrong-module-path", lambda o: o["target"]["client_module"].update(path=str(ROOT / "wrong.dll"))),
        ("wrong-module-hash", lambda o: o["target"]["client_module"].update(sha256="0" * 64)),
        ("wrong-window-owner", lambda o: o.update(window={**_observation(expected)["window"], "pid": 19111})),
        ("wrong-window-class", lambda o: o.update(window={**_observation(expected)["window"], "class": "Other-Class"})),
        ("invalid-geometry", lambda o: o.update(window={**_observation(expected)["window"], "client_geometry": {"width": 0, "height": 768, "origin": [0, 0]}})),
        ("unavailable-geometry", lambda o: o.update(window={**_observation(expected)["window"], "client_geometry": None})),
        ("hidden-window", lambda o: o.update(window={**_observation(expected)["window"], "visible": False})),
        ("minimized-window", lambda o: o.update(window={**_observation(expected)["window"], "minimized": True})),
        ("readiness-missing", lambda o: o.update(readiness=None)),
        ("duplicate-gx-window", lambda o: o.update(matching_window_count=2)),
        ("invalid-module-base", lambda o: o["target"]["client_module"].update(base=0)),
    ]
    def apply_mutation(observation: dict[str, Any],
                       mutate: Callable[[dict[str, Any]], None]) -> dict[str, Any]:
        mutate(observation)
        return observation

    for label, mutate in invalid_cases:
        record, api = exercise(label, [apply_mutation(_observation(expected), mutate)])
        assert record["terminal_status"] == "REJECTED_INITIAL_TARGET_OR_WINDOW", label
        assert not any(name in ("show_window", "attach_thread_input", "bring_window_to_top", "set_foreground_window") for name, _ in api.calls), label

    replaced = _observation(expected, **{"window": {**_observation(expected)["window"], "hwnd": "0xBEEF"}})
    record, api = exercise("hwnd-replaced-after-show", [_observation(expected), replaced])
    assert record["terminal_status"] == "REJECTED_TARGET_CHANGED_AFTER_SHOW"
    assert not any(name == "attach_thread_input" for name, _ in api.calls)

    vanished = _observation(expected, **{"window": {**_observation(expected)["window"], "is_window": False}})
    record, api = exercise("hwnd-vanished-after-show", [_observation(expected), vanished])
    assert record["terminal_status"] == "REJECTED_TARGET_CHANGED_AFTER_SHOW"
    assert not any(name == "attach_thread_input" for name, _ in api.calls)
    changed_thread = _observation(expected)
    changed_thread["window"]["thread_id"] = 903
    record, api = exercise("target-thread-changed-after-show", [_observation(expected), changed_thread])
    assert record["terminal_status"] == "REJECTED_TARGET_CHANGED_AFTER_SHOW"
    assert not any(name == "attach_thread_input" for name, _ in api.calls)

    record, api = exercise("attachment-failure", [_observation(expected), _observation(expected)], [
        {"attach_thread_input": {"return": False, "last_error": 87}}
    ])
    assert record["terminal_status"] == "REJECTED_TARGET_THREAD_ATTACHMENT_FAILED"
    assert record["api_calls"][-1]["error_scope"] == "GetLastError_documented_for_AttachThreadInput_failure"
    assert not any(name in ("bring_window_to_top", "set_foreground_window", "detach_thread_input") for name, _ in api.calls)

    foreground_lost = [_observation(expected), _observation(expected),
                       _observation(expected, "0xA1234", 9001), _observation(expected)]
    record, api = exercise("foreground-lost-after-focus", foreground_lost + [_observation(expected)] * 30, [
        {"attach_thread_input": {"return": True}, "bring_window_to_top": {"return": True},
         "set_foreground_window": {"return": True}, "detach_thread_input": {"return": True}}
    ])
    assert record["terminal_status"] == "REJECTED_FOCUS_NOT_CONFIRMED_WITHIN_BUDGET"
    assert record["attempts"][0]["foreground_after_detach"] == {"hwnd": "0x999", "pid": 777}
    assert record["input_sent"] is False
    transient_identity = [_observation(expected), _observation(expected),
                          _observation(expected, "0xA1234", 9001), _observation(expected, "0xA1234", 9001)]
    transient_identity[2]["window"]["thread_id"] = 903
    record, api = exercise("after-focus-identity-error-then-recovery", transient_identity, [
        {"attach_thread_input": {"return": True}, "bring_window_to_top": {"return": True},
         "set_foreground_window": {"return": True}, "detach_thread_input": {"return": True}}
    ])
    assert record["terminal_status"] == "REJECTED_TARGET_CHANGED_AFTER_FOCUS"
    assert record["terminal_observation_stage"] == "attempt-1-after-focus-apis"
    assert record["attempts"][0]["identity_error_recovered_after_detach"] is True
    assert not record["terminal_predicate"]["capture_may_continue_to_separate_content_gate"]
    assert record["input_sent"] is False and record["screenshot_captured"] is False

    # Ablate only the check for the mutated after-focus observation. The nominal
    # after-detach recovery then exposes the unsafe acceptance this regression guards.
    from unittest.mock import patch
    original_identity_errors = _identity_errors

    def suppress_transient_thread_change(observation, expected_identity, pinned_hwnd):
        if observation.get("window", {}).get("thread_id") == 903:
            return []
        return original_identity_errors(observation, expected_identity, pinned_hwnd)

    with patch(f"{__name__}._identity_errors", side_effect=suppress_transient_thread_change):
        mutant, _ = exercise("after-focus-identity-guard-ablation-negative-control",
                             transient_identity, [
            {"attach_thread_input": {"return": True}, "bring_window_to_top": {"return": True},
             "set_foreground_window": {"return": True}, "detach_thread_input": {"return": True}}
        ])
    assert mutant["terminal_status"] == "FOCUS_CONFIRMED_AFTER_TARGET_ONLY_ACQUISITION"
    assert mutant["terminal_predicate"]["capture_may_continue_to_separate_content_gate"] is True
    results[-1]["negative_control_conclusion"] = "DETECTED_UNSAFE_ADMISSION_AFTER_FOCUS_GUARD_ABLATION"


    record, api = exercise("foreground-target-with-wrong-owner-pid",
        [_observation(expected, "0xA1234", 777)] * (1 + 3 * MAX_ATTEMPTS), [
        {"attach_thread_input": {"return": True}, "bring_window_to_top": {"return": True},
         "set_foreground_window": {"return": True}, "detach_thread_input": {"return": True}}
    ])
    assert record["terminal_status"] == "REJECTED_FOCUS_NOT_CONFIRMED_WITHIN_BUDGET"

    # Required API failure remains a rejection even when the foreground value matches.
    record, api = exercise("required-api-false-even-if-foreground-equals-target",
        [_observation(expected), _observation(expected), _observation(expected, "0xA1234", 9001),
         _observation(expected, "0xA1234", 9001)], [
        {"attach_thread_input": {"return": True}, "bring_window_to_top": {"return": True},
         "set_foreground_window": {"return": False}, "detach_thread_input": {"return": True}}
    ])
    assert record["terminal_status"] == "REJECTED_REQUIRED_API_FAILURE_DESPITE_FOREGROUND_EQUALITY"
    assert record["input_sent"] is False

    record, api = exercise("attachment-cleanup-failure", [_observation(expected), _observation(expected),
        _observation(expected, "0xA1234", 9001), _observation(expected, "0xA1234", 9001)], [
        {"attach_thread_input": {"return": True}, "bring_window_to_top": {"return": True},
         "set_foreground_window": {"return": True}, "detach_thread_input": {"return": False, "last_error": 5}}
    ])
    assert record["terminal_status"] == "REJECTED_ATTACHMENT_CLEANUP_FAILED"
    assert record["terminal_predicate"]["capture_may_continue_to_separate_content_gate"] is False

    record, api = exercise("exception-detach-cleanup", [_observation(expected), _observation(expected)], [
        {"attach_thread_input": {"return": True}, "bring_window_to_top": {"return": True},
         "set_foreground_window": RuntimeError("fixture set failure"),
         "detach_thread_input": {"return": True}}
    ])
    assert record["terminal_status"] == "REJECTED_OBSERVER_API_EXCEPTION"
    assert record["attachment_cleanup_resolved"] is True
    assert record["api_calls"][-1]["api"] == "detach_thread_input"
    assert record["api_calls"][-2]["return"] == "EXCEPTION"
    # Deliberately suppress the identity guard as an offline mutation check. The
    # control must expose that this would admit a foreign-owned window.
    from unittest.mock import patch
    wrong_owner_obs = _observation(expected)
    wrong_owner_obs["window"]["pid"] = 19111
    wrong_owner_post = _observation(expected, "0xA1234", 9001)
    wrong_owner_post["window"]["pid"] = 19111
    with patch(f"{__name__}._identity_errors", return_value=[]):
        mutant, mutant_api = exercise("suppressed-identity-guard-negative-control",
            [wrong_owner_obs, _observation(expected), wrong_owner_post, wrong_owner_post], [
            {"attach_thread_input": {"return": True}, "bring_window_to_top": {"return": True},
             "set_foreground_window": {"return": True}, "detach_thread_input": {"return": True}}
        ])
    assert mutant["terminal_status"] == "FOCUS_CONFIRMED_AFTER_TARGET_ONLY_ACQUISITION"
    assert mutant["final_observation"]["window"]["pid"] != expected["pid"]
    assert mutant["terminal_predicate"]["capture_may_continue_to_separate_content_gate"] is True
    results[-1]["negative_control_conclusion"] = "DETECTED_UNSAFE_ADMISSION_WHEN_IDENTITY_GUARD_SUPPRESSED"

    reply_controls = _load_saved_reply_controls()
    if reply_controls.get("status") != "PASS" or reply_controls.get("negative_control_count") != 29:
        raise AssertionError("preserved Iteration954 exact-row/one-use/fresh-state controls regressed")

    summary = {
        "iteration": iteration,
        "cycle_id": cycle_id,
        "classification": "OFFLINE_CONTROL_EXECUTION_NOT_NATIVE_EVIDENCE",
        "status": "PASS",
        "invocation": f"python tools/kotar_reply_focus_preflight.py --offline-controls --iteration {iteration} --cycle-id {cycle_id}",
        "scope": {
            "native_launch": False, "live_focus": False, "screenshot_capture": False,
            "input": False, "debugger_or_probe": False,
            "focus_model": "injected target-only API fixtures, max ten attempts; not wired to a live adapter",
        },
        "provenance": provenance,
        "controls": results,
        "records": output_records,
        "retained_reply_gate_controls": reply_controls,
        "limitations": [
            "C006's native focus failure cause remains UNKNOWN.",
            "No live efficacy, screenshot readiness, dialogue, reply, named-state, or item-owner result was observed.",
            "The model's stricter attachment-required and API-success predicates are offline-only proposals pending strategic review.",
            "The C006 historical consumer itself is not rewritten or runtime-validated by these controls.",
        ],
    }
    return summary


def _atomic_write(path: Path, value: dict[str, Any]) -> None:
    path = assert_writable_target(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    temporary = assert_writable_target(path.with_suffix(path.suffix + ".tmp"))
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    os.replace(temporary, path)


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--offline-controls", action="store_true",
                        help="run only deterministic fixtures; there is no live/native mode")
    parser.add_argument("--iteration", type=int, default=955)
    parser.add_argument("--cycle-id", default="RE-C007")
    parser.add_argument("--output", type=Path, default=OUTPUT,
                        help="fresh project-local JSON path; existing files are never overwritten")
    args = parser.parse_args(argv)
    if not args.offline_controls:
        parser.error("--offline-controls is required; this artifact has no live mode")
    output = args.output if args.output.is_absolute() else ROOT / args.output
    output = assert_writable_target(output)
    if output.exists():
        raise FileExistsError(f"refusing to overwrite existing evidence: {output}")
    _atomic_write(output, {"iteration": args.iteration, "cycle_id": args.cycle_id, "status": "RUNNING",
                           "classification": "OFFLINE_CONTROL_EXECUTION_NOT_NATIVE_EVIDENCE"})
    try:
        summary = run_offline_controls(
            durable_sink=lambda partial: _atomic_write(output, partial),
            iteration=args.iteration, cycle_id=args.cycle_id)
    except Exception as exc:
        partial = json.loads(output.read_text(encoding="utf-8"))
        partial.update({"status": "FAILED", "error": f"{type(exc).__name__}: {exc}"})
        _atomic_write(output, partial)
        raise
    _atomic_write(output, summary)
    print(json.dumps({"status": summary["status"], "controls": len(summary["controls"]),
                      "evidence": str(output.relative_to(ROOT)),
                      "retained_reply_negative_controls": summary["retained_reply_gate_controls"]["negative_control_count"]},
                     ensure_ascii=False, separators=(",", ":")), flush=True)
    return 0 if summary["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
