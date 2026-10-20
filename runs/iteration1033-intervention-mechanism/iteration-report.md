# Iteration1033 — RE-C031 r2 (G3, 2/3) — the mechanism is proven, the observation is not

**Outcome**: the intervention's **game-side fidelity is proven** (the game loads the repacked pak and the ordinary
route runs with it), but the harness's own baseline check rejects the base-tree route and the in-flow injection did
not fire at runtime. **No observation was made, no gate was confirmed, and the predicate stays UNKNOWN.** No
production code changed.

## What is proven

**The game loads the repacked pak.** In the base-tree attempt the harness's `reset()` installed the verified repack
into the disposable work tree and the game started and ran the ordinary Kotar route with it: the work tree's pak
digest read **while the game was running** was the repack's
`10d7b95c54055084e01c9b3922d30f4e074918a3d63076b51c0baa618513030c`, and the HUD, the dialogue and the route all
worked ⇒ the repack's **format fidelity against the game's own reader is established**, and the possible tooling
negative (the game refusing the repack) did **not** occur.

**The harness refuses a modified baseline.** The same attempt failed with `RuntimeError: reset baseline verification
failed` — the harness verifies the work tree against `runtime/disposable/baseline.json` ⇒ the swap must happen
*inside* the flow, after the reset.

**The in-flow injection did not fire.** It was written into a run-local copy of the established observer
(`runs/iteration1033-d0-intervention/observer_1033.py` — the 987 artifact stayed untouched), patching the harness
template's launcher line. The mechanical chain check passed (the observer text compiles, the patched template
compiles, the swap call precedes the launcher line, the launcher line stays intact) but at **runtime** no marker file
was written and the work tree's pak stayed pristine while the game ran ⇒ the swap never executed.

## What was deliberately NOT done

The run was stopped with the tree pristine. **No confirmation gate was written, no tooltip was read under an
un-intervened pak, and no false negative about `d0` was recorded.** The retained 987 baseline remains the only
observation of the `Уникальный` line.

## The digest chain

pristine `37bf69c8…` → (base-tree attempt) repack in the base tree, repack in the work tree at launch `10d7b95c…` →
**both trees restored byte-exactly** to `37bf69c8…`, the game and DXWnd stopped, no stray backup in either Data
directory, and the authoritative `Data/items.pak` only ever **read**.

## The remaining plumbing (one start left: 1034)

Install the swap in the flow between the harness `reset()` and the launcher `Popen`, write a marker file with the
digests, and **require that marker to exist before writing any confirmation** — a run without the marker is void and
must not produce a tooltip reading. Then drive the ordinary Iteration987 gate chain and at the 1019 hover read the
tooltip against the retained baseline: the `Уникальный` row must **vanish** while `Вес: 0.1 кг` (d3 untouched) and
the description stay (proving `d0` causally); an unchanged tooltip **refutes** `d0`; a broader change is an
unexplained effect. The 812 money hover stays the vacuous control.

## Artifacts

`evidence/product-iteration-1033.json`; the run-local tooling under `runs/iteration1033-d0-intervention/`.
