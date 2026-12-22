from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import uuid
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from automation.host_paths import ROOT, assert_writable_target

AGENTS = {
    "re-strategist": ("@slow", "read,grep,glob,find,edit,write,bash,eval"),
    "re-results-reporter": ("@task", "read,grep,glob,edit"),
}

# OMP's --skills takes glob patterns. Only pass literal names from the
# assignment, never globs or arbitrary text from a review brief.
# Keep lifecycle skills available. Session-specific skills require a named brief.
REVIEW_SKILLS = (
    "zlato2re-in-cycle-plan-revision",
    "zlato2re-cycle-close-gates",
    "zlato2re-cycle-transition-gate",
    "zlato2re-workflow-gate-ordering",
    "zlato2re-claim-verification-discipline",
    "surgical-edit-boundary-verify",
    "zlato2re-scope-joined-consumer-before-cycle",
    "zlato2re-save-record-instance",
    "zlato2re-journey-map-exit-select",
    "zlato2re-exit-marker-scheduled-approach",
    "zlato2re-graphical-journey-persistence",
    "zlato2re-gated-production-widget-consumer",
)


def skill_options(agent, assignment, all_skills=False):
    if agent != "re-strategist" or all_skills:
        return []
    names = re.findall(r"skill://([A-Za-z0-9_][A-Za-z0-9_-]*)", assignment)
    return ["--skills", ",".join(dict.fromkeys((*REVIEW_SKILLS, *names)))]


def checked_routes(config_args):
    """Read the operator's current roles without imposing a settings profile."""
    result = subprocess.run(
        ["omp", "config", "list", *config_args, "--json"], cwd=ROOT,
        capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(result.stdout)["modelRoles"]["value"]


def configured_role_route(roles, role):
    """Require the OMP role to exist, without restricting its current model route."""
    role_key = role[1:] if role.startswith("@") else role
    route = roles.get(role_key)
    if not isinstance(route, str) or not route.strip():
        raise RuntimeError(f"OMP role is not configured: {role}")
    return route


def inspect_definition(body, agent, role, tools):
    parts = body.split("---", 2)
    if len(parts) != 3:
        raise ValueError("invalid specialist definition")
    header = {}
    for line in parts[1].splitlines():
        if ":" in line:
            key, value = line.split(":", 1)
            header[key.strip()] = value.strip()
    if header.get("name", "").strip('"') != agent:
        raise RuntimeError("specialist definition identity mismatch")
    if header.get("model", "").strip().strip('"') != role:
        raise RuntimeError("specialist definition no longer selects the required OMP role")
    definition_tools = header.get("tools", "").strip().strip("[]").replace(" ", "")
    if definition_tools != tools:
        raise RuntimeError(f"specialist tool allowlist changed: {definition_tools!r}")
    if (header.get("prewalk", "").strip() != "false"
            or header.get("advisor", "").strip() != "false"
            or header.get("spawns", "").strip() != "[]"):
        raise RuntimeError("specialist prewalk/advisor/spawn policy changed")
    runtime_tools = ",".join(name for name in tools.split(",") if name != "find")
    return parts[2].strip(), runtime_tools, header


def invoked_role(command):
    selectors = [command[index + 1] for index, token in enumerate(command[:-1]) if token == "--model"]
    return selectors[0] if len(selectors) == 1 else None


def analyze_execution(agent, role, command, definition_path, definition_name,
                      definition_sha256, returncode, events):
    expected_path = f".omp/agents/{agent}.md"
    identity_verified = (
        definition_name == agent
        and definition_path == expected_path
        and isinstance(definition_sha256, str)
        and bool(definition_sha256)
    )
    role_verified = invoked_role(command) == role
    messages = [
        event.get("message", {})
        for event in events
        if isinstance(event, dict) and isinstance(event.get("message"), dict)
    ]
    usage = [
        message for message in messages
        if message.get("role") == "assistant"
        and isinstance(message.get("provider"), str) and message["provider"].strip()
        and isinstance(message.get("model"), str) and message["model"].strip()
    ]
    # A provider error that the runtime restarted and then recovered does not
    # make the run bad: the restart supersedes every event before its last
    # auto_retry_start or agent_start.
    retry_starts = [
        index for index, event in enumerate(events)
        if isinstance(event, dict)
        and event.get("type") in {"auto_retry_start", "agent_start"}
    ]
    scan_from = retry_starts[-1] + 1 if retry_starts else 0
    bad_outcome = False
    for index, event in enumerate(events):
        if isinstance(event, dict) and event.get("type") == "session_exit":
            data = event.get("data")
            if not isinstance(data, dict) or data.get("kind") != "normal":
                bad_outcome = True
            continue
        if index < scan_from:
            continue
        if not isinstance(event, dict):
            bad_outcome = True
            continue
        event_type = event.get("type")
        if event_type in {"message", "message_end", "turn_end"}:
            message = event.get("message")
            if not isinstance(message, dict) or message.get("stopReason") in {"error", "aborted"}:
                bad_outcome = True
    final_messages = [
        message for message in messages
        if message.get("role") == "assistant" and message.get("stopReason") == "stop"
    ]
    result_text = "\n".join(
        part.get("text", "")
        for message in final_messages[-1:]
        for part in message.get("content", [])
        if isinstance(part, dict) and part.get("type") == "text"
    ).strip()
    checks = {
        "role_verified": role_verified,
        "agent_identity_verified": identity_verified,
        "execution_succeeded": returncode == 0 and not bad_outcome,
        "usage_verified": bool(usage),
        "result_verified": bool(final_messages) and bool(result_text),
    }
    checks["execution_verified"] = all(checks.values())
    checks.update(
        bad_outcome=bad_outcome,
        observed_usage=sorted({
            (message["provider"], message["model"]) for message in usage
        }),
        result_text=result_text,
        tool_errors=[
            event.get("toolName") for event in events
            if isinstance(event, dict) and event.get("type") == "tool_execution_end"
            and event.get("isError") is True
        ],
    )
    return checks


def reading_guide(agent):
    """Resolve line ranges at dispatch. Missing headings never block recovery."""
    guide = ["Read AGENTS.md once. Use these live ranges for the workflow "
             "and expand for cross-references, recovery or a changed file. "
             "After truncation read only the missing range."]
    strategist = agent == "re-strategist"
    paths = ["docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md"]
    if strategist:
        paths.append("AUTONOMOUS_RE_STATE.md")
    for path in paths:
        try:
            lines = (ROOT / path).read_text(encoding="utf-8").splitlines()
        except (OSError, UnicodeError):
            continue
        if path == "AUTONOMOUS_RE_STATE.md":
            ends = [i for i, line in enumerate(lines, 1) if line.startswith("- Current NEXT:")]
            if len(ends) == 1:
                guide.append(f"STATE header: {path}:1-{ends[0]}. Check current operator "
                             "notes by search. Look up board items by ID or feature.")
            continue
        headings = [(i, s[3:]) for i, s in enumerate(lines, 1) if s.startswith("## ")]
        topics = ("Scope of", "Ownership after", "Original-runtime", "Review decisions",
                  "Fresh, compact", "Strategic transition", "Machine-readable", "Optimization") if strategist else (
                      "Ownership after", "Fresh, compact", "Results reporting")
        for index, (start, name) in enumerate(headings):
            if name.startswith(topics):
                end = headings[index+1][0] - 1 if index+1 < len(headings) else len(lines)
                guide.append(f"{path}:{start}-{end} {name}")
    return "\n".join(guide) + "\n"


def session_usage(events):
    # Session messages only. The same events can also be mirrored in stdout.
    totals = {}
    for event in events:
        message = event.get("message") if isinstance(event, dict) else None
        if not isinstance(message, dict) or message.get("role") != "assistant":
            continue
        usage = message.get("usage")
        if isinstance(usage, dict):
            for key in ("input", "output", "cacheRead", "cacheWrite"):
                value = usage.get(key)
                if type(value) is int and value >= 0:
                    totals[key] = totals.get(key, 0) + value
    return totals


def specialist_prompt(agent, role, assignment, specialist_body):
    review = ""
    if agent == "re-strategist":
        review = (
            "For an interval review, deliver the verdict AND its implementation "
            "in this single dispatch, even if the brief only asks for a recommendation. "
            "Prepare the chosen revision or closure and successor, archives and ready "
            "receipt per workflow. For recovery, complete only the missing work. "
            "Leave activation, STATE and reporting to their owners. "
            "Derive runtime scope afresh from AGENTS.md, live STATE and current operator "
            "instructions. Do not copy launch caps or offline restrictions from earlier "
            "sessions. Plan a discriminating native measurement when needed. "
        )
    return (
        "You are executing the exact existing project specialist definition below, as the specialist itself. "
        "Do not delegate, launch agents/advisors, or act as a separate autonomous controller. "
        f"Assignment source file: {assignment.as_posix()}. Read it and obey it. "
        "Use the shared current checkout; no isolated worktree. "
        + review + "\n" + reading_guide(agent) +
        "The optional semantic find tool is disabled. Use supplied paths and ordinary read/grep/glob. "
        f"EXISTING SPECIALIST DEFINITION ({agent}; role {role}):\n{specialist_body}"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Run one bounded existing OMP specialist definition.")
    parser.add_argument("--agent", choices=AGENTS, required=True)
    parser.add_argument("--assignment-file", required=True)
    parser.add_argument("--all-skills", action="store_true",
                        help="Use ordinary OMP skill discovery for a broad review")
    parser.add_argument("--timeout", type=int, default=900)
    args = parser.parse_args()
    if not 1 <= args.timeout <= 3600:
        parser.error("--timeout must be in 1..3600 seconds")
    assignment = Path(args.assignment_file).expanduser().resolve(strict=True)
    if not assignment.is_file() or not (assignment == ROOT or ROOT in assignment.parents):
        parser.error("assignment file must be inside project_root")
    brief = (assignment.read_text(encoding="utf-8")
             if args.agent == "re-strategist" and not args.all_skills else "")
    skills = skill_options(args.agent, brief, args.all_skills)
    run_dir = assert_writable_target(ROOT / "runs" / "opencode-migration", label="bridge artifacts")
    run_dir.mkdir(parents=True, exist_ok=True)
    stamp = dt.datetime.now(dt.timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    run_id = f"{stamp}-{uuid.uuid4().hex[:8]}"
    definition = ROOT / ".omp" / "agents" / f"{args.agent}.md"
    body = definition.read_text(encoding="utf-8")
    role, tools = AGENTS[args.agent]
    specialist_body, runtime_tools, header = inspect_definition(body, args.agent, role, tools)
    definition_path = definition.relative_to(ROOT).as_posix()
    definition_sha256 = hashlib.sha256(body.encode()).hexdigest()
    session_dir = run_dir / "omp-sessions" / run_id
    assert_writable_target(session_dir, label="OMP session directory")
    session_dir.mkdir(parents=True, exist_ok=False)
    overlay = assert_writable_target(session_dir / "bounded-config.yml")
    overlay.write_text(
        "find:\n  enabled: 'off'\nadvisor:\n  enabled: false\n"
        "prewalk:\n  enabled: false\n  auto: 'off'\n", encoding="utf-8")
    config = ["--config", overlay.relative_to(ROOT).as_posix()]
    role_route_snapshot = configured_role_route(checked_routes(config), role)
    lock = run_dir / f"{args.agent}.lock"
    assert_writable_target(lock, label="bridge lock")
    try:
        fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
    except FileExistsError:
        print(f"specialist already locked: {lock}", file=sys.stderr)
        return 3
    os.write(fd, json.dumps({"pid": os.getpid(), "run_id": run_id}).encode())
    os.close(fd)
    prompt = specialist_prompt(args.agent, role, assignment, specialist_body)
    prompt_file = run_dir / f"{run_id}-prompt.txt"
    log = run_dir / f"{run_id}.json"
    assert_writable_target(prompt_file, label="bridge prompt")
    assert_writable_target(log, label="bridge log")
    prompt_file.write_text(prompt, encoding="utf-8")
    command = [
        "omp", "-p", "--model", role, "--tools", runtime_tools, "--mode", "json",
        *skills,
        "--session-dir", session_dir.relative_to(ROOT).as_posix(),
        "--no-title", "--no-prewalk", *config,
        "--max-time", f"{args.timeout}s", f"@{prompt_file}",
    ]
    record = {
        "schema": 1, "run_id": run_id, "agent": args.agent, "role": role,
        "configured_role_route": role_route_snapshot, "tools": runtime_tools,
        "definition_tools": tools, "disabled_optional_tools": ["find"],
        "definition": definition_path, "definition_name": header["name"].strip('"'),
        "definition_sha256": definition_sha256,
        "assignment_file": assignment.as_posix(), "started_utc": dt.datetime.now(dt.timezone.utc).isoformat(),
        "command": command,
    }
    try:
        proc = subprocess.Popen(
            command,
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
        session_start = len(events)
        if session_path:
            for line in session_path.read_text(encoding="utf-8").splitlines():
                try:
                    events.append(json.loads(line))
                except json.JSONDecodeError:
                    continue
        record["session_tokens"] = session_usage(events[session_start:])
        verification = analyze_execution(
            args.agent, role, command, definition_path, header["name"].strip('"'),
            definition_sha256, returncode, events,
        )
        result_text = verification.pop("result_text")
        observed_usage = verification.pop("observed_usage")
        record.update(
            returncode=returncode, stdout=stdout, stderr=stderr,
            finished_utc=dt.datetime.now(dt.timezone.utc).isoformat(),
            **verification,
            observed_usage=[
                {"provider": provider, "model": model}
                for provider, model in observed_usage
            ],
        )
        result_path = assert_writable_target(run_dir / f"{run_id}-result.md")
        result_path.write_text(result_text + "\n", encoding="utf-8")
        record["result_file"] = result_path.relative_to(ROOT).as_posix()
        record["result_verified"] = (
            record["result_verified"]
            and result_path.read_text(encoding="utf-8") == result_text + "\n"
        )
        record["execution_verified"] = all((
            record["role_verified"], record["agent_identity_verified"],
            record["execution_succeeded"], record["usage_verified"], record["result_verified"],
        ))
        record["status"] = "completed" if record["execution_verified"] else "execution-unverified"
        log.write_text(json.dumps(record, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        lock.unlink(missing_ok=True)
        print(json.dumps({
            "status": record["status"], "receipt": str(log), "result": str(result_path),
            "returncode": returncode, "role_verified": record["role_verified"],
            "agent_identity_verified": record["agent_identity_verified"],
            "execution_verified": record["execution_verified"],
        }))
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
