from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import subprocess
import uuid
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from automation.host_paths import ROOT, assert_writable_target

AGENTS = {
    "re-strategist": ("@slow", "openai-codex/gpt-6.1-sol:high", "read,grep,glob,find,edit,write,bash,eval"),
    "re-results-reporter": ("@task", "openai-codex/gpt-6-luna:medium", "read,grep,glob,edit"),
}


def main() -> int:
    parser = argparse.ArgumentParser(description="Run one bounded existing OMP specialist definition.")
    parser.add_argument("--agent", choices=AGENTS, required=True)
    parser.add_argument("--assignment-file", required=True)
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()
    if not 1 <= args.timeout <= 3600:
        parser.error("--timeout must be in 1..3600 seconds")
    assignment = Path(args.assignment_file).expanduser().resolve(strict=True)
    if not assignment.is_file() or not (assignment == ROOT or ROOT in assignment.parents):
        parser.error("assignment file must be inside project_root")
    run_dir = assert_writable_target(ROOT / "runs" / "opencode-migration", label="bridge artifacts")
    run_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = f"{stamp}-{uuid.uuid4().hex[:8]}"
    definition = ROOT / ".omp" / "agents" / f"{args.agent}.md"
    body = definition.read_text(encoding="utf-8")
    parts = body.split("---", 2)
    if len(parts) != 3:
        raise ValueError(f"invalid specialist definition: {definition}")
    specialist_body = parts[2].strip()
    role, expected_model, tools = AGENTS[args.agent]
    header = dict(line.split(":", 1) for line in parts[1].splitlines() if ":" in line)
    if header.get("model", "").strip().strip('"') != role:
        raise RuntimeError("specialist definition no longer selects the required existing role")
    definition_tools = header.get("tools", "").strip().strip("[]").replace(" ", "")
    if definition_tools != tools:
        raise RuntimeError(f"specialist tool allowlist changed: {definition_tools!r}")
    runtime_tools = ",".join(name for name in tools.split(",") if name != "find")
    if header.get("prewalk", "").strip() != "false" or header.get("advisor", "").strip() != "false" or header.get("spawns", "").strip() != "[]":
        raise RuntimeError("specialist prewalk/advisor/spawn policy changed")
    role_key = role[1:]
    config_proc = subprocess.run(["omp", "config", "get", "modelRoles", "--json"], cwd=ROOT,
                                 capture_output=True, text=True, encoding="utf-8", errors="replace", check=True)
    roles = json.loads(config_proc.stdout)["value"]
    configured_model = roles.get(role_key)
    if configured_model != expected_model:
        raise RuntimeError(f"configured {role} route mismatch: {configured_model!r}")
    lock = run_dir / f"{args.agent}.lock"
    assert_writable_target(lock, label="bridge lock")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        print(f"specialist already locked: {lock}", file=sys.stderr)
        return 3
    os.write(fd, json.dumps({"pid": os.getpid(), "run_id": run_id}).encode())
    os.close(fd)
    session_dir = run_dir / "omp-sessions" / run_id
    assert_writable_target(session_dir, label="OMP session directory")
    session_dir.mkdir(parents=True, exist_ok=False)
    overlay = assert_writable_target(session_dir / "bounded-config.yml")
    overlay.write_text(
        "find:\n  enabled: 'off'\nadvisor:\n  enabled: false\n"
        "prewalk:\n  enabled: false\n  auto: 'off'\n"
        "retry:\n  modelFallback: false\n  maxRetries: 1\n"
        "autolearn:\n  enabled: false\n", encoding="utf-8")
    prompt = (
        "You are executing the exact existing project specialist definition below, as the specialist itself. "
        "Do not delegate, launch agents/advisors, or act as a separate autonomous controller. "
        f"Assignment source file: {assignment.as_posix()}. Read it and obey it. "
        "Use the shared current checkout; no isolated worktree.\n\n"
        "The optional semantic find tool is disabled in this bounded session: its external judge "
        "is unavailable. Use supplied paths and ordinary read/grep/glob, not a paid judge. "
        f"EXISTING SPECIALIST DEFINITION ({args.agent}; role {role}):\n{specialist_body}"
    )
    prompt_file = run_dir / f"{run_id}-prompt.txt"
    log = run_dir / f"{run_id}.json"
    assert_writable_target(prompt_file, label="bridge prompt")
    assert_writable_target(log, label="bridge log")
    prompt_file.write_text(prompt, encoding="utf-8")
    record = {
        "schema": 1, "run_id": run_id, "agent": args.agent, "role": role,
        "expected_model": expected_model, "configured_model": configured_model, "tools": runtime_tools,
        "definition_tools": tools, "disabled_optional_tools": ["find"],
        "definition": definition.relative_to(ROOT).as_posix(),
        "definition_sha256": hashlib.sha256(body.encode()).hexdigest(),
        "assignment_file": assignment.as_posix(), "started_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "command": ["omp", "-p", "--model", role, "--tools", runtime_tools, "--mode", "json",
                    "--session-dir", session_dir.relative_to(ROOT).as_posix(),
                    "--no-title", "--no-prewalk", "--config", overlay.relative_to(ROOT).as_posix(),
                    "--max-time", f"{args.timeout}s"],
    }
    try:
        proc = subprocess.Popen(
            ["omp", "-p", "--model", role, "--tools", runtime_tools, "--mode", "json",
             "--session-dir", str(session_dir.relative_to(ROOT)),
             "--no-title", "--no-prewalk", "--config", str(overlay),
             "--max-time", f"{args.timeout}s", f"@{prompt_file}"],
            cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
            encoding="utf-8", errors="replace",
        )
        lock.write_text(json.dumps({"pid": os.getpid(), "omp_pid": proc.pid, "run_id": run_id}), encoding="utf-8")
        stdout, stderr = proc.communicate(timeout=args.timeout + 30)
        returncode = proc.returncode
        record.update(returncode=returncode, stdout=stdout, stderr=stderr,
                      finished_utc=dt.datetime.now(dt.timezone.utc).isoformat())
        session_path = next(session_dir.glob("**/*.jsonl"), None)
        if session_path:
            record["session_file"] = session_path.relative_to(ROOT).as_posix()
        events = []
        for line in stdout.splitlines():
            try:
                events.append(json.loads(line))
            except json.JSONDecodeError:
                continue
        if session_path:
            for line in session_path.read_text(encoding="utf-8").splitlines():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        changes = [event for event in events if event.get("type") == "model_change"]
        levels = [event for event in events if event.get("type") == "thinking_level_change"]
        messages = [event.get("message", {}) for event in events]
        usage = [message for message in messages if message.get("role") == "assistant" and message.get("provider") and message.get("model")]
        model = changes[0].get("model") if changes else None
        level = levels[0].get("thinkingLevel") if levels else None
        route_provider = usage[0].get("provider") if usage else None
        usage_models = sorted({message.get("model") for message in usage})
        expected_provider, expected_route = expected_model.rsplit("/", 1)
        expected_name, expected_level = expected_route.rsplit(":", 1)
        expected_model_id = f"{expected_provider}/{expected_name}"
        observed_model_id = model if model and "/" in model else f"{expected_provider}/{model}" if model else None
        bad_outcome = any(
            (event.get("type") in {"message", "message_end", "turn_end"}
             and event.get("message", {}).get("stopReason") in {"error", "aborted"})
            or (event.get("type") == "session_exit" and event.get("data", {}).get("kind") != "normal")
            for event in events
        )
        record["observed_model"] = model
        record["observed_thinking_level"] = level
        record["observed_provider"] = route_provider
        record["observed_usage_models"] = usage_models
        record["bad_outcome"] = bad_outcome
        record["tool_errors"] = [
            event.get("toolName") for event in events
            if event.get("type") == "tool_execution_end" and event.get("isError") is True
        ]
        record["routing_verified"] = (
            observed_model_id == expected_model_id and level == expected_level
            and bool(usage) and all(message.get("provider") == expected_provider for message in usage)
            and all(message.get("model") == expected_name for message in usage)
        )
        record["status"] = "completed" if proc.returncode == 0 and record["routing_verified"] and not bad_outcome else "routing-mismatch"
        final_messages = [message for message in messages if message.get("role") == "assistant"
                          and message.get("stopReason") == "stop"]
        result_text = "\n".join(
            part.get("text", "") for message in final_messages[-1:]
            for part in message.get("content", []) if part.get("type") == "text"
        ).strip()
        result_path = assert_writable_target(run_dir / f"{run_id}-result.md")
        result_path.write_text(result_text + "\n", encoding="utf-8")
        record["result_file"] = result_path.relative_to(ROOT).as_posix()
        if not result_text:
            record["status"] = "missing-final-result"
        log.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        lock.unlink(missing_ok=True)
        print(json.dumps({"status": record["status"], "receipt": str(log), "result": str(result_path),
                          "returncode": returncode, "routing_verified": record["routing_verified"]}))
        return 0 if record["status"] == "completed" else 4
    except subprocess.TimeoutExpired as exc:
        def timeout_text(value):
            return value.decode("utf-8", errors="replace") if isinstance(value, bytes) else value or ""
        record.update(status="timeout", stdout=timeout_text(exc.stdout), stderr=timeout_text(exc.stderr))
        log.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(json.dumps({"status": "timeout", "receipt": str(log), "result": str(log), "lock": str(lock)}))
        return 124


if __name__ == "__main__":
    raise SystemExit(main())
