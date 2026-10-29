# Attempt2 interpretation — not final acceptance evidence

This directory preserves the raw second joined run and the predecessor supervisor. Its 22/22 result did **not** establish the complete shared-generation contract: that supervisor checked the dismissal/reentry generation sequence but omitted normal reply, close, repeat-entry, and repeat-close boundaries.

The unmodified `observations.json` shows the product defect: after reentry at generation5, `_choose` advanced delivery to6,7,8 while cached/mirror stayed5; `_start_repeat` reset delivery to1 and repeat close advanced it to2 while the presentation IDs still stayed5. The attempt was therefore not accepted as full C086 proof. Iteration1406 repaired these transitions; the final supervisor adds an all-boundaries equality assertion, and the permanent regression checks `[1,2,3,4,5,6,7,8,1,2]`.
