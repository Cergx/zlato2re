from __future__ import annotations

import ast
import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from automation.host_paths import assert_writable_target, resolve_host_path

PROJECT = resolve_host_path("project_root", must_exist=True).resolve()
BASE = PROJECT / "runs" / "iteration1381-c083-joined-target-action" / "observe.py"
RUN = PROJECT / "runs" / "iteration1381-c083-joined-target-action-r2"
PROTECTED = tuple(resolve_host_path(k, must_exist=True).resolve()
                  for k in ("authoritative_zlato2", "authoritative_dxwnd", "legacy_zlato2"))
if not BASE.is_file():
    raise FileNotFoundError(BASE)
RUN = assert_writable_target(RUN).resolve()
if not RUN.is_relative_to(PROJECT) or any(RUN.is_relative_to(p) for p in PROTECTED):
    raise RuntimeError(f"unsafe target run path: {RUN}")
if RUN.resolve() != (PROJECT / "runs" / "iteration1381-c083-joined-target-action-r2").resolve():
    raise RuntimeError(f"unexpected target run: {RUN}")
for name in ("observe.py", "execution-manifest.json", "route-observation.json",
             "baseline.png", "target-point-selection.ready.json", "target-point.json"):
    if (RUN / name).exists():
        raise FileExistsError(f"refusing to overwrite existing iteration artifact: {RUN / name}")

text = BASE.read_text(encoding="utf-8")
patches: list[dict[str, str | int]] = []

def sub(old: str, new: str, count: int = 1) -> None:
    global text
    actual = text.count(old)
    if actual != count:
        raise RuntimeError(f"patch anchor count {actual}, expected {count}: {old!r}")
    text = text.replace(old, new)
    patches.append({"old": old, "new": new, "count": count})

sub('''if RUN.resolve() != (PROJECT / "runs" / "iteration1381-c083-joined-target-action").resolve():''',
    '''if RUN.resolve() != (PROJECT / "runs" / "iteration1381-c083-joined-target-action-r2").resolve():''')
sub('''raise FileExistsError("refusing to overwrite Iteration1381 joined target-action evidence")''',
    '''raise FileExistsError("refusing to overwrite Iteration1381 corrected joined target-action evidence")''')
sub('''"stdout_log": "runs/iteration1381-c083-joined-target-action/harness-stdout.log"''',
    '''"stdout_log": "runs/iteration1381-c083-joined-target-action-r2/harness-stdout.log"''')
sub('''    deadline = time.monotonic() + 120.0''',
    '''    deadline = time.monotonic() + 45.0''')
sub('''        if time.monotonic() >= deadline:
            raise TimeoutError("no baseline-bound point selection arrived within 120 seconds")''',
    '''        if time.monotonic() >= deadline:
            raise TimeoutError("no baseline-bound point selection arrived within 45 seconds")''')
sub('''original_hover = menu._hover
HOVERS = iter([((1,1), "one point selected against this run's fresh baseline; target identity and hostility remain unknown")])''',
    '''def fresh_gameplay_gate(hwnd, baseline_path):
    if U.GetForegroundWindow() != hwnd:
        raise RuntimeError("owned game is not foreground; refusing pointer input")
    current = menu._grab(hwnd).convert("RGB")
    stats = menu._stats(current)
    if current.size != (1024, 768) or stats["content_ratio"] <= 0.05:
        raise RuntimeError(f"not a verified 1024x768 gameplay frame: size={current.size}, stats={stats}")
    with Image.open(baseline_path) as opened:
        baseline_image = opened.convert("RGB")
    if baseline_image.size != current.size:
        raise RuntimeError(f"baseline/client size mismatch: {baseline_image.size} != {current.size}")
    hud_box = (0, 610, 230, 768)
    hud_score = sum(ImageStat.Stat(ImageChops.difference(
        current.crop(hud_box), baseline_image.crop(hud_box))).mean) / 3
    threshold = 18.0
    if hud_score > threshold:
        failed = assert_writable_target(RUN / "failed-same-baseline-gameplay-gate.png")
        current.save(failed)
        raise RuntimeError(f"same-baseline gameplay HUD gate failed: score={hud_score}, threshold={threshold}")
    path = assert_writable_target(RUN / "same-baseline-gameplay-gate.png")
    current.save(path)
    OBSERVATION["screenshot_gates"].append({
        "expected": "same-baseline-gameplay",
        "score_rgb_mean_by_roi": {"bottom_hud": hud_score},
        "threshold": threshold,
        "path": str(path.relative_to(PROJECT)),
        "reference": str(baseline_path.relative_to(PROJECT)),
        "baseline_sha256": hashlib.sha256(baseline_path.read_bytes()).hexdigest(),
        "foreground_verified": True,
    })
    save_observation()
    return current

original_hover = menu._hover
HOVERS = iter([((1,1), "one point selected against this run's fresh baseline; target identity and hostility remain unknown")])''')
sub('''    screen_gate(hwnd,"gameplay")
    action = original_hover(hwnd,point[0],point[1],seconds=seconds)''',
    '''    fresh_gameplay_gate(hwnd, baseline_path)
    action = original_hover(hwnd,point[0],point[1],seconds=seconds)''')

output = assert_writable_target(RUN / "observe.py")
output.write_text(text, encoding="utf-8")
ast.parse(text, filename=str(output))
manifest = {
    "iteration": 1381,
    "base_script": str(BASE.relative_to(PROJECT)),
    "base_sha256": hashlib.sha256(BASE.read_bytes()).hexdigest(),
    "built_script": str(output.relative_to(PROJECT)),
    "built_sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
    "patches": patches,
    "compile_check": "ast.parse passed",
    "input_scope": "three screenshot-gated menu drags, one fresh-baseline SHA256/PID-bound point, a bounded same-baseline HUD/foreground gate, one pointer-only hover; no mouse button or gameplay action",
    "r1_correction": "R1's post-selection whole-scene comparison used an old static gameplay reference and rejected ordinary scene animation; R2 compares a stable bottom-HUD ROI against the exact fresh same-process baseline and limits point wait to45 seconds.",
}
assert_writable_target(RUN / "build-manifest.json").write_text(
    json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps({"built": str(output), "sha256": manifest["built_sha256"],
                  "patch_count": len(patches), "compile_check": manifest["compile_check"],
                  "target": str(RUN)}, indent=2))
