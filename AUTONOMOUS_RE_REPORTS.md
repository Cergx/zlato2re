<!-- re-reports {"cycle_id":"RE-C040","revision":1,"review_baseline":1097,"N":4} -->

# Active autonomous RE iteration reports

RE-C040 r1/G3,N4,baseline/review1097,0/4 interval,cycle0/10,firstunused1098.
Distinct outcome:source-backed current-Hero Strength/Agility values through the
existing owner/session and live read-only attribute consumer. No whole sheet,
capacity denominator,C039 hunt or C039 acceptance-repair campaign.

RE-C039 CLOSED PARTIAL finalr3/G3,acceptance_met:false,1088–1097=10/10 unique
starts and ten completed canonical reports;no unfinished/failed/interrupted IDs.
Native weight×amount rule recovered/implemented;real live summary and positive/
ablated/refused/restored Tk images supported. Original ordinary same-owner source
retry,real packaged-source failure,selection-independent visible total and
scheduled/frozen two-scale matrix remain unmet. Maximum was outside acceptance
and stays unsupported;attributes are not its only missing numerical inputs.

Verbatim final r3 plan and ALL ten original start/report bodies were archived and
hash/accounting-verified BEFORE this reset at reviews/archive/RE-C039/.
Closure:reviews/archive/RE-C039/closure.json;review:reviews/review-RE-C039-r3.md.
Earlier C039 revision archives and all prior closures/reporting remain immutable.
Canonical completion assertions are retained as history,qualified by final review.

Default verifies completed specialist/provider metadata and the ready close receipt
reviews/transitions/RE-C039-to-RE-C040.json,aligns factual STATE/sole NEXT preserving
1097/lessons/corrections,and activates. Then dispatches ONE fresh closed-C039
re-results-reporter via existing @task with
reviews/archive/RE-C039/reporter-inputs.json;waits/verifies one complete unique
Russian cycle_result and acknowledges reported --cycle RE-C039 before next RE.
Re-read live STATE/plan/status/mode/STOP/one-primary/ownership before begin1098.
Only operator clears STOP. No new approval,user-only blocker or project-done claim.

Append durable starts/reports through tools/re_workflow.py after these gates.

<!-- re-start {"iteration": 1098, "iteration_id": "Iteration1098", "cycle_id": "RE-C040", "started_utc": "2026-10-21T16:33:17.147916+00:00"} -->

<!-- re-report {"iteration": 1098, "iteration_id": "Iteration1098", "cycle_id": "RE-C040", "outcome": "completed", "body_sha256": "5dff26afe591272151652dd975d7c2adca02399eecec9bd33483e450a9d28826"} -->
# Iteration1098 — RE-C040 r1/G3 (1/4) — the Hero attribute sheet is recovered from the native's own packaged source and integrated into the live session

**Outcome: completed.** The r3 review's selected successor outcome is delivered in its first form: source-backed Strength/Agility values for one correctly bound current Hero, produced by a real reader from the native's own packaged source, admitted under a real identity contract, and consumed by a live read-only presentation that a selected record cannot overwrite.

**The native's own Hero sheet reader is identified (proven static, the decompilation of `FUN_1209D794` in the client project).** The function opens the packaged script `scripts\hero.scr`, walks its `name:` blocks, compares the block name with the name it is asked for, and on a match reads `strength:`, `constitution:`, `dexterity:`, `perception:`, `intelligence:`, `wisdom:`, `luck:`, `reputation:` and `experience:` out of that block, plus the `skills:` and `points_left:` sections. The literal it asks for is `Default` — the client pushes the string at `0x1212E424` from four call sites (`0x1209C23B`, `0x1209C7D3`, `0x1209E797`, `0x1209EA1D`) — and the packaged `Default` block carries strength 5, constitution 5, dexterity 5, perception 5, intelligence 5, wisdom 5, luck 5, reputation 0 and experience 0.

**The port reads the same packaged source through the same shape of reader (production change, `replay/hero_attributes.py`).** The reader parses the packaged `name:` blocks of `scripts\hero.scr`, selects the `Default` block, and returns the nine attribute values plus the two point counters. A missing script, a missing block or a missing attribute raises, so a partial sheet can never be shown as a complete one.

**The sheet is admitted for the bound Hero owner only, and a foreign or missing owner is refused (production change).** `sheet_for_owner` admits the sheet only for the owner name `Hero` — the same literal the native's own fresh-Hero branch writes into the actor name — and refuses any other owner with the reason. The live session publishes the sheet into `state['hero_attributes']` and the refusal into `state['hero_attributes_error']`.

**The sheet has its own read-only label, so a selected record cannot overwrite it (production change, the r3 review's finding #3).** The live viewer gained a separate `hero_attribute_label` next to the inventory status label, packed and unpacked with the ordinary inventory-preview control. The selected-item detail still goes to the inventory detail label, and the live consumer proves the sheet survives a record selection.

**The live consumer accepts the sheet at scales 1 and 2 (proven runtime, production Tk).** The positive arm publishes the packaged values and renders them in the sheet label, whose pixels carry real content (860×21, 46 distinct greys); the connection-only ablation blanks **only** the rendered output while the producer, the owner and the gameplay stay live, and the ablated pixels differ from the positive ones; the same-session restore through the ordinary hide/show control brings the rendered sheet back with different pixels; the owner invalidation clears the sheet; and both runs end callback-clean with the realized scale recorded as 1 and 2 respectively.

**The real required-input refusal is exercised through the real resolver (proven runtime).** The session's own scripts archive is rebuilt byte-for-byte from its own index with the packaged `scripts\hero.scr` member removed, so the real reader meets a genuine archive that lacks the required member; the sheet refuses with «packaged hero script is missing» and no values are published. The archive is then restored **in the same session** and the ordinary refresh path re-reads the real source with the **same owner**, so the sheet comes back with the packaged values.

**What the sheet is not (honest limit).** The sheet is the client-side Hero sheet. The effective Strength and Agility the maximum-carry formula consumes are read by the client from the **server's** actor record, and that join is not recovered, so no denominator is published and the port does not claim a capacity. The modifier rows and the base source value remain unresolved, and the review's warning against inferring 5/5/base1 from the retained 20.1 screenshot is respected: nothing here turns the sheet into an evaluated capacity.

**What remains open (honest limits).** The server-side actor record that carries the effective attributes is not read; the selection, the layout and the summary's placement remain PORT_ONLY; the item/equipment support remains the recovered cap-one grant path; the 4502 sibling still has no consumer acceptance of its own; the native 892/900 results, closure and re-entry stay unobserved; the reply rows and the marker/hit/dismiss policy remain calculated/PORT_ONLY; the whole project remains incomplete.

**Nothing was fabricated.** Every native claim comes from a read-only query with its retained manifest, every value comes from the packaged source at runtime, and the refusal and the restore are observed in the live session. The suite is 449 tests OK.

**Next.** Iteration1099 is the r1 interval's second start: the sheet is integrated and accepted, so the next bounded step is the server-side actor record that carries the effective attributes — the only remaining input for a denominator the port could show without inventing one — and the reviewer must judge whether that join belongs to C040 or to a later cycle. Evidence: `evidence/product-iteration-1098.json`; runs: `runs/iteration1098-hero-attribute-sheet/`.
<!-- /re-report -->
