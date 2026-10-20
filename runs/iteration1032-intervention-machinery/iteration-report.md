# Iteration1032 — RE-C031 r2 (G3, 1/3) — the reversible source intervention, built and verified

**Outcome**: the intervention that can prove the predicate **causally** is built and mechanically verified, and the
disposable tree is left pristine. No production code changed; no native session launched.

## Why a repack

The pak's members are zlib-compressed (`codec 1`), and the stored members (`codec 0`) carry their payload directly
after the codec word — so an in-place byte patch of a member is impossible. The repack copies every member's
**compressed stream verbatim** and recompresses only the patched member, rewriting the index's offsets: no member is
re-encoded, so nothing else can drift.

## The verified results

| check | result |
|---|---|
| the disposable pak is clean | all **3786** members decompress to bytes identical to the authoritative `Data/items.pak`'s (0 differences) |
| the repack is faithful | every member of the repacked pak decompresses to the original bytes **except** the patched one, whose `d0 = 0` while its `d3` (the weight) = **1** is untouched; 4 044 707 bytes vs the original 4 044 708 |
| the disposable pak is untouched | digest still `37bf69c8351556486762399048915d4a03bb83949cd5edbd50a3d162c234b9e0` |
| the swap procedure | copy the pristine pak aside → copy the repack over `runtime/disposable/work/game/Data/items.pak` → run the gated session → restore the pristine bytes and verify the digest |

## The intervention itself

The predicate's producer is **host-side** (Iteration1029), so the discriminating test is an isolated, effective,
reversible change of the packaged source the host reads: the 1019's `.itm` stat tail's first dword (the d0
candidate) flipped 1 → 0. If the native tooltip's `Уникальный` line **disappears** under the intervention and
**returns** when the pristine pak is restored, the predicate is proven causally — not merely associated. A second
d0 = 0 item without the label would supply association only.

## Disclosure: a corruption and its restoration

This iteration's **first attempt** patched a member's raw bytes in place inside the disposable pak and then aborted
on its read-back, leaving that member **corrupted**. The defect was detected immediately, the pristine copy the
attempt had taken was restored, and the digest chain is now proven end to end:

- the disposable pak is back to `37bf69c8351556486762399048915d4a03bb83949cd5edbd50a3d162c234b9e0`;
- the 1019 member reads again as 131 bytes, sha256 `5b36d7723207ffc12f0d5604a59263a74575e69f09e606024a4a60372f7efc43`;
- all 3786 members match the authoritative pak byte for byte.

**No authoritative file was written** — the authoritative pak was only *read* for that comparison.

## The remaining dependency

The intervention's effect can only be observed in a live native session, which needs the existing gated machinery
(the Iteration987 slot1 route with its per-run confirmation files). The 1019's tooltip under the pristine pak is the
positive control. The predicate stays **UNKNOWN** and the port keeps **no** rarity line.

## Artifacts

`evidence/product-iteration-1032.json`; the verified repack is a scratch artefact under `.tmp/` (not a durable
record).
