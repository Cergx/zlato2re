# Supported native Kotar state route

Status: **supported for one bounded Kotar observation**, not universal dialogue
automation. The maintained entry point is `tools/native_kotar_route.py`; run
evidence stays below `runs/` and is never the code location.

## Supported route

From a disposable reset, two menu clicks (`768,147` then `847,724`) start the
supported Kotar sequence. The runner then navigates only after a state gate:

1. initial page: select the first visible reply (`0x3551` label);
2. stage 1: select the first logical reply (`0x3AAD`);
3. farewell: select the visible farewell reply (`0x3583`), granting the item;
4. hover Kotar at `(570,315)`, verify the target/hit gate, and open the repeat
   page with a settled no-movement click;
5. select the visible repeat reply (`0x321A` label) and observe the closed owner
   rows.

Reply ids are labels from the captured resource; the runner does **not** read
the executed native reply id. Success is the state-recorded route, not a
screenshot alone.

## Required references

All references are read-only fixtures under `runs/`:

- `runs/20261009T042700Z-type12-wndproc-stackfix-d0e2a551/screenshots/step-002-kotar-dialogue.png`
- `runs/20261009T042700Z-type12-wndproc-stackfix-d0e2a551/screenshots/step-003-kotar-stage1.png`
- `runs/iteration951-kotar-admission/attempt-1/iteration885-farewell-open-before-wait.png`
- `runs/iteration951-kotar-admission/attempt-1/repeat-after-settle.png`

The pinned derived observer is
`runs/iteration885-kotar-owner-bracket/observe.py` at SHA-256
`f1a22ecaf17e3b99b6d2dba1bb2bbae35f385d50266e3ff56ed7273fb8ac16e6`.
The runner refuses missing references, a changed base, a non-fresh output
directory, or output outside `runs/`.

## One reproducible invocation

Dry run — hashes, references and transforms only; no launch, input or output
directory:

```console
python tools/native_kotar_route.py --validate-only
```

One bounded acquisition from a disposable reset:

```console
python tools/native_kotar_route.py --execute --output runs/native-kotar-route-<fresh-id>
```

`<fresh-id>` must not already contain evidence. The runner uses the validated
two-click prefix and seven inputs total, and records
`item-observation.json`, screenshots, the harness manifest and the exact
`game-temp-cleanup.json` in that output directory. It does not write to the
reference fixtures or the disposable base. A route status other than
`H1_NO_ITEM_DELTA` or `H2_ITEM_DELTA` exits nonzero after cleanup, even if the
inherited menu harness returned zero.

Classify an existing observation without launching (exit 0 for H1/H2, exit 1
for `STOPPED`/`REFUSED`):

```console
python tools/native_kotar_route.py --check-observation runs/<id>/item-observation.json
```

## Acceptance and evidence distinction

`automation/native_kotar_acceptance.py` decides the input gates and the result:

- `page_input_allowed` requires the reference match, text match, logical reply
  block, active caller and border;
- `target_input_allowed` requires two stable target samples, matching hit
  pointers, foreground and a closed dialogue;
- `classify_route` returns `REFUSED`, `H1_NO_ITEM_DELTA` or `H2_ITEM_DELTA`;
- `multiset_delta` preserves duplicate-row multiplicity;
- `route_exit_code` fails every status except H1/H2.

The result keeps three separate layers:

| Layer | Field | Meaning |
|---|---|---|
| visually identified reply | `visual_reply` | page matched, logical row and selected dark point |
| observed owner delta | `owner_delta` | raw/parsed occupied-row added/removed rows |
| unobserved native facts | `executed_reply_id`, `Kotar_povtor` | always `UNOBSERVED` here |

H1 means only that this one repeat produced no owner-item delta. It does not
prove general nonduplication, the executed reply id, a Kotar variable write,
quest effects, or native causality. H2 reports a stable observed row/quantity
delta, still without an executed-id claim.

## Limitations

- Kotar initial grant plus one repeat only; no universal dialogue navigation.
- Exact `1024x768` references and the pinned client build/route.
- Hero current-owner rows only; no other actor inventory, quests, saves or
  persistence.
- Requires the live desktop, disposable `runtime/disposable/work`, foreground
  gates and the applicable away-runtime authorization.
- Do not extend `tools/item_move_audit.py` to repeat `0x321A`; do not run another
  repeat without a new question.
- `BURST@x:y*15` in `tools/_native_menu_input.py` is the mandatory form for
  explicit dialogue scrolling (one hover, exactly 15 clicks at 3 Hz; other
  counts/rates are refused). The state-gated route does not use it for reply
  selection; a burst can cross reply rows and must be followed by a fresh
  page/state check.

## Workflow trigger

When a hypothesis requires original runtime evidence and a supported route
exists, use the automated acquisition path and retain its fixture before
claiming native/port parity. A static or port result alone is not parity; when
no supported route exists, record the behavior as unobserved rather than
inventing a scenario.
