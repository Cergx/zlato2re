import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
EVIDENCE = ROOT / "evidence/native-4813c8-runtime-marker-capture-blocker-20260916.json"
LAUNCHER = ROOT / "runtime/launcher/start-dxwnd.cmd"
INVENTORY = ROOT / "runtime/inventory.json"
data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
launcher = LAUNCHER.read_text(encoding="utf-8")
inventory = json.loads(INVENTORY.read_text(encoding="utf-8"))
assert data["blocker"] == "no_process_and_external_launcher_side_effect_boundary"
assert "E:\\Games\\dxwnd\\dxwnd.exe" in launcher
assert inventory["dxwnd"]["root"] == "E:\\Games\\zlato22"
assert any(v["path"].startswith("E:\\Games\\zlato2\\Saves\\") for v in inventory["original"]["saves"].values())
print({
    "status": "passed",
    "process": "absent",
    "launcher_root": "E:\\Games\\dxwnd",
    "game_root": inventory["dxwnd"]["root"],
    "runtime_capture": "blocked",
})
