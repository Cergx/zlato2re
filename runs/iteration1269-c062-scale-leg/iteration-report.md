# Iteration1269 — RE-C062 r3/G2 — PARTIAL (scale fix + extension probes)

Durable begin `2026-10-27T02:40:45Z`, first r3 start (1/3 interval, 8/10 cycle).

## Scale-unit fix (production)

`on_l13_ground_click` now scales crop units back to full-res world px and
rejects outside-photo clicks. Scale-2 arrival re-proven via a real in-photo
click (451,50); the old (967,149) hit was a numerical accident (missing ×2
compensated by out-of-image x). Scale-1 regression passed; refusal probe moved
to on-photo off-domain (200,100).

## Extension native run (`extension-run/`, COMPLETED, cleanup ok)

Same actor 22, rally `[279,71]` this run. `(280,71)`/`(279,72)` rejected with
rally vector `[287,80]`; `(278,71)` accepted+settled (2nd confirmation); new
`(279,70)`, `(280,72)`, `(278,70)` destination-accepted and settled-exactly
with transit unobserved — admitted entry cells, NOT edges. No new edges.

## Why PARTIAL

Second connected leg still needs a from-new-cell native run; owner/Journal
chain and query-path producer open. Two r3 starts remain.

Evidence: `evidence/product-iteration-1269.json`. No test change (mapping is
viewer behavior covered by acceptance, not unit scope).
