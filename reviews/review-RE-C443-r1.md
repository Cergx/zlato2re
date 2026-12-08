# RE-C443 r1 early review — CLOSED BLOCKED at1/10; select native item-transfer contract repair

**Decision: `close_blocked` → RE-C444 r1/G3/N3.**
`acceptance_met:false`, `gameplay_target_met:false`, `cycle_closed:true`,
`project_complete:false`. Baseline/review baseline2551; final interval2552,
1/3; cycle1/10. Canonical start/report2552 remains `partial`; no failed,
interrupted or unfinished ID exists. Nine unused ceiling starts do not transfer.
This closes the bounded Kotar-producer outcome, not the possibility of an
unobserved producer elsewhere.

## Actual behavior and artifact limits

No product behavior, owner row, paper, live transfer, P382 page274 pass, P618
visit or equipment was added. `producer-graph.json` pins the 19,123-byte
`l1_3.p1_kotar.d1.age.cs` member at SHA-256
`41537755168509997edd337e55e6b5dbb8c55559f1cf88e883e6c4d5711ce2d0`.
It reads seven hard-coded call nodes (621/660/699/738/777/816/855), each
`0x05000001 (L1_3.P1_Kotar,Hero,QST_1_0_1,tag24=1)`, and four specific
LastPhrase guard tuples (16546/13600/13612/10443).

The ordinary probe starts at `l1_3 (284,68)`, opens page16546 and enumerates
displayed choices to depth7. It retains seven distinct path records and zero
view `item_commands` containing `QST_1_0_1`. That is the full supported negative:
seven explored pages under one fresh context, not a complete producer graph.

The artifact does not bind enclosing replies, LastPhrase/LastAnswer writers,
the eighth ghost-member node, source-owner availability or an authored-entry
proof. BFS deduplication uses only `(phrase_key,last_reply,committed)`, and
`choose` exceptions are silently skipped. There is no positive transfer control.
The successful page walk is a positive control for choice enumeration only.
Therefore “producer graph bound” is narrowed to exact tuple/amount extraction
plus a bounded displayed-choice walk; zero hits is not universal absence.

`evidence/product-iteration-2552.json`, the immutable finish body, script and
artifact agree on the narrow counts. No test, native run, game/debugger/input,
build, formatter, agent, activation, reporter, STATE/status/RESULTS_RU edit or
git staging/commit was performed by this review. Workflow status `review:null` /
`decision:execute` does not waive the plan's semantic early-review gate.

## Operational assessment

The first planned predicate — an ordinary source-backed Kotar producer — was
not found. No concrete new Kotar lead was produced. More starts under the same
entry walk would rename an unresolved edge. Optimization is UNMEASURED; no
user-only action is required. Paper and P382 page274 remain parked rather than
seeded or replaced with a configured-save count.

## Distinct successor — RE-C444 r1/G3/N3

Close the exact native `0x05000001 RS_PersonTransferItemI` contract and repair
its existing production evaluator/owner consumer. This is a different task from
searching for a Kotar state writer and has a concrete retained lead:
evidence940 identifies `(source,destination,reference,amount)`, handler
`0x140401dc`, primitive `0x14048790`, and the unresolved provider+28 call at
`0x1404A861` inside `0x1404A04C`.

Current production contradicts that contract in directly inspectable code:

- `replay/cs_dialogue.py:624-645` maps argument0 to destination and argument1 to
  source, reversing evidence940; it also writes the requested amount into the
  call result although evidence940 records primitive success as1/0.
- The bare item-move arm at `replay/cs_dialogue.py:534-566` credits argument1
  but does not debit argument0, so it is not a conserved transfer.
- `replay/placed_session.py:494-515` handles a non-Hero source into Hero, but an
  outgoing `source=="Hero"` transfer looks for Hero in the script-owner ledger
  and refuses instead of debiting the live Hero owner.

These defects matter independently of Kotar reachability and directly affect
the later P382→P618 handoff. The successor must not claim native partial/negative
semantics until the retained provider gap is closed.

Baseline/review baseline2552; **N3: starts2553–2555; review by2555**:

1. **2553 — bind the native command and one ordinary consumer.** Reuse
   evidence940, the parsed transfer census and exact P553 nodes151/219
   (`Hero→L11.P12_Village_Lekar` and `Hero→L10.P553_Suburb_Healer`,
   `QST_1_0_42`, amount1). Resolve provider+28, positive partial/zero-source
   return behavior and the exact ordinary displayed reply/guard/source path.
   P382 nodes163/198 are downstream context only; no paper may be seeded.
   Record pre-change direction/source controls. If no source-backed ordinary
   positive consumer exists in these bounded candidates, request early review;
   do not broaden into a generic dynamic-writer census.
2. **2554 — implement only the proved transfer contract.** Correct both
   evaluator arms and the existing Hero/script-owner transaction together.
   Stage source debit and destination credit before publication; preserve
   unrelated owner metadata and all state on refusal. Implement positive
   partial/zero-source and call-result behavior only as proven. Negative amount
   normalization and unclosed notification/provider effects remain named
   unsupported boundaries until evidence supports them.
3. **2555 — ordinary intended-consumer acceptance.** One distinct OS child uses
   only displayed choices from the supported source-backed context, executes
   the exact transfer once, prints the source/destination owner rows and call
   result, and closes/reopens without duplication. Wrong choice, absent source
   and repeat preserve state or make only the source-predicted single move.
   Retain PID/argv/return/raw streams, page/`last_reply`, complete owner/ledger/
   request/session joins and current source/resource hashes. Run only directly
   affected evaluator/owner/session/dialogue checks after the last edit, then
   the ordinary child once.

No Kotar paper grant, P382 page274 bypass, P618 grant, bow713/arrows919,
equip/unequip, commerce, combat, new save schema, second owner model,
generalized VM, manual dialogue state, synthetic checkpoint, native/captured/
physical parity or optimization claim. C426/P333, full P251 child55/Diary,
native absent-root allocation and C439 graphical proof remain parked.
G2/G3 and `project_complete:false` remain PARTIAL.

## Archives and default handoff

Verbatim final r1 plan and pre-reset reports are
`reviews/archive/RE-C443/task-plan-r1.md` and
`reviews/archive/RE-C443/iteration-reports-r1.md`. `closure.json` records
`cycle_closed:true`, outcome`blocked`, range2552–2552 and count1/10. Reporter
inputs are `reviews/archive/RE-C443/reporter-inputs.json`; recovery preimage is
`reviews/transitions/RE-C443-to-RE-C444.pre-transition.json`. The ready close
receipt is `reviews/transitions/RE-C443-to-RE-C444.json`, written last after the
new C444 report header is reset.

Default independently verifies the specialist bridge receipt/result and exact
`@slow` invocation, records the completed review/pending state, runs
`verify-transition`, aligns factual STATE/NEXT without rewriting owner edits,
then `activate`. Dispatch and acknowledge one RE-C443 reporter before begin2553.
Do not treat `review:null` as permission to skip the semantic gate.

Recommended sole Current NEXT: **RE-C444 r1/G3/N3 (baseline/review baseline2552;
next2553, review by2555): close the native `0x05000001` source/destination,
partial/zero-source and call-result contract, repair the existing evaluator/
Hero/script-owner transaction, and prove one ordinary source-backed transfer
consumer without seeded items. PORT_ONLY. RE-C443 CLOSED BLOCKED at1/10;
activation/reporter gate before2553.**

Unresolved blocker: no user-only action. Kotar paper and P382 page274 remain
unproved and parked; provider+28/notification effects and a positive ordinary
transfer consumer are the successor's first gates.
