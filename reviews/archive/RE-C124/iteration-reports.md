<!-- re-reports {"cycle_id":"RE-C124","revision":5,"review_baseline":1558,"N":1} -->

# Active autonomous RE iteration reports

C124 r5/G2/N1 (anchored session-state producer — viewer Tk key-press capture), original baseline 1550, review baseline 1558; counted 8/10, interval 0/1, next 1559/review by 1559, hard 10. r4 inputs archived BEFORE the in-cycle revision: superseded r4 plan `reviews/archive/RE-C124/task-plan-r4.md`, pre-revision reports `reviews/archive/RE-C124/iteration-reports-before-r5.md`, disposition `reviews/archive/RE-C124/revision4-closure.json` (cycle_closed:false). Review: `reviews/review-RE-C124-r4.md` (extend_budget, cycle remains open).
C123 CLOSED PARTIAL finalr1 at 3/10, acceptance_met:false (1548 one-variable lever on Otmorozok-Leader with observing regression, suite 724 OK; 1549 NoDialoguePage distinction with 334/5/19 census and named causes, suite 725 OK; 1550 parameter-type 0x15 negative with tag-15 provenance caveat, no product change).
Review: reviews/review-RE-C123-r1.md.
Archives/closure/reporter inputs: reviews/archive/RE-C123/.
Recovery: `reviews/transitions/RE-C123-to-RE-C124.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C123-to-RE-C124.json`.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1550 preserving 1548-1550/1411/history/lessons/all accounting, activates, then ONE verified existing @task C123 reporter with fresh parent-clock UTC/unique complete result/ack BEFORE 1551. No reviewer activation/dispatch.
C122 CLOSED PARTIAL finalr1 at 3/10 preserved; C121 CLOSED COMPLETED finalr1 preserved; C120 CLOSED COMPLETED finalr1 preserved; C119 CLOSED PARTIAL finalr1 preserved; C118 CLOSED PARTIAL finalr2 at 6/10 preserved; C117 CLOSED PARTIAL finalr2 at 6/10 preserved; C116 CLOSED COMPLETED finalr1 at 3/10 preserved; C115 CLOSED PARTIAL finalr2 at 6/10 preserved; C114 CLOSED PARTIAL finalr2; C113 CLOSED PARTIAL finalr3; C112 CLOSED PARTIAL finalr3; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL; C104 COMPLETED; C103 PARTIAL; C102 COMPLETED; C101 PARTIAL; C100/C099/C098 COMPLETED preserved; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.

<!-- re-start {"iteration": 1551, "iteration_id": "Iteration1551", "cycle_id": "RE-C124", "started_utc": "2026-11-02T04:07:10.823502+00:00"} -->

<!-- re-report {"iteration": 1551, "iteration_id": "Iteration1551", "cycle_id": "RE-C124", "outcome": "completed", "body_sha256": "a0d609ef86b8685c3967b2917e5f6ccb5f4f58e5bd7881f3e3de95c7628acc2f"} -->
# Iteration 1551 — RE-C124 r1: the native page state is one key list and one flag

Outcome: COMPLETED (analysis; no product change — the port already matches).

## Binding

| piece | where |
|---|---|
| dialog server | global `[0x14088DE8]`; handlers check `[+0x2CC]` |
| **D_Say** (0x1403FC10) | `0x14043D44`: clears the reply buffer at `+0x1BC` (0x110 bytes), then calls `0x14043CF8` **with its own argument**, the phrase key |
| **D_Answer** (0x1403FC9C) | `0x14043CF8` with its argument, the reply key |
| **D_CloseDialog** (0x1403FC60) | writes `[server+0x5528] = 1` |
| store | `0x14043CF8` allocates an 8-byte node `{0, key}` through 0x140057CC and appends it to the list headed at `[server+0x2C4]` |
| count | `0x14043E8C` walks that list and returns its length |

All three handlers return **0.0**.

## Reading

The said phrase and the answers of a page are **the same list** — the phrase is the
first node appended. So the native page state is a per-server key list at **+0x2C4**
(phrase first, then answers) plus a close flag at **+0x5528**. Nothing about the page
is written into BT_VARS there: BT_VARS is *read* by the predicates, not written by
D_Say/D_Answer.

## Alignment with the port

The evaluator's result already carries `phrase_key`, `reply_keys` and
`close_requested` in exactly that order and shape, so no product change is warranted
and none was made. What was missing was the **address-level binding**, which is now
recorded.
<!-- /re-report -->

<!-- re-start {"iteration": 1552, "iteration_id": "Iteration1552", "cycle_id": "RE-C124", "started_utc": "2026-11-02T04:08:48.796637+00:00"} -->

<!-- re-report {"iteration": 1552, "iteration_id": "Iteration1552", "cycle_id": "RE-C124", "outcome": "completed", "body_sha256": "1f38b838341add847a17e1ecf18c37a3fbdcf404347cfee564434eff46b6c6fa"} -->
# Iteration 1552 — RE-C124 r1: the reply write is a producer, not a coincidence

Outcome: COMPLETED (product change; suite 725 → **726 OK**).

## The native reply path

| variable | writer |
|---|---|
| `LastAnswer` | 0x14043AA7 — sets it through the variable manager at `[0x1407F9A0]` (vtable **+0x1C**, name + double), then clears the close flag at `+0x5528` |
| `LastPhrase` | 0x14043220 (called right after) — same manager, name pointer 0x14091C64, value from `[server+8]` |

The strings `LastPhrase` (0x14091C64) and `LastAnswer` (0x14091C80) each have exactly
**one** code xref — these two writers.

## Product

- `dialogue_entry.native_reentry_state(page_keys, selected_key)` →
  `{'LastPhrase': keys[0], 'LastAnswer': selected}`.
- Guards: empty page refused; a key that is not one of the page's replies refused;
  and because it takes the page's key **list**, the two values cannot be swapped.
- **Cutover:** `replay/input_play.py` computed this inline
  (`last_phrase=page['keys'][0], last_answer=selected_key`) at the reply site; it now
  calls the producer, so the native rule has one source.

## Test

`test_the_native_reentry_state_is_the_page_and_the_choice`: `(886, 892, 6645)` with
6645 → `{LastPhrase: 886.0, LastAnswer: 6645.0}`; a key not on the page refused; the
phrase key refused as a selection; an empty page refused. Suite **726 OK**, floor 23.
<!-- /re-report -->

<!-- re-start {"iteration": 1553, "iteration_id": "Iteration1553", "cycle_id": "RE-C124", "started_utc": "2026-11-02T04:18:27.838505+00:00"} -->

<!-- re-report {"iteration": 1553, "iteration_id": "Iteration1553", "cycle_id": "RE-C124", "outcome": "completed", "body_sha256": "6bdf240b4844880bf65bc194f9aef980c194586516449f05ab5bb6454f774d4d"} -->
# Iteration 1553 — RE-C124 r1: a second NPC re-enters and closes

Outcome: COMPLETED (product change; suite 726 → **727 OK**).

## The blocker was the same shape as C119's

Re-entering Алфей's dialogue raised `unsupported state write 'L23_alfey_povtor'`.
`WRITABLE_STATE` names four variables; the script writes `L23_alfey_povtor`, which
**every one of the ten save slots carries**. That is the read-allowlist defect of
C119, mirrored on the write side: a Zemfira-shaped list standing in for a
name-agnostic native table.

## Fix

A write is allowed when the name is in `WRITABLE_STATE` **or already present in the
state** (the native script variable table plus the seeded session values); an unknown
name still fails closed. Justification: the native writer (manager `[0x1407F9A0]`,
vtable **+0x1C**) is name-agnostic, so a carried variable is writable by
construction. Both write guards (tag-50 state write, party-result write) use the new
rule.

## Observed

| step | result |
|---|---|
| first page | **13762**, replies 13763 / 13764 |
| choose 13763 | re-entry → page **13765**, replies 13766 / 13767, writing `L23_alfey_povtor = 3.0` |
| choose 13764 | re-entry → **close request**, no phrase |

Corpus unchanged by the widening: 334 page / 5 no-page / 19 unsupported graphs,
832 rows.

## Test

`test_a_second_npc_dialogue_re_enters` pins all four observations. Suite **727 OK**,
floor 17.
<!-- /re-report -->

<!-- re-start {"iteration": 1554, "iteration_id": "Iteration1554", "cycle_id": "RE-C124", "started_utc": "2026-11-02T04:45:21.685737+00:00"} -->

<!-- re-report {"iteration": 1554, "iteration_id": "Iteration1554", "cycle_id": "RE-C124", "outcome": "completed", "body_sha256": "59d4c7ee989dfa702e7bad0f485d05fec106b22fdae0a18b81d52bea37b9dac2"} -->
# Iteration 1554 — RE-C124 r2: the viewer consumer exists

Outcome: COMPLETED (product change; suite 727 → **730 OK**).

## What was missing

The r1 review said it plainly: the two-NPC loop was proven, but **no viewer
surface consumed it**. This iteration adds that consumer.

## `replay/placed_dialogue.py`

| function | job |
|---|---|
| `placed_dialogue_view(entry, page, texts)` | viewer content — speaker, phrase line, numbered reply lines, `selectable_keys`; a key without packaged text fails closed |
| `present_placed_dialogue(presentation, delivery, view)` | publishes through `delivery.page(...)` + `presentation.receive(...)`, refusing any result other than DISPLAYED/UNCHANGED |
| `open_placed_dialogue(...)` | entry → page → view, every session input passed explicitly |
| `choose_placed_reply(view, key)` | `native_reentry_state` over the view's key list |

No parallel machinery: it uses the same delivery generation headers and the same
presentation scope the Zemfira route uses.

## Proven loop (Алфей)

| step | observation |
|---|---|
| open | page **13762**, speaker «Алфей», 3 lines, selectable 13763/13764 |
| publish | `DISPLAYED`, generation 0 → 1, presentation content is the view |
| choose 13763 | re-enters to page **13765**, published `DISPLAYED` through the same presentation |
| choose 13764 | refused — that branch carries a close request and no phrase, so there is no page to draw |

## Honest limit

The viewer's **Tk keybinding is not wired** this iteration. What is proven is that
the viewer's own publishing objects accept a second NPC's page end to end — the
remaining work is the key handling and the HUD hook, not the dialogue.

Suite **730 OK**; floor 3 registered for the new file.
<!-- /re-report -->

<!-- re-start {"iteration": 1555, "iteration_id": "Iteration1555", "cycle_id": "RE-C124", "started_utc": "2026-11-02T04:59:07.651980+00:00"} -->

<!-- re-report {"iteration": 1555, "iteration_id": "Iteration1555", "cycle_id": "RE-C124", "outcome": "completed", "body_sha256": "7757b49c2fdab3b774123a93c93ffcc0f603a3bef89b79d462ea478684e23990"} -->
# Iteration 1555 — RE-C124 r2: the viewer finds its target from the level

Outcome: COMPLETED (product change; suite 730 → **731 OK**).

## What was added

| function | rule |
|---|---|
| `nearest_placed_person(rows, position, max_distance=6)` | the placed row nearest the viewer, by Chebyshev cell distance; `None` when nobody is near; **a tie is refused** — two equally near people is not a decision the port may invent |
| `open_placed_dialogue_at(…, level, position, …)` | resolves the target from `level_inhabitants` and opens its page, so a level that moves its people keeps working |

1554 had already proven that the viewer's own publishing objects accept a second
NPC's page; what was missing was a target rule that is not a hardcoded coordinate.

## Proven

| case | result |
|---|---|
| standing at (40, 19) | finds **Алфей** (`L2_2.P72_Alfey`) |
| an empty corner | finds nobody (`None`) |
| two persons equally near | raises rather than choosing |
| `open_placed_dialogue_at` | returns Алфей's page **13762** |

## Honest limit

The Tk keybinding inside `play()` is **still not wired**. Resolution, view and the
presentation path are each proven; what remains is the key handler and the HUD hook
— viewer mechanics, not dialogue.

Suite **731 OK**; floor 4 for the placed-dialogue file.
<!-- /re-report -->

<!-- re-start {"iteration": 1556, "iteration_id": "Iteration1556", "cycle_id": "RE-C124", "started_utc": "2026-11-02T05:26:54.386312+00:00"} -->

<!-- re-report {"iteration": 1556, "iteration_id": "Iteration1556", "cycle_id": "RE-C124", "outcome": "completed", "body_sha256": "ca20bc68e3d0c8ccf860ae3b11145d5bb367fa2b65a7714eb6dc2854f514cc33"} -->
# Iteration 1556 — RE-C124 r3: the viewer key is wired

Outcome: COMPLETED (product change; suite 731 → **732 OK**).

## Wiring

| piece | what |
|---|---|
| state | `placed_view` / `placed_error` |
| HUD | a new branch draws `placed_view['lines']` and `['speaker']` through the same `overlay_dialogue` / `compose_with_dialogue` used for PORT_ONLY text, in both fit and scaled modes |
| keys | `p` opens the nearest placed person's page (PORT_ONLY mode only), digits **1–9** choose a reply, **Escape** dismisses; every outcome writes a status line |
| helper | `input_play.placed_view_at_player_pixels(...)` — the one place player **pixels** are related to level **cells**, via the renderer's own `PERSON_UNIT`, so no new constant was invented |

## Session inputs

New `dialogue_entry.configured_area_save_inputs(area_key)` returns the configured
save's **variables and the hero's item counts from the same payload**, so a caller
cannot mix two sessions by accident.

## Verified

`test_the_viewer_pixel_path_maps_to_the_placed_person` drives the exact function the
key handler calls: pixel (480, 171) = cell (40, 19) finds **Алфей** and page
**13762**; pixel (12, 12) finds nobody and returns `None`.

## Honest limit

Nobody has yet **pressed the key in a launched Tk viewer**. The handler is wired and
its called function is verified, but that press remains the unverified step and is
named as such rather than claimed.

Suite **732 OK**; floor 5.
<!-- /re-report -->

<!-- re-start {"iteration": 1557, "iteration_id": "Iteration1557", "cycle_id": "RE-C124", "started_utc": "2026-11-02T05:40:02.491659+00:00"} -->

<!-- re-report {"iteration": 1557, "iteration_id": "Iteration1557", "cycle_id": "RE-C124", "outcome": "completed", "body_sha256": "dc8b3a84aa7188662c466a2b4a29f9f41a1df571719069f21bf3a738218a667c"} -->
# Iteration 1557 — RE-C124 r3: the viewer consumes it in a real run

Outcome: COMPLETED (product change; suite 732 → **733 OK**).

## What the SLICE run now prints

`python -m replay.input_play --slice` executes the viewer's PORT_ONLY path and now,
after the heuristic candidate text, prints the **placed join** — the same function
the `p` key calls:

```
placed dialogue at the candidate: nobody placed within reach
placed dialogue for Слуга Чернобога (L93_2.P292_Chernobogs_Guardian2): page 10082, replies [10086, 568]
   page line: Меня ждет суд... Меня ждет суд...
```

So a real viewer run produced a real placed page with real text, through
`placed_view_at_player_pixels` — not through a test harness.

## Defect found and fixed while doing it

`configured_area_save_inputs` returned the variable dict while the page builder
expects `(name, value, flags)` triples; the slice surfaced it immediately
(`too many values to unpack`). It now returns the triples from `load_vars`.

## Tests

`test_a_third_level_opens_through_the_same_join` pins the same observation the SLICE
prints: l93_4's Слуга Чернобога → page **10082**, replies **(10086, 568)**. Suite
**733 OK**, floor 6.

## Honest limit

The **Tk key press** itself is still unobserved: the key is wired and the function it
calls is executed by a real viewer run, but no screenshot of the HUD with that page
exists yet.
<!-- /re-report -->

<!-- re-start {"iteration": 1558, "iteration_id": "Iteration1558", "cycle_id": "RE-C124", "started_utc": "2026-11-02T06:03:29.582276+00:00"} -->

<!-- re-report {"iteration": 1558, "iteration_id": "Iteration1558", "cycle_id": "RE-C124", "outcome": "completed", "body_sha256": "11c81ccf2581daf611895818c733135725f42ab0793c9ce9a4f9d820274b35a4"} -->
# Iteration 1558 — RE-C124 r4: the placed page, drawn

Outcome: COMPLETED (product change; suite **733 OK**).

## Artifact

`python -m replay.input_play --slice` now renders and saves
`.tmp/out/slice_l93_4_placed.png` through the **same** `compose_with_dialogue` call
the viewer uses, with an ink-delta assertion (**1078 px** against a 200 floor).

The frame shows:

- speaker **«Слуга Чернобога»**
- phrase **«Меня ждет суд... Меня ждет суд...»**
- replies **«1. Какой суд?»** and **«2. \*уйти\*»**

`*уйти*` is the packaged text of key **568**, so the second line is the game's own
text, not a placeholder.

## Honest limit

This is the renderer's frame from a PORT_ONLY run — **not a captured Tk key press**.
The handler is wired and the function it calls executes in a real run, but no
interactive session was driven, so "player presses `p` and sees this" remains
unobserved in a live window.
<!-- /re-report -->

<!-- re-start {"iteration": 1559, "iteration_id": "Iteration1559", "cycle_id": "RE-C124", "started_utc": "2026-11-02T06:14:05.799111+00:00"} -->

<!-- re-report {"iteration": 1559, "iteration_id": "Iteration1559", "cycle_id": "RE-C124", "outcome": "completed", "body_sha256": "73bd2bb0f3ea4e9e645ea5c0635254df2aa2024f90480bdda501757a54ebea4e"} -->
# Iteration 1559 — RE-C124 r5: the live press is not reachable here

Outcome: COMPLETED (no product change; the negative is scoped and the standing
artifact is named).

## What was attempted

| step | result |
|---|---|
| driver `runs/iteration1559-c124-live-capture/drive.py` opened the PORT_ONLY viewer for l93_4 with the player seeded at Слуга Чернобога's cell (103, 122) | window `zlato2re port viewer — l93_4 [PORT_ONLY]` appeared, found by PID, scene drawn (`live_press_p.png`) |
| `SendInput` **P** with the window verified foreground | no UI change |
| mouse click into the canvas, then `SendInput` **P** | no UI change |
| `SendInput` **V** — an *existing* binding (inventory toggle) | no UI change, so the window was not processing injected keys at all, not just `p` |
| `PostMessage` `WM_KEYDOWN`/`WM_CHAR`/`WM_KEYUP` to the hwnd | window then gone; the grab came back empty |

## Conclusion

The live key press is **not reachable as driven in this session**. The negative is
scoped to *injected input into this Tk window* — a mouse click and two different keys
also did nothing — not to the join itself, which a real PORT_ONLY run already executed
in 1557 (page 10082, replies [10086, 568]).

Standing evidence: `.tmp/out/slice_l93_4_placed.png` from 1558 — speaker
«Слуга Чернобога», phrase «Меня ждет суд... Меня ждет суд...», replies
«1. Какой суд?» / «2. \*уйти\*», ink delta **1078 px**.

No product files changed this iteration.
<!-- /re-report -->
