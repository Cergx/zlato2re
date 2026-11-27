# RE-C362 r1 early review — REVISE APPROACH; cycle remains open

**Decision: `revise_approach` → RE-C362 r2/G4/N3.** Baseline 2254; new review baseline 2255. Preserve the one `partial` research-only start/report 2255 and its body SHA `4d92661f97ea74a60b6134c55078f039b2c120d984b99f15590e6fff938aa8b5`. Cycle accounting is 1/10, interval 0/3. No cycle close, report reset, activation or reporter.

## Actual behavior and limits

C361's production nonwalking graphical debt acquisition and schema24 v1 Save/resume remain accepted PORT_ONLY behavior: Commander7629 → paid P543 → exact SEF D551 → P552, Hero `812×1495 + 532×1`, Turbern1, Kredit3, sole P543 MON5, ordered `L10_money` pair, distinct and held graphical resume without regrant. C362 r1 added no product behavior, quest row, checkpoint extension or native parity claim. The temporary defensive edit was reverted; the retained C361 child regression is the only recorded check, and evidence validation was reported as 0 failures.

R1's refusal to install from names was correct. Its search premise was incomplete: `hvarung` is not a quest-catalog key, so absence from `single_quest_tech.sdb` does not identify the second argument's role.

## Source-backed correction and next route

The retained binaries already identify the missing provider:

- `RS_QuestEnable` manager `0x14059F6C` resolves argument1 through `DAT_14088E0C` and argument2 through the distinct `DAT_14088E08`, both vtable slot `+0x2C` (`runs/iteration1714-c158-receiver/raw-disassembly.txt:120-143`).
- `GetServerAPI` copies host API `+0x40` to `0x14088E0C` and `+0x4C` to `0x14088E08` (`evidence/native-server-primary-disassembly-1405cbf0-20260916.txt:50-53`). The `+0x40` quest-tech provider and `+0x44` localization provider are already bound by products796/875.
- GoldenLand host initializer `0x42D082` stores the second provider object at `0x46C338`; `0x42D08E` passes string VA `0x485BA0` to `0x408A00`. The section-mapped string dump identifies `sdb\diary\cities_tech.sdb`. Constructor `0x408EB0` installs vtable `0x47F808`; its `+0x2C` target `0x408E84` is the exact string→u32 lookup. Host API builder `0x42C591` copies `0x46C338` to API `+0x4C` (`evidence/native-parser-dispatcher-full-disassembly-20260916.txt:54804-54813,54052-54053,11159-11203`; string dump lines20433-20434).

Therefore r2 first proves the exact `hvarung` result in the active cities-tech provider, including archive overlay and a same-table positive control. A miss must be demonstrated at the installed map/provider boundary, not inferred only from a package grep.

The following `RS_StageEnable(L10_money,L10_money_1)` is independently material: writer `0x14059030` resolves both names through the quest-tech provider and queues a 0x58-byte child record; drain `0x1405A46C` allocates an absent root and appends the child. However the StageEnable writer copies stack-derived tail words, including the Client visibility word at record `+0x0C`. Products803/928 explicitly leave those extras unbound. A synthetic zero stack cannot prove a visible debt row or date.

## R2 executable plan

1. **2256 — bind the real command effect.** Pin the provider chain above; inspect base/update `cities_tech.sdb` and, if needed, the read-only native provider map using the retained iteration774 snapshot pattern. Prove `hvarung` hit/miss with a same-table positive control. Execute the actual native writer/drain bytes with resource-backed resolver and controlled allocator/map ABI boundaries: `0x14059F6C` for QuestEnable, then `0x14059030` + `0x1405A46C` on an empty manager for keys220/221. Account for absent-root allocator/map calls; an emulator fault is not a no-op. Compare Kotar482/483 and existing-root controls. Bind pending/root/child/status/visibility/selector/date fields that affect the port, bitmap clearing and exported records. Obtain native save/runtime or exact call-context stack preimage proof for stack-derived visible/date words; if unavailable, stop before implementation and request early review.
2. **2257 — implement only the proved bounded effect.** If 2256 proves a visible, durable root/child transition, admit that exact ordered pair through the existing `QuestRegistrations`/`DiaryRegistrations` drain and production close boundary. Prepare the whole batch before install; unknown names, partial batches and source faults preserve owner, ledger, committed values and existing calculated state. Add a strict schema24 v2 extension for the bounded quest/diary state; keep v1 readable and byte-stable, reject duplicate/incoherent state, and restore both held and fresh graphical consumers.
3. **2258 — intended-consumer acceptance.** From an ordinary unloaded C361 graphical session, earn the pair through visible controls, open the existing Journey journal, Save the closed result, consume those exact bytes in a distinct resume process and held visible Load, then play16934/16935 without duplicate registration, debit or grant. Extend the retained child-process Tk regression and affected quest/checkpoint tests. Direct registry calls remain diagnostics only.

If 2256 cannot bind the visible/date contract, the cycle must close honestly or revise again; it must not manufacture a localized row, selector or date. This is one bounded debt outcome, not a general quest VM.

## Review boundaries and handoff

No native/captured parity, physical movement, generalized SEF travel, creditor report-back, quest completion/ending, P251/Vega/Konal, commerce or world-save format. Preserve C361/C360/C359/C354/P551/spatial profiles. Optimization UNMEASURED; the route avoids another broad static hunt by starting from the now-identified `+0x4C` provider. No user-only blocker; UA-C023-ATTACH remains optional/deferred and UA-OMO-VERSION fulfilled.

Default should verify `reviews/transitions/RE-C362-r1-to-r2.json` with `verify-revision`, align STATE/NEXT, then apply `revise`. Do not use `activate`, reset REPORTS or dispatch a reporter.

Keep `Iteration: 2255`, mode, STOP, owner, roles and the 2255 record. Replace the sole Current NEXT with:

**RE-C362 r2/G4/N3 — next 2256, review by 2258: prove the API+0x4C cities-tech result for `hvarung` and execute the exact QuestEnable/StageEnable/drain effect, including stack-derived visibility/date fields; implement and verify the production debt journal/Save/resume only if that contract is bound (PORT_ONLY).**

## Modified owner paths

- `reviews/archive/RE-C362/task-plan-r1.md`
- `reviews/archive/RE-C362/iteration-reports-r1.md`
- `reviews/archive/RE-C362/revision1-closure.json`
- `reviews/transitions/RE-C362-r1-to-r2.pre-revision.json`
- `reviews/review-RE-C362-r1.md`
- `AUTONOMOUS_RE_TASK_PLAN.md`
- `AUTONOMOUS_RE_GLOBAL_PLAN.md`
- `AUTONOMOUS_RE_USER_ACTIONS.md`
- `AUTONOMOUS_RE_REPORTS.md`
- `docs/AUTONOMOUS_RE_GLOBAL_PLAN_HISTORY.md`
- `reviews/transitions/RE-C362-r1-to-r2.json` (written last)

No unresolved infrastructure blocker. The unresolved semantic gate is explicitly budgeted as iteration2256's first acceptance condition.
