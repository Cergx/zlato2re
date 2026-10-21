# RE-C037 r1 review — PARTIAL; revise in place to r2/N2

## Executable decision and accounting

**Decision: revise_approach; reviewed_interval_outcome:partial; acceptance_met:false.**
Keep RE-C037 OPEN. Original baseline1073; r1 review1073/N4 consumed1074–1076
(3/4 interval,3/10 unique cycle starts). All THREE starts have completed
canonical reports; no unfinished,failed or interrupted IDs. Their recorded
outcomes remain completed: iteration outcomes are not cycle acceptance.
Supersede r1 with **RE-C037 r2/G2,N2 NEW starts,review_baseline1076,0/2 interval,
cycle3/10,firstunused1077**. Do not spend the old interval's remaining start,
rename the outcome,reset reports,activate a closed-cycle receipt or dispatch a
reporter. This is a finite new review interval for the ORIGINAL acceptance.

The assignment's proposed completed close is not supported by its retained
recovery records. Positive4443 acceptance is supported; complete checkpoint4
is not. A new native-decision,4462 or party-scope cycle now would abandon a
specific unmet original recovery requirement.

## Independent inspection and real behavior

Explicitly read AGENTS.md,docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md,assignment,
LOOP,STATE/sole NEXT,active plans/reports/status,predecessor C036r5 review,
products1074–1076,retained setter/member/policy decompilations,the existing full
Server disassembly's reader excerpt,party implementation,harness/build and all
EIGHT1076 acceptance JSONs. Ran workflow status (review_pending) and parsed
all eight records/accounting/hashes. No game,debugger,Ghidra/research query,
tests,builds,formatters,agents,staging/commit or model-map change.

1. **Required source contract,qualified.** Retained FUN_14042308 calls the
   group-member helper FUN_14016c88 with the command's name argument; that
   helper walks +0xf34/+0xf44,uses world roster/membership checks and compares
   record+0x4c byte-exactly. FUN_140421a8 uses byte-exact literal comparisons
   for codes0–5,unknown name→0. This corrects original1074/1075 report prose
   claiming interlocutor-only selection and case-insensitive comparison.
   The current implementation selects by name in the admitted HERO roster,
   not a recovered general partner-group representation. This finite branch
   names the partner itself; no generic group-scope equivalence is established.
2. **Native reader versus port readback.** The existing disassembly at
   evidence/native-server-full-disassembly-20260916.txt:32827–32862 retains
   FUN_1401a24c,including order+0x6cc's zero test,state+0x6d0,LIFE+0x14fc,
   threshold+0x6bc and target-object indirection +0x5e0→+0x244. Code0 is no
   order. The usual prose “policy with target acts; low LIFE flees” is not a
   full transition truth table: the state flag gates the paths and several
   exits simply return. No attack execution is proven by that return alone.
   This review reads retained disassembly,not a fresh PE decode. The port
   implements only stored-policy/nonzero readback; decision_supported:false
   remains load-bearing. It does not implement the native transition or AI.
3. **Production effect and positive consumer supported.** Both positive runs
   use the real4391→4394→4443 route,deliver9741/568,record Zemfira/code1/
   CMD_ALLY_ALL_TARGET/POLICY_SET,verify scheduled rendered9741 rows with
   diff_bbox:null,execute568 to close and re-enter886 with POLICY_SET still
   read through the stored state. They resume to cell[71,79] and invoke Quit.
   1076 is not evidence-only: product1076 itself records production fixes to
   carry policy commands and treat stored0 as NO_POLICY. Its
   executable_behavior_added:false must not hide those consumer-path changes.
4. **Effect ablation discriminates; restoration absent.** Both ablated runs
   still deliver/render9741/568 but read code:null/NO_POLICY,including after
   re-entry. The harness replaces only party.apply_policy_command in-process.
   It saves original_apply_policy but never restores/calls it in that session;
   execution goes from re-entry straight to modal/dismiss/movement/Quit.
   Separate positive runs provide a matched normal comparison,NOT an observed
   same-session restored effect. Do not rewrite this as completed restoration.
5. **Both refusal controls reject,but neither retries the restored choice.**
   All FOUR wrong-actor/unsupported-policy records have select_4391:1 and
   select_4443:1,only the original FAILED invocation; no select_568 phase,
   no9741 delivery,no rendered_ally result,ally_policy_result:null and
   policy_after_reentry:null. restore_ally restores the roster or mapping,
   then after_reopen goes directly to modal_click. Reopening886 clears the
   error; it does NOT prove that the previously refused command now works.
   At harness lines967–976 and1275–1297 the skipped retry is explicit.
   Original plan item4 requires supported restoration/continuation through
   the actual caller. Preserve this missing edge; do not accept “clean_exit”
   as a recovered4443 effect. The wrong-actor control empties the roster;
   unsupported-policy deletes the known literal from POLICY_CODES,not an
   actual packaged unknown spelling. The latter is a labelled resolver-
   connection control,not native unknown-policy behavior.

All eight records identify1076/C037/r1,scales1/2,one harness SHA256
c3d7c166f784eccf4dbab10331e021a92aa8ca07dd2ef6a947747027d058a1c8,
identical39-path source maps matching current bytes,empty errors/failures/
callback_errors,quit_viewer:1 and clean_exit:true. This validates the recorded
routes,not phases they never execute. Parsed population and hashes are retained
in reviews/archive/RE-C037/revision2-verification.json.

## Limits and corrections default must retain

- The39-path maps are38 replay modules plus the name capture,recorded at exit.
  They do not include automation.host_paths,every configured PAK/save/snapshot,
  environment or demonstrated pre-run immutability. This repeats C036's known
  qualification; no new comprehensive-manifest claim. Scheduled composed pixels
  share font/layout/compositor; not native parity or independent desktop readback.
- Native wrong-actor lookup can returnNULL before an unchecked write. Native
  UNKNOWN POLICY instead falls back to0; do not conflate these failure paths.
  Both port refusals are deliberate PORT-level strictness,not native refusals.
- 4462 now evaluates per product1076 to4512/568 and DO_NOT_FIGHT/code0;
  readback0→NO_POLICY is implemented. It lacks intended-consumer acceptance,
  rather than remaining argument-count blocked. 4502 remains unaccepted.
- Native892/900 result,close/re-entry remain unobserved; no actor movement,
  formation/follow/attack/damage/target selection. Roster is ADMITTED,reply
  controls and retained marker/hit/dismiss remain calculated/PORT_ONLY. Kotar's
  unrelated captured playback,C034 partial,C035/C036 completed stay unchanged.
- Keep old reports/products verbatim and explicitly qualify the live factual
  summary. In particular original1074's interlocutor/case-folding prose and
  1075's stale implementation/test descriptions are not current authority.
  Existing party.py heading/docstring also retain stale wording; reconcile
  those touched policy-contract comments with the actual byte-exact/by-name
  implementation while fixing this route,without unrelated cleanup.

## Remaining coherent work and target selection

**First finish original checkpoint4,not a successor feature.** One composed
real-Tk milestone at scales1/2 on a retained common revision must show:
positive4443; effect-only ablation followed by actual restoration and another
4391→4443 application in the SAME session; both refused controls followed by
restored4391→4443 retry in THEIR sessions. Preserve separately attributed
before/failed/restored reader results,deliveries,scheduled rendered9741/568,
568 close,re-entry with POLICY_SET,movement and observed callback-clean Quit.
Never overwrite the failed phase's counters with the successful phase. The
ablation's code:null and the recovered code1 must both survive in evidence.
The refused phase must have no new delivery/state/roster/policy change; recovery
must add exactly one9741 delivery through the real caller and clear the error.
Keep production unchanged unless the exercised recovery exposes a real defect.
Do not weaken the original acceptance or use a helper-only proof.

Reuse1074 source,1075/1076 effect integration and existing finite harness;
retain accurate new acquisition identities for the actual changed contract and
required inputs. No new observer,framework,telemetry/cache or universal closure
project. Two starts is a ceiling for a repair milestone,not two manufactured
steps; combine work and review early on achieved acceptance. A local harness
obstacle is repairable without another strategic dispatch. At the next budget
boundary decide honestly,never stop the authorized project merely for N.

After this acceptance is genuinely met,the preferred next distinct outcome is
**bounded native-backed ally-state decision with actual required state inputs
and a real session consumer**,not full combat AI. Recover exact state-flag
branches and LIFE/threshold/target producers before implementation; never turn
the prose simplification into a fabricated transition. 4462 can supply a real
zero-order contrast within that coherent outcome,not its own branch-count
cycle. General partner-group scope follows only if a concrete supported actor
join is needed; another roster abstraction is not an independent playable
outcome. This recommendation is not an active successor plan or new budget.

Operational proxy: three starts (source,implementation,consumer),eight retained
Tk sessions;four refusal sessions omit the recovered command and two ablation
sessions omit restoration. This is an observed control-flow/evidence bottleneck,
not a CPU/time benchmark. Usage/time/performance benefit unmeasured. Prefer
finishing all dependent recovery phases together over another metadata-only
milestone. No optional user help is a blocker; UA-C023-ATTACH stays dormant and
UA-OMO-VERSION fulfilled. Whole project remains incomplete.

## Exact factual STATE/NEXT alignment for default

Reviewer leaves STATE,workflow-status,LOOP,RESULTS_RU,implementation,evidence and
runs unchanged. The assignment wording requesting activation/status/STATE edits
is resolved by AGENTS ownership and the specialist definition: default owns
application and factual alignment; reviewer supplies precise instructions.

1. Preserve high-water1076,all lessons/history and the three completed canonical
   starts/reports1074–1076. Record C037r1 REVIEWED PARTIAL,acceptance_met:false:
   positive4443/readback/9741/568/close/re-entry and effect discrimination plus
   refusals supported;actual post-restoration retry missing in BOTH controls
   and ablation restoration unobserved. No production regression inferred.
2. Verify completed specialist/provider metadata and
   reviews/transitions/RE-C037-r1-to-r2.json with verify-revision. Align factual
   summary/sole NEXT with the qualifications above; apply revise,NOT activate.
   Same cycle OPEN r2/G2,baseline1073,review1076,N2 NEW,0/2,cycle3/10,
   firstunused1077. Do not reset reports,close/report a cycle,or re-review this
   completed decision. Prior C036 activation/reporting remain historical.
3. Sole NEXT: finish revision gates,then re-read live STATE/plan/status/mode/
   STOP/one-primary/ownership;begin1077 ONCE to finish ORIGINAL composed4443
   effect acceptance,with matched real-Tk positive/ablation→restore→actual
   retry/wrong-actor→restore→actual retry/policy-connection→restore→actual
   retry at scales1/2,observed scheduled9741/568 and actual stored readback,
   close/re-entry persistence,movement and clean Quit. No native-decision,
   sibling-count,party-scope or native892 expansion now. Review on acceptance
   or by2 new starts;only operator clears STOP. Standing authorization continues.

Verbatim preimages: reviews/archive/RE-C037/task-plan-r1.md,
iteration-reports-before-r2.md,global-plan-before-r2.md,user-actions-before-r2.md.
Revision closure: reviews/archive/RE-C037/revision1-closure.json,
cycle_closed:false. Recovery index: reviews/transitions/
RE-C037-r1-to-r2.pre-revision.json. Ready REVISION receipt written LAST:
reviews/transitions/RE-C037-r1-to-r2.json. No closed-cycle reporter inputs.
