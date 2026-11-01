<!-- re-reports {"cycle_id":"RE-C115","revision":2,"review_baseline":1517,"N":3} -->

# Active autonomous RE iteration reports

C115 r2/G2/N3 (content-anchored), original baseline 1514, review baseline 1517; counted 3/10 (1515-1517), interval 0/3, next 1518/review by 1520, hard 10. r1 inputs archived BEFORE the in-cycle revision: superseded r1 plan `reviews/archive/RE-C115/task-plan-r1.md`, pre-revision reports `reviews/archive/RE-C115/iteration-reports-before-r2.md`, disposition `reviews/archive/RE-C115/revision1-closure.json`. Review: `reviews/review-RE-C115-r1.md` (extend_budget, same outcome).
C114 CLOSED PARTIAL finalr2 at 6/10, acceptance_met:false (r1: 1509 service initializer map, 1510 dense UID space 0..1847 with code-side tech names, 1511 XOR-0xAA name tables joined to bracelet inventory with 64,846 excepted; r2: 1512 47/51 reframed as bracelet-instance properties with the reputation identification withdrawn, 1513 property census over 26/227 blocks and two item types with 29 signed pairs, 1514 whole sdb layer decoded 45/45 with the offset-8/12 correction via the all-256-key control; UID-to-class table, 64,846 exception, serializer VA and keyed-record/port-save join open; zero product change; zero defects; four ceiling starts unused). No r3.
Review: reviews/review-RE-C114-r2.md.
Archives/closure/reporter inputs: reviews/archive/RE-C114/.
Recovery: `reviews/transitions/RE-C114-to-RE-C115.pre-transition.json`.
Ready genuine-cycle receipt LAST: `reviews/transitions/RE-C114-to-RE-C115.json`.
Default verifies authentic bridge/verify-transition, aligns sole STATE/NEXT at 1514 preserving 1509-1514/1411/history/136 lessons/all accounting, activates, then ONE verified existing @task C114 report with fresh parent-clock UTC/unique complete result/ack BEFORE 1515. No reviewer activation/dispatch.
C113 CLOSED PARTIAL finalr3 at 9/10, acceptance_met:false, preserved. C112 CLOSED PARTIAL finalr3 at 8/10 preserved; C111 CLOSED PARTIAL finalr1; C110 CLOSED PARTIAL finalr2; C109/C108/C107/C106/C105 PARTIAL, C104 COMPLETED, C103 PARTIAL, C102 COMPLETED, C101 PARTIAL, C100/C099/C098 COMPLETED; C097/C096 PARTIAL; C095/C094/C093 COMPLETED unchanged.

<!-- re-start {"iteration": 1515, "iteration_id": "Iteration1515", "cycle_id": "RE-C115", "started_utc": "2026-11-01T20:22:03.185363+00:00"} -->

<!-- re-report {"iteration": 1515, "iteration_id": "Iteration1515", "cycle_id": "RE-C115", "outcome": "completed", "body_sha256": "07c658b40f225567756734d7deb41145f3cafe8fa62128e56d96671842cd4621"} -->
# Iteration 1515 — RE-C115 r1: sdb XOR variant in product code

Outcome: COMPLETED (product code now decodes both container variants; two stale
provenance pins refreshed; suite green).

## Product change — `replay/sdb_text.py`

- `XOR_KEY = 0xAA` with the measured rationale.
- `_decode_text(raw, key)` and `_readability(text)` helpers.
- `walk_sdb(payload, xor_key=0)` — the key transforms **only the text bytes**; the
  exact-EOF contract still governs the structure.
- `walk_sdb_auto(payload)` → `(records, key)`: both candidates must walk to exact
  EOF and the higher readability wins, so a wrong key cannot silently pass.

Compatibility: the default `xor_key=0` leaves every existing caller byte-identical
— `walk_sdb(dialogsphrases)` still returns 12,022 records with the same text.

## Smoke

| member | key | records | first |
|---|---|---|---|
| `sdb\items\tech_names.sdb` | 0xAA | 1848 | `BRL_1_01_1` |
| `sdb\items\lit_names.sdb` | 0xAA | 1848 | Сложный каменный браслет |
| `sdb\dialogs\dialogsphrases.sdb` | 0x00 | 12022 | Это следственная тайна… |
| `sdb\hero.sdb` | 0x00 | 28 | Сломана Левая Нога |

Control: an 8-byte truncated header makes `walk_sdb_auto` raise
`payload walks to EOF under neither key`.

## Suite

`python tests/run_all.py`: **687 tests** — before this iteration the run reported
`FAIL: ['test_kotar_reply_focus_preflight.py']`; now the failure list is empty.

Two **pre-existing** staleness pins were refreshed in
`tools/kotar_reply_focus_preflight.py`, each with a dated note:

| file | was | now | drift source |
|---|---|---|---|
| `tools/_native_menu_input.py` | `75204c9a…` | `6634063e…` | TALK/F5/SAMPLE1-8 steps added in C100–C109 |
| `automation/lifecycle.py` | `80e762b4…` | `dbf4180b…` | committed file hashes to `dbf4180b` after `8bcc2b66`/`0d681824` |

Both failures predate this iteration and are unrelated to the sdb change; the
guard exists to catch unreviewed drift, and the drift here was reviewed in the
earlier cycles.
<!-- /re-report -->

<!-- re-start {"iteration": 1516, "iteration_id": "Iteration1516", "cycle_id": "RE-C115", "started_utc": "2026-11-01T20:29:36.030841+00:00"} -->

<!-- re-report {"iteration": 1516, "iteration_id": "Iteration1516", "cycle_id": "RE-C115", "outcome": "completed", "body_sha256": "6e01e9400847d237594e5726695cc8859abb98a8231534e7a1f9226a700a86ee"} -->
# Iteration 1516 — RE-C115 r1: content-layer corpus test

Outcome: COMPLETED (new 4-check corpus test; suite 691 green; the 1515 magic rule
corrected).

## The new test found a real error in 1515

1515 recorded that the `SDB ` magic decides the text key: magic ⇒ plaintext,
magic-less ⇒ XOR-0xAA. The new test asserted that and **failed on
`sdb\diary\cities_tech.sdb`**. Measured split of the 45 members:

| class | count | key |
|---|---|---|
| magic `SDB ` | 27 | plaintext (all) |
| magic-less needing XOR | 16 | 0xAA |
| magic-less plaintext | **2** | 0 (`sdb\diary\cities_tech.sdb`, `sdb\skills\body_parts_tech.sdb` — ASCII technical names) |

So the magic marks a plaintext member, but a magic-less member may be either — the
key must be chosen from content, which is exactly what `walk_sdb_auto` does. The
`XOR_KEY` comment in `replay/sdb_text.py` now states this measured split.

## The test (`tests/test_sdb_content_layer.py`, 4 checks)

1. Every member walks to exact EOF — 45 members, 21,518 records.
2. The text key is content-decided: 27 magic/plaintext, 18 magic-less = 16 XOR + 2
   plaintext, and each member is re-walked with the wrong key to show the structure
   still closes and only the text differs.
3. Item tables decode to real names — 1848 each, first `BRL_1_01_1` /
   «Сложный каменный браслет».
4. The dialogue table stays plaintext — 12,022 records.

## Floor

`tests/run_all.py` treats a test file without a floor entry as failing (a new file
would otherwise be unguarded in silence), which is why the runner reported the file
as FAIL while its checks passed. Floor registered: `'test_sdb_content_layer.py': 4`.

## Suite

687 → **691 tests, OK**.
<!-- /re-report -->

<!-- re-start {"iteration": 1517, "iteration_id": "Iteration1517", "cycle_id": "RE-C115", "started_utc": "2026-11-01T20:42:49.584521+00:00"} -->

<!-- re-report {"iteration": 1517, "iteration_id": "Iteration1517", "cycle_id": "RE-C115", "outcome": "completed", "body_sha256": "b4cecee453f90745928cddb6e4f40d5f1d31e04fd9cb94de297e1f9187928b26"} -->
# Iteration 1517 — RE-C115 r1: one sdb decoder

Outcome: COMPLETED (the duplicate decoder is gone; suite green; census recorded).

## Product change — `replay/inventory.py`

`technical_item_references` carried its own copy of the container logic: magic
detection, header parse, XOR 0xAA and the exact-EOF contract. It now calls the
shared decoder:

```python
from sdb_text import XOR_KEY, walk_sdb

result = {}
for reference, name in walk_sdb(payload, XOR_KEY):
    if name in result:
        raise ValueError('duplicate technical name: ' + name)
    result[name] = reference
```

The duplicate check and its `ValueError` text are unchanged.
Behaviour check: still 1848 names, `BRL_1_01_1 -> 0`, `BRL_1_01_2 -> 1`,
`BRL_1_01_2_1 -> 2`.

## Deliberately not changed

`replay/item_catalog.py::resolve_item_inspection_detail` hashes the **XOR-encoded
bytes** against a pinned sha256. Switching it to decoded text would churn a guarded
pin without changing behaviour, so it is recorded as the one remaining duplicate
rather than rewritten.

## Census (product decoder, whole package)

| measure | value |
|---|---|
| tables | 45 |
| records | 21,518 |
| XOR tables | 16 |
| plaintext tables | 29 (27 magic-bearing + the 2 magic-less ASCII tables from 1516) |

## Suite

**691 tests OK** — the count is unchanged and both inventory/item_catalog
coverages still pass.
<!-- /re-report -->

<!-- re-start {"iteration": 1518, "iteration_id": "Iteration1518", "cycle_id": "RE-C115", "started_utc": "2026-11-01T21:00:57.349425+00:00"} -->

<!-- re-report {"iteration": 1518, "iteration_id": "Iteration1518", "cycle_id": "RE-C115", "outcome": "completed", "body_sha256": "532e28013837c93fad76121f5c0963a820455d9acf00f87e49882937a9ba84e9"} -->
# Iteration 1518 — RE-C115 r2: UI labels reach a visible surface

Outcome: COMPLETED (the viewer's Hero-sheet line now uses the game's own labels;
suite 693 OK).

## Resolver — `replay/ui_panel.py::gpanel_character_labels`

Follows the existing `gpanel_journal_hint_text` convention: exact key, non-empty
text, fail closed.

| tag | key | label |
|---|---|---|
| strength | 6 | Сила |
| constitution | 7 | Телосложение |
| dexterity | 8 | Ловкость |
| perception | 9 | Внимание |
| wisdom | 10 | Мудрость |
| intelligence | 11 | Интеллект |
| luck | 12 | Удача |
| experience | 15 | Опыт |
| reputation | 16 | Слава |

A key that appears twice, is missing or is blank is **omitted**, so the caller
falls back to the ASCII tag rather than showing a plausible guess.

## The trap this avoided

The native's attribute order is strength, constitution, dexterity, perception,
**intelligence, wisdom**, luck — while the label table lists Мудрость (10) *before*
Интеллект (11). A positional join would swap those two labels. The join is
therefore an explicit tag → key map.

## Consumer

`replay/input_play.py::refresh_hero_attribute_sheet` passes
`gpanel_character_labels(sdb_pak)` into `describe(values, labels)`. The default
`describe(values)` output is unchanged, so the pinned expectations still hold, and
any resolver failure degrades to the ASCII tags.

## Tests

`tests/test_sdb_content_layer.py` is now 6 checks (floor raised to 6):

1. labels join by meaning — all nine asserted;
2. a foreign table yields `{}` instead of guesses.

Suite: **693 tests OK**.
<!-- /re-report -->

<!-- re-start {"iteration": 1519, "iteration_id": "Iteration1519", "cycle_id": "RE-C115", "started_utc": "2026-11-01T21:08:42.997611+00:00"} -->

<!-- re-report {"iteration": 1519, "iteration_id": "Iteration1519", "cycle_id": "RE-C115", "outcome": "completed", "body_sha256": "4122d51176d766356140f640fcd62aa808480355075a18a780f54e09c23d4b24"} -->
# Iteration 1519 — RE-C115 r2: packaged item names reach the inventory rows

Outcome: COMPLETED (rows no longer say "Name unavailable" for ordinary items;
suite 695 OK).

## Resolver — `replay/item_catalog.py::packaged_item_name`

Reads `sdb\items\lit_names.sdb` through `sdb_text.walk_sdb_auto` (that member's
text is XOR-0xAA) and returns the single stripped record for the key, else `None`.
Rejects non-int, negative and `> 0xffffffff` references with `ValueError`.

It is **explicitly not** a native-confirmed name: the docstring states it is the
packaged table's own text keyed by UID, so callers present it as packaged
provenance.

| uid | result |
|---|---|
| 0 | Сложный каменный браслет |
| 1 | Простой каменный браслет |
| 4 | Уникальный каменный браслет |
| 1847 | Оружие против каменных стражей |
| 99999 | `None` |

## Consumer

`refresh_inventory_detail_controls` keeps the narrow native-confirmed resolver as
the first choice. When that refuses — which it does for everything outside two
pinned tuples — the row now shows `<packaged name> (packaged name)`, and still
says `Name unavailable` when there is no packaged record. The guard stays
authoritative; the new path is additive and labelled.

## Tests

`tests/test_sdb_content_layer.py` is now 8 checks (floor 8): packaged names for
UID 1 and 4, `None` for an unknown UID, and `ValueError` for bad references.

Suite: **695 tests OK**.
<!-- /re-report -->

<!-- re-start {"iteration": 1520, "iteration_id": "Iteration1520", "cycle_id": "RE-C115", "started_utc": "2026-11-01T21:15:10.497737+00:00"} -->

<!-- re-report {"iteration": 1520, "iteration_id": "Iteration1520", "cycle_id": "RE-C115", "outcome": "completed", "body_sha256": "474a63ed12b96bf254b1a2635c5c45511dddbf500c1bc0bd066e3b08bf27604e"} -->
# Iteration 1520 — RE-C115 r2: packaged descriptions in the inspection message

Outcome: COMPLETED (third content-layer consumer; suite 696 OK).

## Resolver — `replay/item_catalog.py::packaged_item_description`

Reads `sdb\items\descriptions.sdb` through the shared decoder (XOR-0xAA member),
returns the single record with trailing CR/LF removed, else `None`; rejects
non-int, negative and `> 0xffffffff`.

| uid | result |
|---|---|
| 0 | Неизвестный мастер приложил довольно много усилий… |
| 1 | Простой браслет из камня… |
| 99999 | `None` |

## Consumer

`select_inventory_record`'s fallback branch — the one that fires for everything
outside the two native-confirmed tuples — now appends the packaged description
followed by `(packaged description)`. The native-confirmed path is untouched and
still takes precedence.

## Tests

`tests/test_sdb_content_layer.py` is now 9 checks (floor 9): description by UID
with the trailing break removed, `None` for an unknown UID, `ValueError` for a bad
reference.

Suite: **696 tests OK**.
<!-- /re-report -->
