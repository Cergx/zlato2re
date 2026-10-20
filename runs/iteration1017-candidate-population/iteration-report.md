# Iteration1017 — RE-C029 r2 — the candidate-list population site, and the identity link that is service-side

**Cycle**: RE-C029 revision 2 (G6, N=3 new starts, review baseline 1015) — 2 of 3 r2 new-interval starts consumed.
**Outcome**: research-only milestone. No production code changed, no native runtime launched.
**Why**: Iteration1016 recovered the client's person-appearance instantiation path but left the candidate list's
population site unlocated. This iteration locates it — and finds that the controlled actor's appearance identity is
**service-side**, which is why no packaged name could ever supply it.

## Recovered (PROVEN_STATIC)

**The population site is located — 0x1207F5CB** (plus the sibling at ~0x1207FE0x). The function:

* takes the person object (`mov ecx,[esp+0x3680]` → `ebp`),
* takes the candidate list itself (`lea esi,[ebp+0x440]`), initialises it (`call 0x12082B78`, then
  `push 0; call 0x12083124`),
* builds it **only when the actor has no cached candidate index** (`mov eax,[ebp+0x43c]; cmp eax,-1;
  jne 0x1207F997` — the `-1` case falls through into the build),
* and sets the actor's animation/state constants (`+0x4E0=0x4B`, `+0x4E4=0x6E`, `+0x44C=0x118`,
  `+0x448=0x22D`).

This **supersedes** Iteration1016's statement that the population site was not located.

**The candidate content is built from the actor's own RESOURCE KEY:**

```
mov esi, [ebp + 0x3f4]        ; the actor's key table
mov esi, [esi + ebx*4]        ; one key
mov ecx, [0x12110bbc]         ; the service
call [edi + 0x28]             ; key -> RECORD
lea  edx, [esp + 0x152c]      ; the record lands here
push [edx + 0x14] / +0x18 / +0x1c      (also +0x34/+0x38/+0x3c)
push '%02u.%02u.%04u'         ; 0x12129A74
call 0x120e692a               ; -> the generated id
push edx; mov ecx, [person]; call 0x12082664   ; insert into the candidate list
```

Two field groups are read (+0x14/+0x18/+0x1C at site 0x1207FC0F, +0x34/+0x38/+0x3C at 0x1207FD54),
with the sibling pair 0x120800CD / 0x12080214 repeating both. A second, **named** id idiom exists in the
same subsystem: `sprintf(buf, "%s %s", a, b)` at seven sites (0x1207E8DD … 0x1207ECCB), fed from an
indexed table whose entries are `-1` when absent.

**The decisive negative.** No packaged member in **any** pak has the generated numeric shape:
persons.pak (5212 members), levels.pak (10111), wear.pak (6830), engineres.pak (1041), items.pak (3786)
and scripts.pak (4485) were each scanned for a `\d+\.\d+\.\d+` component — **zero hits** each — and the
782 packaged `scripts\persons\*.scr` likewise. A generated candidate is therefore **not a file name**:
it is a **runtime spawn identifier** that the service translates into the person-id string the resolver
turns into `scripts\persons\<id>.scr`.

So the controlled actor's appearance identity lives in the **service's key → person-id translation**, not
in any packaged name. That is why the packaged-person-script route (782 scripts, no party entry) could
never supply it, and why every name probe came up empty.

## Correction to Iteration1016

The reading that the client distinguishes a good (party) person from an evil one **at the
resource-resolution step**, taken from the strings `persons good: ` / `persons evil: `, is
**withdrawn**. The retained client string inventory (`evidence/pe-inventory.json`) shows the full
format `persons good: \t%d\n` immediately beside the global-map/crime subsystem strings
(`no_way_zone`, `region`, `crime_zone`, `sub_loc`, `[CRIME_LEVEL]`, `scripts\globalmap\soundmap\gmsound.dsc`),
and the xref site is a role-indexed table formatting names for **console output**. They are debug
listing prefixes, not a resource-resolution role flag — consistent with the retained prior art's scoped
negative "no role flag in any of 782 scripts". The correction is recorded in
`evidence/product-iteration-1016.json` under `corrections`, and in STATE.

## What stays UNKNOWN

* The **service's key → person-id translation table** (the objects at 0x12110BBC and 0x12110BCC, vtable
  slot `+0x28`) is not decoded. The controlled actor's generated id, its person id and its exact package
  members therefore remain UNKNOWN.
* Whether the party actor is created through the **generated** path or the **named** `%s %s` path is not
  yet determined. The retained capture's controlled-actor **resource key 0x8612520D** (2249347597) — with
  a high bit set, unlike the plain NPC keys 69 and 126 — is the input whose translation is missing.
* No native actor view comparison is claimed; the controlled actor's appearance is still not a recovered
  resource.
* `wear.pak` remains unexamined and unproven; the direction→row bucket, the per-frame pacing reading and
  the feet anchor remain `PORT_ONLY`.

## Verification

No production code changed, so no new observing regression applies: `tests/test_entity_presentation.py`
(17 tests) is unchanged and still passes. The evidence validator reports 1355 files, 0 failures. The
disposable runtime was read only; no native process was launched and no scratch directory was left behind.

## Artifacts

* `evidence/product-iteration-1017.json`
* `evidence/product-iteration-1016.json` — the two corrections (role words withdrawn; population site
  superseded)
* `AUTONOMOUS_RE_STATE.md` — the Iteration1017 bullet and the single Current NEXT
