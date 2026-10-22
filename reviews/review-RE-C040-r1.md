# RE-C040 r1 — partial acceptance; extend the SAME cycle to r2

## Executable decision and accounting

**decision:extend_budget; interval_outcome:partial; acceptance_met:false;
cycle_closed:false; cycle_remains_open:true.** Four unique starts1098–1101 and
four completed canonical reports; no unfinished, failed or interrupted IDs.
r1 consumed4/4, original baseline1097. An iteration's completed report does not
establish the cycle's Completed means. Do not reset REPORTS or rename the cycle.

Authorize **RE-C040 r2/G3,N3 NEW starts,review baseline1101,original baseline1097,
0/3 interval,cycle4/10,firstunused1102,review by1104** or standing early criteria.
Type: source-backed current-Hero attributes through the existing live read-only
consumer, completing effective Strength/Constitution inputs and original consumer
acceptance. This is the same outcome, not capacity, C039 repair, an actor-key
inspector or a whole stat subsystem. Preserve the original Completed means
verbatim; explicitly correct the inherited second-accessor name below.
No reporter: this is an open-cycle revision, not a cycle close.

## Independent inspection and supported behavior

Read AGENTS.md and docs/AUTONOMOUS_RE_CYCLE_WORKFLOW.md explicitly, LOOP,
STATE, active plans/reports/status/actions, predecessor review, products1098–1101,
all ten assigned retained-read/runtime directories, native comparison/cleanup
records, current hero_record/input_play paths and1099 matrix/harness/results.
Inspected a restored Tk label image and the native post-load frame. Executed
workflow accounting and archive/hash/path checks only, not a game, debugger,
Ghidra query, implementation, tests/builds, other agents or git staging/commit.
Producer suite/runtime results are retained observations, not reviewer reruns.

-1098 delivers packaged template parsing and a separate template display with a
real missing-member experiment. Default/Fighter/Mage/Thief creation blocks do
NOT establish a saved/current actor's values. Name-only Hero admission is not a
proof that an evolving fresh actor still equals Default. Keep template semantics.
-1099 adds a useful actual saved-Hero consumer: RL_5/slot1/Cergx is admitted
through save BT_INFO against the existing area/slot hero-name capture. It shows
stored strength8,constitution11,dexterity20,perception13,intelligence9,wisdom7,
luck11,reputation51,experience19389,skill points13,person points91, with its own
ordinary Show/Hide control and read-only label. The restored image really renders
those values and “No effective value and no maximum are shown.” It is not a
native UI image or general saved-world restoration. The corrupt-save exception
was fixed to become a named fail-closed refusal.
-1100 arbitrates the root record against slot0/Вертас.hero, not a nonexistent
Cergx.hero. The root-vs-sentinel conflict is explicitly corrected; the optional
empty-table sentinel is not Hero identity. Production now validates the root and
refuses same-head sentinel candidates, with an optional same-user .hero check.
This is not a complete census/framing of every arbitrary71-dword actor record:
hero_sheet_candidates searches the root plus empty-table sentinel hits only.
-1101 v2/v3 independently retain live client-sheet comparisons at5/15/30s:
root70/71 equal, differing index43; other two candidates18/71 and19/71 equal.
The eleven displayed fields agree. The native post-load screenshot shows RL_5
and two portrait entries, NOT a numeric character sheet. Confirmation is
ReadProcessMemory plus retained getter provenance, not observed effective UI.
Both runtime manifests record validated Client identity, protected-input integrity,
cleanup ok, no owned orphans, restored HKCU and disposable reset. No new native
selected-reply, inventory action or combat behavior is established.

The client's own sheet writer retained in1099/query-console.log:113–130 gives
strength,constitution,dexterity,perception,intelligence,wisdom,luck in that order.
Thus the old “Agility” label for accessor2 is withdrawn: it is Constitution;
Ловкость/dexterity is field3, already separately published as a stored value.
Correct names, not two indistinguishable template5s. This does not silently
substitute a one-value outcome for the original two-value requirement.

## Effective-value gap and corrections for default

The retained strength body uses the proxy's server record, modifier lookup,
rounding helper, conditional bonus and runtime upper limit. Client sheet and
proxy server record are distinct and must never be interchanged just because
they sometimes agree.1101 captures the OWNER row table empty; it does NOT capture
or independently validate the actor proxy/its cache/current key. Therefore empty
owner rows alone do not prove the selected actor's effective value equals its
stored sheet plus a known bonus. Neither bonus nor proxy record is captured.

Missing for an admitted effective pair: proxy server record at+0x50/+0x54,
actor/cache identity, conditional flag+0x0C, bonuses+0x16C/+0x170, row container
and enable+0x18, applicability inputs when relevant (+0x2C/+0x30,+0x3C), and the
runtime upper limit through DAT_12106AC0+0x8C. No effective value or denominator
is published. Do not infer any of these from20.1 or fill absent inputs with zero.

The v3 scan is only0x00300000..0x01000000 in64KiB chunks,155/208 unreadable.
Its no-hit result is bounded, not “no proxy”. Party candidate0x1 is invalid,
not an actor pointer. The loaded owner itself is0x040B3268, outside that window.
The proposed readable-region scan is a useful fallback, not the first step:
1099 panel/query-console.log:54–68 already calls DAT_12110EFC with the selected
actor key;1095 recovered that global's construction. The1101 capture script
reads CLIENT_OWNER_GLOBAL=0x12110F28, but never reads DAT_12110EFC. Read the
known receiver pointer and validate vptr/key/lifecycle before scanning heaps.
Use the existing panel to refresh/identify the receiver if required; do not invoke
native code via injection merely to make a read-only capture easier.

Recovered row/accessor bodies are useful, not an executable port yet. The lookup
decompilation has unreachable-block warnings and corrupted receiver dataflow;
the rows-producer query says NO FUNCTION.1101 attributes exactness to additional
raw PE decoding; do not treat these Ghidra files alone as that raw proof. Before
implementing needed nonempty/mixed-flag paths, retain/check the exact relevant
raw closure and rounding helper/constant widths. In particular the retained
lookup selects flat0x40 before percent0x80 before entering0x100 handling: do not
blindly implement “any0x100 overrides” for combined flags. An independently
proven empty-row subset may bypass unneeded row semantics; no whole modifier
engine is prerequisite and no fabricated fallback is allowed.

Default must explicitly supersede1101 product remaining_limits[0] (“they are
read ... not yet ADMITTED”) and next_milestone (“admit the captured ...”) with
NOT CAPTURED for the proxy/bonuses/limit. Its prior bounded-negative subsection
and assignment are authoritative on that distinction. The canonical report
stays immutable. “Dword43 is the only dword not published” is also too broad:
hero_record publishes indices0..10 only; the entire unnamed tail is unexposed.
Correct STATE's Current NEXT cycle0/10 to4/10; retain factual high-water1101.

## Original consumer acceptance is not yet complete

The1099 matrix retains ten zero-error result rows; actual missing/truncated-save
refusal and ordinary same-session source restoration/re-read are supported.
Foreign identity is a replacement load_admitted_hero_name function returning
Вертас, not a wrong capture file through its real loader. No private cache reset
is needed by this new consumer; Show always re-reads the source.

However viewer_verify.py:249–270 restores the formatter in finally and immediately
continues to Quit; it NEVER reopens after connection restoration or captures a
restored connection image. same_owner:true is a literal, not an identity check.
The harness checks inventory-preview text stability, not item selection,
owner invalidation, a gameplay transition or the owner/items/quest/diary/RNG
invariants. Production refresh_session_hero_attributes:952–979 reads only
session_area_key, with no owner/scene_changed admission check. Its stored-session
label is useful, but does not yet prove the requested current-owner lifecycle.
These acceptance gaps are not cured by1098's separate template tests.

All cases run synchronously inside an overridden mainloop with update_idletasks;
PNG tobytes inequality accepts changed dimensions (ablation shrinks the label).
Results record requested scale and harness hash only, not realized scale and
production/input identities at acquisition. Reruns reuse output directories;
retained result/matrix case tags differ (restored-scale1 vs restored-missing-scale1).
Do not claim the original scheduled, frozen, scale1/2 composed matrix is passed.
Keep useful real rendered values/refusal/retry observations; do not rewrite them.

## Remaining interval: one producer-to-consumer outcome

1. Under live mode/STOP/ownership gates, capture the known selected proxy receiver
and actual required effective-pair inputs in one owned RL_5 session. Check
module/vptr, current actor key/cache and same-context save/capture identities;
observe native panel Strength AND Constitution as an independent output arbiter.
If the receiver route fails, repair that concrete read or enumerate committed
readable regions with coverage/control, not the same blind window. Panel numbers
alone can support labelled captured playback, not a computed effective model.
2. Admit only independently supported inputs, implement the bounded effective
pair in the existing session/reader/label, retain stored-vs-effective distinction,
and refuse missing/corrupt/foreign/stale inputs. Use the existing owner lifecycle
for invalidation and ordinary same-owner reopening. Resolve required producer
branches only; no new inspector, framework, whole sheet or capacity campaign.
If input provenance cannot be closed, keep effective unavailable and report partial.
3. On one pinned production/harness/input revision finish the original live
scale1/2 matrix, including scheduled semantic/fixed-region output checks,
connection ablation AND same-session restoration/reopen, actual required input
failures through real loaders AND restored same-owner retry, real selection,
owner invalidation and a supported gameplay transition with invariants and
callback-clean observed Quit. Preserve distinct case/scale/acquisition paths,
requested/realized scale and identities. Integrate this verification with the
supported feature, not a sequence of acceptance-only iterations.

These are dependent checkpoints, not three obligatory query tasks. Default may
repair local harness/query issues and change methods within these boundaries.
Review by1104 or on achieved outcome/material invalidation/repeated equivalent
failure with no useful alternative; never review every query. At10 total starts
honest closure is mandatory. No new user-only prerequisite or authorization gate.

Operational proxy:1098 template integration,1099 saved-record consumer plus real
exception fix,1100 identity arbitration/hardening,1101 static/runtime research
without production change. Identity uncertainty was materially reduced; repeated
partial-window scans and overstated acceptance are the bottlenecks. Reuse known
receiver/control and one ordinary scheduled matrix. No CPU/speedup/time/usage
benefit measured; do not claim optimization. UA-OMO-VERSION fulfilled;
UA-C023-ATTACH optional/dormant. Сейчас помощь пользователя не требуется.

Capacity/base/type0x1E/encumbrance remain outside this outcome. Native892/900
results,closure/re-entry unobserved; reply rows and marker/hit/dismiss calculated/
PORT_ONLY; selection/layout/viewer pixels PORT_ONLY. C039 and C038 stay CLOSED
PARTIAL, Kotar captured playback unchanged, whole project NOT complete.

## Application and exact STATE/NEXT recommendation

Owner deliverables: this review; r2 active plan/global/actions; REPORTS metadata
only; byte-exact r1 plan/reports/global/actions preimages; revision1-closure and
pre-revision recovery; ready reviews/transitions/RE-C040-r1-to-r2.json LAST.
No genuine closed-cycle archives/reset/reporter inputs: reporter paths=[];
all prior transition/reporting history remains historical. LOOP unchanged.

Default: verify completed specialist/provider metadata (not reviewer label), run
verify-revision on that receipt, preserve Iteration:1101/all four starts/reports/
lessons/history and apply the factual qualifications above. Replace sole NEXT:

> Apply the verified RE-C040-r1-to-r2 revision with revise, NOT activate. SAME
> RE-C040r2/G3,N3 NEW,original baseline1097,review1101,0/3 interval,cycle4/10,
> firstunused1102,review by1104/standing early criteria. Re-read live STATE/plan/
> status/mode/STOP/one-primary/ownership;begin1102 ONCE to capture and validate
> DAT_12110EFC's selected actor receiver and actual effective Strength/Constitution
> inputs, independently arbitrate against the native panel, integrate only admitted
> values in the SAME current-owner read-only consumer and finish original composed
> scale1/2 restoration/lifecycle/rendered acceptance. No capacity, C039 repair,
> reporter, cycle rename, fabricated defaults or project-complete claim.

Then python tools/re_workflow.py revise --receipt reviews/transitions/RE-C040-r1-to-r2.json
and status. Reviewer leaves pending status default-owned. No further strategic
review is needed to apply this decision. Genuine blocker:none; missing effective
inputs are executable in-plan work, not a request for the user to launch a game.
