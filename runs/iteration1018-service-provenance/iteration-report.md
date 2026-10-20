# Iteration1018 — RE-C029 r2 — the key→person-id translation is host-provided

**Cycle**: RE-C029 revision 2 (G6, N=3 new starts, review baseline 1015) — **3 of 3 r2 new-interval starts consumed**;
the r2 review falls due at the end of this interval.
**Outcome**: research-only milestone. No production code changed, no native runtime launched.
**Why**: Iteration1017 located the candidate-list population site and showed the generated ids *are* the appearance
candidates. The one remaining link was the service that turns a resource key into the person id. This iteration
follows that link to its source.

## Recovered (PROVEN_STATIC)

**The appearance and record services are HOST-PROVIDED engine interfaces, not client-side tables.**

The client's service-registration function is at **0x120CA88C**. It:

* takes the **engine interface aggregate** as an argument and stores it in the global `0x121112F0`
  (`mov edi,[esp+0xc]; mov dword ptr [0x121112f0], edi` — 0x120CA890 / 0x120CA898);
* builds **its own** client-side vtable in the third argument (`mov dword ptr [ebx], eax` …
  `mov dword ptr [ebx+0x54], 0x12098FEC`; the entries are client addresses `0x120C9CC0`,
  `0x120CA0D0`, `0x120CA210`, `0x120CA75C`, `0x120CBD3C`, `0x120CBD54`, `0x120CA724`, `0x120CBD18`,
  `0x120CBCF4`, `0x120CBCC8`, `0x120CBF8C`, `0x120CC188`, `0x120CBCBC`, `0x120C9C14`, `0x12098FEC`);
* then **copies the engine's interfaces out of the aggregate**:

| engine slot | client global | role |
|---|---|---|
| `[edx+4]` | `0x12110F38` | the pak/retry-loader service |
| `[edx+0x8c]` | `0x12110F4C` | the list service the candidate insert uses |
| `[edx+0x34]` | `0x12110BCC` | the **id→string** service the appearance path uses |
| `[edx+0x44]` | `0x12110BBC` | the **key→record** service the population path uses |

with `mov edx, dword ptr [0x121112f0]` at 0x120CA8DF preceding the copies.

**Consequence.** The vtable behind the appearance services — and therefore the **key→person-id translation
table** — lives in the **host module**, not in the unpacked `Client.dll`. The retained prior art already records
that the exe is packed (`STATIC__EXE_PACKED__STATIC_XREF_FROM_FILE_INVALID`), so a static xref into it is
unavailable as well.

## What this closes

The static route from the controlled actor to its appearance **resource** is exhausted in the client. The
client-side chain is now fully mapped end to end:

```
actor's key table (+0x3F4)
  -> key->record service 0x12110BBC (host)
  -> record's three numeric fields (+0x14/+0x18/+0x1C, +0x34/+0x38/+0x3C)
  -> generated id  '%02u.%02u.%04u'
  -> candidate list  +0x440   (population site 0x1207F5CB, insert 0x12082664)
  -> selected candidate (index cached at +0x43C)
  -> id->string service 0x12110BCC (host)
  -> resolver 0x1207D894  ->  scripts\persons\<id>.scr -> res_name -> pad + animation sheets
```

and the **one remaining value** is the person id string the host service returns for the controlled actor's
**resource key 2249347597 (0x8612520D)** — retained in `runs/iteration1006-nonsouthwest-arrival/samples.json`.
From it the chain yields the family and the exact package members
(`persons\<res>\<res>.pad`, `persons\<res>\animation\*.csx`).

**Its two sources:** (a) a bounded **native observation** of exactly that one call — the r2 plan's own escape
clause, "a bounded attributable native observation for exactly one precise missing value"; and (b) the host's
own data table, reachable only through the packed module or the running game.

## The carried negative (unchanged, and bounded)

No packaged member in any pak has the generated numeric shape — persons.pak (5212 members), levels.pak (10111),
wear.pak (6830), engineres.pak (1041), items.pak (3786), scripts.pak (4485) — and the 782 packaged
`scripts\persons\*.scr` likewise; and no plausible key-byte decomposition of `0x8612520D`
(`134.18.21005`, `134.18.0082`, `06.18.21005`, `06.18.0082`, `18.82.3462`) matches a packaged member. This is a
**bounded negative**, not a proof of absence: the real generated id comes from the service *record*'s fields,
which are not derivable from the key offline.

## Not claimed

No native party appearance resource. No native actor view comparison. No production or consumer behaviour
change. The controlled actor's association with any specific packaged family remains **UNPROVEN**.

## Verification

No production code changed, so no new observing regression applies: `tests/test_entity_presentation.py`
(17 tests) is unchanged and still passes. The evidence validator reports 1356 files, 0 failures. The disposable
runtime was read only; no native process was launched and no scratch directory was left behind.

## Artifacts

* `evidence/product-iteration-1018.json`
* `AUTONOMOUS_RE_STATE.md` — the Iteration1018 bullet and the single Current NEXT (the r2 review falls due)
