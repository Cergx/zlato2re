"""Verify native OMP settings and check session-bound RE starts."""
import json
from pathlib import Path
import subprocess
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[1]
CONTROL = Path("runs/opencode-control")
COMPACTION = {"compaction.enabled": True, "compaction.midTurnEnabled": True,
              "compaction.thresholdTokens": 160000, "compaction.keepRecentTokens": 20000,
              "compaction.methodOrder": ["soft"]}
DISABLED = ("contextPromotion.enabled", "compaction.modelThresholdsEnabled",
            "retry.modelFallback",
            "retry.rateLimitWalksChain", "retry.usageAwareFallback",
            "retry.waitForUsageReset")


def verify_profile(settings):
    """Reject missing/ignored overlays before starting a model session."""
    routes = settings["modelRoles"]["value"]
    for key in DISABLED:
        if settings[key]["value"] is not False:
            raise RuntimeError(f"Autonomous profile requires {key}=false")
    if settings["retry.maxRetries"]["value"] != 0:
        raise RuntimeError("Autonomous profile requires retry.maxRetries=0")
    for key, value in COMPACTION.items():
        if settings[key]["value"] != value:
            raise RuntimeError(f"Unexpected autonomous setting: {key}")
    return dict(routes)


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


class Primary(NamedTuple):
    session_id: str
    transcript: Path
    markers: Path


def primary_turn(root):
    """Fail closed if the project extension or ownership check is missing."""
    control = root / CONTROL
    if (control / "STOP").exists():
        raise RuntimeError("STOP present")
    binding = control / "primary.json"
    if not binding.exists():
        raise RuntimeError("Missing OMP reservation. Check project extensions and /loop prompt.")
    primary = read_record(binding)
    owner = read_record(control / "owner.json")
    sid = primary.get("session_id")
    if (not isinstance(sid, str) or not sid.replace("-", "").isalnum()
            or sid != owner.get("session_id") or owner.get("environment") != "OMP"
            or owner.get("status") != "active" or not primary.get("pid")
            or owner.get("pid") != primary["pid"]):
        raise RuntimeError("Primary session or PID mismatch. Reconcile ownership first.")
    transcript = Path(primary["session_file"])
    if not transcript.is_absolute() or transcript.suffix != ".jsonl":
        raise RuntimeError("Expected an absolute native OMP transcript path")
    return Primary(sid, transcript, control / "primary-sessions" / sid)


def reserve_begin(primary, iteration):
    """Only a completed native assistant response permits another start."""
    boundary = "initial"
    session = None
    with primary.transcript.open(encoding="utf-8-sig") as source:
        for line in source:
            event = json.loads(line)
            if event.get("type") == "session":
                session = event["id"]
            if event.get("type") == "message":
                msg = event["message"]
                if msg.get("role") == "assistant" and msg.get("stopReason") == "stop":
                    boundary = event["id"]
    if session != primary.session_id or not boundary.isalnum():
        raise RuntimeError("Invalid native session or turn boundary")
    primary.markers.mkdir(parents=True, exist_ok=True)
    try:
        with (primary.markers / f"begin-{boundary}").open("x", encoding="ascii") as ticket:
            ticket.write(str(iteration))
    except FileExistsError:
        raise RuntimeError("One start per response. Return a short handoff now.") from None
