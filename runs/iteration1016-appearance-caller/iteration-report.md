# Iteration1016 — RE-C029 r2 — the client's person-appearance instantiation path

**Cycle**: RE-C029 revision 2 (G6, N=3 new starts, review baseline 1015) — 2 of 3 r2 starts consumed.
**Outcome**: research-only milestone. No production code changed, no native runtime launched.
**Why**: the r1 review re-planned the cycle onto the party-spawn/appearance caller. This iteration follows
that caller and recovers how the client actually selects an actor's appearance.

## What was recovered (PROVEN_STATIC)

All addresses are in the project's disposable runtime copy of `Client.dll`, image base `0x12000000`. The
section map was **verified from the PE section table** (`.text` VA `0x12001000` rptr `0x1000`; `.data1`
VA `0x12122000` rptr `0x107000`) rather than assumed, and that map reproduces the retained prior art's
loader string VAs exactly (`scripts\persons\%s.scr` at `0x12129968`, `res_name:` at `0x12129980`,
`persons\%s\%s.pad` at `0x1212998C`, `tb_stay` at `0x121299A0`).

The recovered path, in execution order:

1. **Type dispatch.** A person object is instantiated by TYPE. The dispatcher at `0x1207ECF7` compares
   the type value and calls `0x1207F114` (type 0), `0x1207F260` (type 1), `0x1207ED40` (type 2),
   `0x1207EE0C` (type 4) or `0x1207EFE8` (the default path).
2. **Candidate selection by index.** Every one of those paths selects an APPEARANCE CANDIDATE by INDEX
   from the person object's own candidate list at `+0x440`, through the list walker `0x120822E4`
   (`mov eax,[ecx+4]` head; `mov eax,[eax+0x28]` next; returns the N-th node or `-1`). The index argument
   is caller-supplied: the default path at `0x1207ED37` pushes `0` (the FIRST candidate); the other call
   site `0x12080DAE` pushes a computed value.
3. **Index → person-id string.** The chosen candidate index is stored in the person object at `+0x43C`
   (`0x1207F2DF`–`0x1207F2EA`) and is CONVERTED TO THE PERSON-ID STRING by a service call:
   `mov ecx,[0x12110BCC]; mov edx,[ecx]; push 0x104; push buf; push esi; call [edx+0x28]`
   (`0x1207F01B`–`0x1207F02D`).
4. **String → appearance.** That string is the input to the appearance resolver `0x1207D894` (called at
   `0x1207F036`): it becomes `scripts\persons\<id>.scr` → `res_name:` →
   `persons\<res_name>\<res_name>.pad` + `persons\<res_name>\animation\<state>.csx`.
5. **Result application.** The resolver's output sets the person object's frame geometry/anchor fields
   (`+0x44`/`+0x48` halved into `+0x1C0`/`+0x1C4`, `0x1207F03B`–`0x1207F06C`), the chosen candidate at
   `+0x38` (`0x1207F072`), and the animation/state list at `+0x70C` through `0x1207DF0C`. That list is
   initialised with the constants `0x1CC`, `0x1D1`, `0x22D` and `0x6E` via the list helpers
   `0x12082B78` / `0x12083124` / `0x12082B40`.

## Why this changes the r2 route

The controlled party actor's appearance is **not** chosen by a packed resource name. It is chosen by an
INDEX into that actor's own candidate list, and the index is turned into a person id by a service string
table. So any native-backed party appearance must be recovered as the **candidate list content plus the
index selection** — not as a `res_name`, and not through the packaged NPC script join that the r1 review
found inapplicable.

## What stays UNKNOWN (stated plainly)

* The **population site of the `+0x440` candidate list is not located.** All five `.text` accesses to
  that field (`0x1207ED5D`, `0x1207EE5A`, `0x1207F005`, `0x1207F132`, `0x1207F27E`) are READS that call
  the walker `0x120822E4`, and a byte-level scan for a direct 32-bit write of the form
  `mov dword ptr [reg+0x440], ...` in `.text` returns **zero** sites — the list is therefore filled by a
  constructor/helper path that is not yet decoded. Until then the party actor's candidate CONTENT and the
  selected index stay UNKNOWN.
* The **index → person-id service table** (the object at `0x12110BCC`, vtable slot `+0x28`) is not
  decoded, so the mapping from a candidate index to a concrete person id is not enumerable yet.
* **`cl_skinname`** (console variable; default value `Hero` at VA `0x121225D8`, name at `0x121225CC`) has
  exactly ONE push xref in the client — its registration at `0x120023D1` — and no read site was found. It
  is therefore **not** a proven party-identity source; the literal `Hero` in the client is that variable's
  default, not a person id.
* The **party body is still not located as a shipped resource**: no packaged person script names the
  party, and the party is not an entry of the `L1_3` `BT_ENTS` entity list. The exact party
  body/component inputs remain UNKNOWN, exactly as the r1 review required.
* **`wear.pak` was not examined** in this iteration and remains an unproven lead.

## What is NOT claimed

No native party appearance resource. No native actor view comparison. No production or consumer
behaviour change. The finding is the INPUT the next iteration needs.

## Verification

No production code changed, so no new observing regression applies: `tests/test_entity_presentation.py`
(17 tests) is unchanged and still passes. The evidence validator reports 1354 files, 0 failures. The
disposable runtime was read only; no native process was launched and no scratch directory was left behind.

## Artifacts

* `evidence/product-iteration-1016.json`
* `AUTONOMOUS_RE_STATE.md` — the Iteration1016 bullet and the single Current NEXT
