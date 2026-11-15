<!-- re-plan {"cycle_id":"RE-C243","revision":3,"status":"active","type":"quest-request close persistence differential on pinned fixtures","global_milestone":"G5","baseline_iteration":2013,"review_baseline":2015,"N":3,"latest_review":"reviews/review-RE-C243-r2.md"} -->

# RE-C243 r3 — Join stored root groups, not pending request sentinels

## Same coherent outcome and accounting

Decode the quest-persistence surface from both pinned native post-close
fixtures versus baseline slot0 with exact spans, then bind one bounded
discrepancy to the port QuestRegistrations/diary consumer or record the exact
decoded gap. Original outcome/acceptance unchanged. R3 corrects the
stored-root versus pending-request representation mismatch; not a new cycle.

G5; cycle baseline2013; review baseline2015; TWO completed starts2014–2015
and all canonical reports retained verbatim; cycle2/10, eight ceiling starts
remain. R3/N3 permits2016–2018; review by2018/before2019. N is a maximum,
not a quota. Failed/research/interrupted starts count; begin BEFORE work.
Whole project incomplete. R2 plan/reports archived verbatim; REPORTS NOT
reset; no cycle close/reporter. Parent verifies revision then `revise`,
NOT `activate`. Review: reviews/review-RE-C243-r2.md.

## Required inputs and reuse — actual serializer FIRST

- C241 fixtures/provenance: fixtures/native-saves/2005-post-close.sav,
  2006-post-close-midwrite.sav; configured baseline slot0; C239 controls;
  existing save_reader/save_browser and live route.
- Read runs/iteration800-diary-reader.txt:100-112 and
  runs/iteration801-diary-writer.txt:62-75 directly. The reader restores an
  outer keyed-group count, per-group record count and that many0x58-byte
  records, then a SEPARATE pending-count/records section. The writer sizes
  each stored block as (block[1]+1)*0x58. Stored root headers are not pending
  requests; their second dword controls child population.
- Evidence801/803 binds manager DAT_14088E04 and numeric road/road_1 keys
  482/483. R2 pins body[1,2], root-prefix482/1/0/1 at+8,
  stage-prefix482/483/0/0xffffffff at+96, body188. These support a one-root,
  one-child interpretation; the trailing pending count at+184 must be read.
  Do NOT label root+4 as child1 or root sentinel absence as missing root.
- replay/quest_registration.py consume() converts -1 pending root requests
  into RegisteredQuest roots and empties pending; kotar_session prepares/
  drains into diary state. kotar_checkpoint already persists port roots.
- C242 MainQuest/bracelet pins and C243 raw spans remain inputs:
  BT_DIARY tag836621/body836633 length188/end836821;
  BT_HSTRY tag836821/body384/end837217. Offsets world-relative.
  Opaque date/pointer-like bytes remain unnamed. Baseline is NOT same-run
  pre-close. No exact timing/delta can be inferred from these fixtures alone.

## Dependent work/checkpoints

1. Apply that existing keyed/nested/pending reader to ALL THREE files with
   bounded offsets and exact closure. Record actual outer count, per-group
   count, root header, child records and pending count/records. Check root
   child count versus serialized group length; consume the trailing word.
   Keep unsupported fields opaque. Replace invalid flat-record semantic
   assertions; no repinning of an incorrect interpretation.
2. Exercise the existing farewell-close consumer, including
   test_walk_l1_3_farewell_close_commits_reward_and_quest_requests and
   existing quest-registration consume coverage. Compare consumed root482,
   children/status/flag and pending state against the decoded stored state.
   Do not compare saved root headers to pre-drain request sentinels.
3. Fix a proven bounded consumer discrepancy if supported; otherwise record
   exact supported-field differences/agreements and remaining unbound fields.
   Preserve C239/C241/C242 contracts; append explicit corrections to2015
   evidence/STATE without rewriting canonical reports. No invented mapping.

## Observable acceptance — original three criteria remain required

1. Quest-persistence surface decoded from both pinned fixtures and baseline
   with exact spans: quest rows/registrations cited per file by byte offsets.
   For the advertised diary surface, use native keyed framing; MainQuest reuse
   and raw-word pins alone do not establish a registration population.
2. One bounded discrepancy bound to a code-level cause in the port quest-close
   consumer path, OR the exact observed gap recorded (expected vs decoded
   values with spans); no invented state. Assess the gap after reference
   conversion and representation conversion, not literal/opcode/sentinel search.
3. Affected-scope tests plus existing save suite green with measured times;
   every C239 refusal, C241 weekday-zero live-route join and C242 span pin holds.
   Falsification ledger names every open differential: unbound diary fields,
   unpinned pointer-like values, no same-run pre-close comparator, incomplete
   terminal suite. A prefix equality test is not an exhaustive changed-byte set.

## Boundaries and review

PORT_ONLY. No native acquisition, F5/menu-save probes, debugger/INT3, memory
text scans, raw heap-address reuse or post-close panel chase. Existing closures
stand. No refusal weakening/C242 re-probe without a new native fixture. No
second schema, speculative field, standalone inspector, proof-only interval
or count/pin finalizer. Narrow static query only for a genuinely missing
writer/reader branch after existing artifact reuse, never a broad census.
Project-root writes only; authoritative/legacy immutable; no second primary,
new driver or user gate. No retrospective acceptance of older cycles.

Local repairs/dependencies need no review. Review at N or achieved outcome,
materially invalidated scope, protected-file need or equivalent failures with
no useful alternative. At10 starts close honestly, never rename/reset.
STOP/mode/owner/roles unchanged; operator alone clears STOP.
Optimization UNMEASURED. No user-only blocker; UA-C023-ATTACH optional/deferred;
UA-OMO-VERSION fulfilled. acceptance_met:false/cycle_closed:false/
project_complete:false.
