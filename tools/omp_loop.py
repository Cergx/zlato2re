"""Check the autonomous profile or open OMP. The operator starts /loop."""
import argparse
import json
from pathlib import Path
import subprocess


ROOT = Path(__file__).resolve().parents[1]
PROFILE = "tools/omp_loop.yml"
ROLES = ("default", "slow", "plan", "task")
DISABLED = ("contextPromotion.enabled", "retry.modelFallback",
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
    return {role: routes[role] for role in ROLES}


def checked_routes(config_args):
    # Query the same overlays, in launch order. Never log the full settings.
    result = subprocess.run(
        ["omp", "config", "list", *config_args, "--json"], cwd=ROOT,
        capture_output=True, text=True, encoding="utf-8", check=True)
    return verify_profile(json.loads(result.stdout))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="No model request")
    args = parser.parse_args()
    config = ["--config", PROFILE]
    routes = checked_routes(config)
    if args.check:
        print(json.dumps(routes, indent=2))
        return 0
    return subprocess.call(["omp", *config, "--offline",
                            "--model", routes["default"]], cwd=ROOT)


if __name__ == "__main__":
    raise SystemExit(main())
