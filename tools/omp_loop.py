"""Check the autonomous profile or open OMP. The operator starts /loop."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import uuid


ROOT = Path(__file__).resolve().parents[1]
PROFILE = "tools/omp_loop.yml"
CONTROL = Path("runs/opencode-control")
SESSION_ENV = "ZLATO2RE_OMP_PRIMARY"
TOOLS = "read,edit,write,bash,grep,glob,wait,todo"
INSTRUCTIONS = (
    "Follow docs/OMP_AUTONOMOUS.md. One /loop prompt = one milestone. "
    "Verify the current owner against runs/opencode-control/primary.json. "
    "After one finish or one recovery/review/reporting handoff, end this response "
    "with a short result and next step. Never begin again in this response. "
    "The native loop supplies the next prompt. No external searches or URL reads."
)
COMPACTION = {"compaction.enabled": True, "compaction.midTurnEnabled": True,
              "compaction.thresholdTokens": 160000, "compaction.keepRecentTokens": 20000,
              "compaction.methodOrder": ["soft"]}
ROLES = ("default", "slow", "plan", "task")
DISABLED = ("contextPromotion.enabled", "compaction.modelThresholdsEnabled",
            "advisor.enabled", "autolearn.enabled", "retry.modelFallback",
            "retry.rateLimitWalksChain", "retry.usageAwareFallback",
            "retry.waitForUsageReset")


def verify_profile(settings):
    """Reject missing/ignored overlays before starting a model session."""
    routes = settings["modelRoles"]["value"]
    for role in ROLES:
        if not routes.get(role, "").startswith("opencode-go/"):
            raise RuntimeError(f"Unexpected autonomous provider for @{role}")
    for key in DISABLED:
        if settings[key]["value"] is not False:
            raise RuntimeError(f"Autonomous profile requires {key}=false")
    if settings["retry.maxRetries"]["value"] != 0:
        raise RuntimeError("Autonomous profile requires retry.maxRetries=0")
    for key, value in COMPACTION.items():
        if settings[key]["value"] != value:
            raise RuntimeError(f"Unexpected autonomous setting: {key}")
    return {role: routes[role] for role in ROLES}


def checked_routes(config_args):
    # Query the same overlays, in launch order. Never log the full settings.
    result = subprocess.run(
        ["omp", "config", "list", *config_args, "--json"], cwd=ROOT,
        capture_output=True, text=True, encoding="utf-8", check=True)
    return verify_profile(json.loads(result.stdout))


def read_record(path):
    record = json.loads(path.read_text(encoding="utf-8-sig"))
    if not isinstance(record, dict):
        raise RuntimeError(f"Invalid record: {path}")
    return record


def primary_turn(root):
    """Bind the workflow CLI to a launched primary and its native transcript."""
    control = root / CONTROL
    binding = control / "primary.json"
    sid = os.environ.get(SESSION_ENV)
    if (control / "STOP").exists():
        raise RuntimeError("STOP present")
    if not sid and not binding.exists():
        return None  # ordinary workflow maintenance outside the launcher
    primary = read_record(binding)
    owner = read_record(control / "owner.json")
    if (not sid or sid != primary.get("session_id") or sid != owner.get("session_id")
            or owner.get("environment") != "OMP" or owner.get("status") != "active"
            or not primary.get("pid") or owner.get("pid") != primary["pid"]):
        raise RuntimeError("Primary session or PID mismatch. Reconcile ownership first.")
    return control / "primary-sessions" / sid


def reserve_begin(directory, iteration):
    """Only a completed native assistant response permits another start."""
    files = list(directory.glob("*.jsonl"))
    if len(files) != 1:
        raise RuntimeError("Expected one native primary transcript")
    boundary = "initial"
    session = None
    with files[0].open(encoding="utf-8-sig") as source:
        for line in source:
            event = json.loads(line)
            if event.get("type") == "session":
                session = event["id"]
            if event.get("type") == "message":
                msg = event["message"]
                if msg.get("role") == "assistant" and msg.get("stopReason") == "stop":
                    boundary = event["id"]
    if session != directory.name or not boundary.isalnum():
        raise RuntimeError("Invalid native session or turn boundary")
    try:
        with (directory / f"begin-{boundary}").open("x", encoding="ascii") as ticket:
            ticket.write(str(iteration))
    except FileExistsError:
        raise RuntimeError("One start per response. Return a short handoff now.") from None


def blocker(control):
    if (control / "STOP").exists():
        return "STOP present"
    if (control / "primary.json").exists():
        return "Existing primary.json reservation"
    if (control / "owner.json").exists():
        owner = read_record(control / "owner.json")
        if owner.get("status") != "released":
            return f"Unreleased owner PID {owner.get('pid')}, session {owner.get('session_id')}"
    return None


def launch(config, model):
    control = ROOT / CONTROL
    control.mkdir(parents=True, exist_ok=True)
    reason = blocker(control)
    if reason:
        raise RuntimeError(f"{reason}. Follow docs/OMP_AUTONOMOUS.md before launch.")
    sid = str(uuid.uuid4())
    directory = control / "primary-sessions" / sid
    binding = control / "primary.json"
    command = ["omp", *config, "--offline", "--no-tools", "--tools", TOOLS,
               "--session-id", sid, "--session-dir", str(directory),
               "--append-system-prompt", INSTRUCTIONS, "--model", model]
    handle = binding.open("x", encoding="utf-8")
    process = None
    try:
        with handle:
            directory.mkdir(parents=True)
            process = subprocess.Popen(command, cwd=ROOT, env={**os.environ, SESSION_ENV: sid})
            json.dump({"session_id": sid, "pid": process.pid}, handle)
        return process.wait()
    finally:
        if process is None or (process.poll() is not None and read_record(binding).get("session_id") == sid):
            binding.unlink()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="No model request")
    args = parser.parse_args()
    config = ["--config", PROFILE]
    routes = checked_routes(config)
    if args.check:
        print(json.dumps(routes, indent=2))
        if reason := blocker(ROOT / CONTROL):
            print(f"Profile verified. Launch blocked: {reason}", file=sys.stderr)
        return 0
    return launch(config, routes["default"])


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (RuntimeError, OSError, json.JSONDecodeError) as exc:
        raise SystemExit(str(exc)) from exc
